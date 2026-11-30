# Whitespace-preserving lexing and character-span parsing

This implementation tokenizes whitespace and uses character endpoints for
MM2 Earley recognition and forest construction. It is an independent sibling
of the existing `lexer/` and `earley/` implementations. Its modules live under
`spans.tokenizer` and `spans.grammarc`; both implementations can be imported in
the same Python process.

The implementation derives from the production modules at commit `9688058`.
It preserves their decoding, splitting, archive validation, publication,
parser convergence, resource limits, and bounded tree enumeration. The
[implementation plan](../docs/dev_plans/whitespace_span_pipeline.md) describes
the changed contracts and the alternatives considered. Support modules are
copied into this package deliberately; future fixes to common mechanisms must
be assessed in both implementations.

## Run

Use Python 3.14 and the repository's release MORK executable. The examples
below run from `/home/ni/repos/m/bits/mm2/parsing/`, using the existing Python
environment. No installation or import-path changes are required.

```bash
lexer/.venv/bin/python -m spans.tokenizer \
  --spec spans/specs/expression.json \
  --input spans/examples/expression.txt \
  --namespace demo --stream-id example \
  --output-dir spans/output/expression

lexer/.venv/bin/python -m spans.grammarc parse \
  --grammar spans/specs/expression_grammar.json --grammar-id expr \
  --tokens spans/output/expression \
  --engine recognition --output-dir spans/output/recognized

lexer/.venv/bin/python -m spans.grammarc parse \
  --grammar spans/specs/expression_grammar.json --grammar-id expr \
  --tokens spans/output/expression \
  --engine forest --max-trees 10 --max-depth 32 \
  --output-dir spans/output/parsed
```

All destination directories must be new. Set `MORK=/absolute/path/to/mork` or
pass the parser's `--mork` argument to choose another runtime. Lexical input
may be a file or `--input -` for binary standard input. Configuration is
validated before the input is opened.

The source example is `alpha  + 123\r\n`: fourteen Unicode code points and six
tokens, including two whitespace runs and the CRLF pair. The example grammar
accepts both compact sums and sums with whitespace, leading/trailing horizontal
whitespace, one terminal newline, and blank lines. Those choices appear as
ordinary grammar alternatives. Changing the grammar can make whitespace
required or forbidden at particular positions.

## What a span means

Spans are half-open `[start, end)` intervals counting Unicode code points in
the decoded Python string. They are not byte offsets or display columns. For
example, `😀` occupies one code point and four UTF-8 bytes; `e` plus a combining
accent occupies two code points. CRLF occupies two code points and is one
`NEWLINE` token in the example specification. Text is never normalized.

| Kind | Exact lexeme | Character span |
| --- | --- | --- |
| IDENT | `alpha` | `[0, 5)` |
| HSPACE | two spaces | `[5, 7)` |
| PLUS | `+` | `[7, 8)` |
| HSPACE | one space | `[8, 9)` |
| INT | `123` | `[9, 12)` |
| NEWLINE | CRLF | `[12, 14)` |

The token model has `namespace`, `stream_id`, `kind`, `rule`, `lexeme`, and
`span`, plus its fixed record type. There is no token ordinal. The validator
requires nonempty tokens whose spans partition the full unit consecutively.
It checks the exact text, line/column coordinates, kind catalog, and completion
counts. A missing whitespace token therefore creates a coverage error.

Parser positions and origins use these same endpoints. The scanner joins an
Earley item's current endpoint to a token's start and advances directly to
that token's end. It never increments a token index. Acceptance requires the
whole unit's character length, so matching a prefix cannot accept the input
merely because that prefix's ending offset equals the token count.

Grammar dots still count consumed right-hand-side symbols. Source unit
ordinals and lexeme chunk ordinals also remain where they serve their own
purposes. None of these numbers defines a token's parser position.

## Lexical specifications

Specifications still use JSON version 1 and deterministic longest-candidate
matching; ties use rule order. Every rule must provide `kind`. The `skip`
field is rejected even if its value is false. Unmatched whitespace raises
the same positioned lexical error as any other unmatched character.

The example specification defines `HSPACE` as a run of Unicode whitespace
other than CR/LF, and `NEWLINE` as CRLF, CR, or LF. These are example grammar
choices, not reserved kinds or built-in lexer behavior. A different
specification can use one `WS` kind, distinguish tabs, recognize other Unicode
line separators, or emit individual characters. The supplied
[`characters.json`](specs/characters.json) emits every code point as `CHAR`.

Whitespace inside a larger matched lexical construct remains part of that
token's exact lexeme. The lexer does not split a quoted-string or header rule
after matching it. Applications choose their own rule boundaries.

```python
from spans.tokenizer import Token, load_spec, tokenize

spec = load_spec("spans/specs/expression.json")
records = tokenize("αλ  + 123", spec, namespace="demo", stream_id="example")
for record in records:
    if isinstance(record, Token):
        print(record.kind, repr(record.lexeme),
              record.span.char_start, record.span.char_end)
```

Consume through `StreamEnd` before claiming that a single stream completed.
The source-envelope API and bundle writer similarly require `SourceEnd`.
An error after a valid prefix does not publish a partial archive.

## MM2 and archive contracts

The lexical contract is version **2** and the bundle format version **3**.
Old version-2 bundles are rejected. The distinct `span-*` MM2 predicates
prevent these lexical facts from being mistaken for the original index-based
contract. For the example above, the parser consumes facts of this form:

```lisp
(span-stream demo example 2)
(span-token demo example 0 5 IDENT)
(span-token demo example 5 7 HSPACE)
(span-token demo example 7 8 PLUS)
(span-token demo example 8 9 HSPACE)
(span-token demo example 9 12 INT)
(span-token demo example 12 14 NEWLINE)
(span-end demo example 14)
```

The complete lexical output also declares kinds and the specification
fingerprint. Lexemes use bounded UTF-8 hex chunks:

```lisp
(span-value-size demo example 5 7 2 1)
(span-value-part demo example 5 7 0 h2020)
```

After namespace and stream ID, these value facts are keyed by the token's
start and end. The size fact then gives byte and chunk counts; the part fact
gives a chunk ordinal and encoded bytes. Chunking preserves arbitrary Unicode
and structural characters while respecting MORK's 63-byte atom limit.

Bundles contain `tokens.jsonl`, `tokens.mm2`, `streams.jsonl`, and
`manifest.json`. JSON token records, summary fields, and stream index entries
have no skipped-record representation or skipped counters. Token counts remain
in metadata for resource limits. Byte ranges in `streams.jsonl` locate unit
payloads on disk; they are distinct from character positions in parser facts.
`BundleReader.iter_records()` validates the whole source and file digests;
`read_stream()` validates one bounded unit and its exact MM2 representation.

Load either [`earley.mm2`](earley.mm2) or
[`earley_forest.mm2`](earley_forest.mm2), one engine per MORK space. Both require
the version-2 `span-stream` marker and use character endpoints. The grammar
compiler supplies the existing `grm-*`, demand, and sweep-table facts.

## Splitting and source coordinates

```bash
lexer/.venv/bin/python -m spans.tokenizer \
  --spec spans/specs/expression.json --split-spec spans/specs/lines.json \
  --input spans/examples/lines.txt \
  --namespace demo --stream-id lines \
  --output-dir spans/output/lines

lexer/.venv/bin/python -m spans.grammarc parse \
  --grammar spans/specs/expression_grammar.json --grammar-id expr \
  --tokens spans/output/lines \
  --engine forest --max-trees 10 --max-depth 32 \
  --output-dir spans/output/line_parses
```

The four example units all parse successfully, including the blank final
line. Input reads and UTF-8 chunk boundaries never determine lexical or split
boundaries. Finite-context regex boundaries and literal boundaries remain
supported. Separators stay at the end of the emitted unit and are tokenized;
`retain: gap` and manually supplied gap pieces are rejected. Dropping an empty
unit is allowed because it removes no characters.

Token and forest spans are local to each unit. A `UnitStart` retains the unit's
absolute source span and line/column provenance. Parser result rows and forest
rows expose `source_span`, `position_unit: "unicode-code-point"`, and
`span_origin: "unit"`. To map a local tree endpoint to its source offset, add
the first endpoint of `source_span`. For example, the second example unit has
source span `[14, 21)`, so its local `[2, 3)` identifier occupies source
`[16, 17)`. No token-index lookup is needed.

The parser produces `results.jsonl` and `summary.json`; forest mode additionally
produces `forests.jsonl`. Whitespace is present in packed alternatives and in
concrete tree leaves. Acceptance may be established before all alternatives
are known; `closure_complete`, `forest_complete`, and `enumeration_complete`
retain their separate meanings. Limits can produce incomplete output instead
of grammatical rejection. The parser exits 0 for success, 1 for complete
grammatical rejection, 2 for diagnostics, 3 for incomplete results, and 130 on
interruption.

## Limits and validation

The example splitter limits each unit to 4,096 characters. Split mode defaults
to unlimited total source bytes/characters while preserving the per-unit
limit. Without splitting, the convenience CLI retains its 16 MiB byte and
4 Mi-code-point input ceilings. The parser defaults to 512 tokens per unit;
whitespace tokens count toward that ceiling. Existing wall-time, sweep,
payload, MORK output/address-space, tree-count, and tree-depth limits remain.
Run either command with `--help` for the individual options.

The grammar format still rejects epsilon productions. Optional whitespace is
expressed by alternatives, as in the expression grammar. This implementation
does not introduce implicit whitespace skipping, nullable grammar support,
grapheme segmentation, or layout/indentation semantics.

Run the new suite from `parsing/`:

```bash
lexer/.venv/bin/python -m unittest discover -s spans/tests -t . -v
```

The tests exercise actual MORK recognition and forests, source-offset mapping,
whitespace-sensitive rejection, prefix rejection, ambiguity, cycles, limits,
archive corruption, late-failure cleanup, Unicode and CRLF boundaries, and both
CLIs. Decoder and location regressions were carried over to the new package.
The coexistence test imports both tokenizer implementations in one process.

On 2026-11-29, all **53 tests** in this implementation passed, including actual
MORK runs. The unchanged original suites also passed: **118 lexer tests** and
**85 Earley tests**. The documented expression and four-unit line examples are
exercised through the public CLIs by the new suite.

Large-source performance has not been measured for this implementation. The
existing implementation's benchmark results do not qualify this new contract.
