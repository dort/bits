# Whitespace-preserving lexing and character-span parsing

This implementation tokenizes whitespace and uses character endpoints for
MM2 Earley recognition and forest construction. It is an independent sibling
of the existing `lexer/` and `earley/` implementations. Its modules live under
`spans.tokenizer` and `spans.grammarc`; both implementations can be imported in
the same Python process.

This package extends project work by Codex and Claude and incorporates Remy's
span-representation ideas. See [provenance and attribution](../PROVENANCE.md)
for contributors, source commits, and MORK/algorithm credits.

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

The source example is `alpha  + 123\r\n`: fourteen Unicode code points and eight
tokens, including three individual spaces, CR, and LF. The example grammar
accepts both compact sums and sums with whitespace, leading/trailing horizontal
whitespace, one terminal newline, and blank lines. Those choices appear as
ordinary grammar alternatives. Changing the grammar can make whitespace
required or forbidden at particular positions.

## What a span means

Spans are half-open `[start, end)` intervals counting Unicode code points in
the decoded Python string. They are not byte offsets or display columns. For
example, `😀` occupies one code point and four UTF-8 bytes; `e` plus a combining
accent occupies two code points. CRLF occupies two code points and is a
`NEWLINE` token followed by a `LINEFEED` token. Text is never normalized.

| Kind | Exact lexeme | Character span |
| --- | --- | --- |
| IDENT | `alpha` | `[0, 5)` |
| SPACE | one space | `[5, 6)` |
| SPACE | one space | `[6, 7)` |
| PLUS | `+` | `[7, 8)` |
| SPACE | one space | `[8, 9)` |
| INT | `123` | `[9, 12)` |
| NEWLINE | CR | `[12, 13)` |
| LINEFEED | LF | `[13, 14)` |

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
ordinals and lexeme-part ordinals also remain where they serve their own
purposes. None of these numbers defines a token's parser position.

## Lexical specifications

Specifications still use JSON version 1 and deterministic longest-candidate
matching; ties use rule order. Every rule must provide `kind`. The `skip`
field is rejected even if its value is false. Unmatched whitespace raises
the same positioned lexical error as any other unmatched character.

The example specification emits `SPACE` for one space, `TAB` for one tab,
`NEWLINE` for CR, and `LINEFEED` for LF. Other Unicode whitespace uses `HSPACE`.
The grammar's `spacing` nonterminal combines one or more horizontal whitespace
tokens; `linebreak` recognizes CR, LF, or the CRLF pair. Optional spacing is
expressed with alternatives, so no whitespace is silently consumed.

These are example grammar choices, not reserved token kinds or built-in lexer
behavior. A different specification can emit one `WS` token for a run,
recognize other Unicode line separators, or emit individual characters. Its
MM2 value still preserves the exact sequence of characters. The supplied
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

The lexical contract is version **3** and the bundle format version **4**.
Older bundles, including the hex-valued span bundles, must be regenerated.
The distinct `span-*` MM2 predicates
prevent these lexical facts from being mistaken for the original index-based
contract. For the example above, the parser consumes facts of this form:

```lisp
(span-stream demo example 3)
(span-token demo example 0 5 IDENT)
(span-token demo example 5 6 SPACE)
(span-token demo example 6 7 SPACE)
(span-token demo example 7 8 PLUS)
(span-token demo example 8 9 SPACE)
(span-token demo example 9 12 INT)
(span-token demo example 12 13 NEWLINE)
(span-token demo example 13 14 LINEFEED)
(span-end demo example 14)
```

The complete lexical output also declares kinds and the specification
fingerprint. Lexeme values are unquoted Unicode text, including ordinary names,
numbers, and glyphs. Whitespace and syntax characters use named expressions:

```lisp
(span-value-part demo example 0 5 0 alpha)
(span-value-size demo example 0 5 5 1)
(span-value-part demo example 5 6 0 (SPACE 1))
(span-value-part demo example 7 8 0 +)
(span-value-part demo example 9 12 0 123)
(span-value-part demo example 12 13 0 (NEWLINE 1))
(span-value-part demo example 13 14 0 (LINEFEED 1))
```

After namespace and stream ID, these value facts are keyed by the token's
start and end. Each part fact gives a sequence ordinal and either a bare atom
or a named expression. The size fact follows the parts and gives the original
UTF-8 byte count and number of parts. For example, `β` appears directly as `β`
and counts as two UTF-8 bytes. A plain word remains one part regardless of its
length; there is no fixed-size hex chunking.

For a whitespace-run token, two spaces are represented by `(SPACE 2)`. Mixed
space, tab, CR, and LF runs remain ordered parts. `LPAREN`, `RPAREN`, `DQUOTE`,
`APOSTROPHE`, `SEMICOLON`, `DOLLAR`, and `BACKSLASH` similarly name characters
that should not become MM2 syntax. `NBSP`, `LINE_SEPARATOR`, and
`PARAGRAPH_SEPARATOR` cover common Unicode whitespace; other nonprinting
characters use `(CODEPOINT decimal-value repeat-count)`. The first integer is
the Unicode scalar value and the second is a positive repetition count.
A literal word `SPACE` is a bare atom, distinct from `(SPACE 1)`.

The Python `encode_lexeme()` API returns the original UTF-8 byte count and an
iterator of `(part_index, value)` pairs. `decode_lexeme(parts, byte_count=...,
part_count=...)` reconstructs the original text, including unordered parts from
a MORK dump, and rejects missing/duplicate parts and inconsistent sizes. There
is no quoting or hex decoding. Specification fingerprints remain SHA-256 hex
digests; those are hashes, not encoded lexemes.

As requested, this change defers MORK's size limits. Long atoms are emitted
whole. The current non-interning reader can truncate a symbol beyond 63 UTF-8
bytes, a separate issue from the arity limit. Long-value tests cover
serialization and Python reconstruction; runtime tests use symbols within the
existing limit. The [refactor plan](../docs/dev_plans/readable_span_values.md)
records the inspected MORK behavior and the representation choices.

Bundles contain `tokens.jsonl`, `tokens.mm2`, `streams.jsonl`, and
`manifest.json`. `tokens.mm2` is UTF-8. JSON token records, summary fields, and stream index entries
have no skipped-record representation or skipped counters. Token counts remain
in metadata for resource limits. Byte ranges in `streams.jsonl` locate unit
payloads on disk; they are distinct from character positions in parser facts.
`BundleReader.iter_records()` validates the whole source and file digests;
`read_stream()` validates one bounded unit and its exact MM2 representation.

Load either [`earley.mm2`](earley.mm2) or
[`earley_forest.mm2`](earley_forest.mm2), one engine per MORK space. Both require
the version-3 `span-stream` marker and use character endpoints. The grammar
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

## Semantic rule modules

Applications can supply trusted monotone MM2 rules through the Python runner's
`semantic_rules` paths and `semantic_heads` predicate names. Modules use the
engine's `prule` sweep schedule. Every changing module predicate must be
declared in `semantic_heads`, and each derived fact must begin with its head,
namespace, stream ID, and grammar ID. All these facts participate in closure
comparisons alongside the chart/forest. The returned `UnitResult` carries
`semantic_facts` and `semantic_complete`; the latter is `None` when no module
is requested. Summary output records the module paths and content hashes.

The [email timestamp application](../email_dates/README.md) uses this interface
to extract and validate fields in MM2. It follows accepted forest paths before
reading field values, avoiding speculative nodes from unsuccessful parses.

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

The original 2026-11-29 implementation passed 53 tests, plus the unchanged
original lexer and Earley suites (118 and 85 tests). The readable-value refactor
adds tests for bare Unicode atoms, named whitespace/syntax characters, mixed
spacing, malformed parts, and real MORK load/dump reconstruction. The documented
expression and four-unit line examples are exercised through the public CLIs.
All **60 span-pipeline tests passed** on 2026-12-02, including the real MORK
round-trip and both parser engines.

Large-source performance has not been measured for this implementation. The
existing implementation's benchmark results do not qualify this new contract.
