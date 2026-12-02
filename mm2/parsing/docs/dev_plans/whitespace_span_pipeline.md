# Whitespace-preserving character-span pipeline

Started 2026-11-29. The user explicitly requests a parallel implementation under
`parsing/`, leaving the current lexer and Earley implementations available.

Update 2026-12-02: the original MM2 value representation and example whitespace
grouping described below are superseded by the
[readable-value refactor](readable_span_values.md). Current commands and
contracts are documented in [`spans/README.md`](../../spans/README.md).

## Contract and scope

Create the independent Python package `spans/`, with its own tokenizer,
grammar compiler/runner, two MM2 engines, examples, and tests. Fork the relevant
production modules from commit `9688058`, which includes parser corrections
from `92cea92`. Use relative imports inside this package, so importing it does
not substitute modules in the existing implementation. Do not copy virtual
environments, generated output, benchmarks, or historical reviews.

Every lexical rule must name a token kind. Reject `skip`, including false
values, and remove skipped records and skipped counters from this contract.
Whitespace has no special exemption from matching or validation: a specification
must match it like every other character, or lexing fails at that character.
Examples distinguish runs of horizontal whitespace (`HSPACE`) from line breaks
(`NEWLINE`, with CRLF as one token); applications may choose different rules.

Remove the token ordinal from the token model. A token's identity is its
namespace, stream ID, and half-open character span. Character offsets count
Python Unicode code points, not UTF-8 bytes, grapheme clusters, or display
columns. A nonempty unit's tokens must partition its full text consecutively,
without overlap, holes, or zero-length tokens. Token counts remain useful for
resource limits and summaries; they do not determine parser positions.

The lexer contract becomes version 2 and the bundle contract version 3. Lexical
and grammar specification JSON remain version 1, with the new lexical compiler
requiring `kind` on every rule. Old bundles are rejected, not guessed or
silently converted. MM2 lexical predicates use the distinct `span-` prefix:

```text
(span-stream NS S 2)
(span-kind NS S K)
(span-token NS S A B K)
(span-value-size NS S A B BYTES CHUNKS)
(span-value-part NS S A B PART HEX)
(span-end NS S C)
```

Here `NS` is a namespace, `S` a stream ID, `K` a token kind, and `A`/`B` the
token's inclusive starting and exclusive ending code-point offsets. `BYTES`
counts UTF-8 bytes, `CHUNKS` counts encoded chunks, `PART` is a transport-chunk
ordinal, and `HEX` is one safe hex-encoded chunk. `C` is the unit's character
length. The specification fingerprint remains transported as two bounded
digest atoms. Transport chunk ordinals and grammar dots are not token indices.

Both MM2 engines scan by joining an item's current character endpoint to the
next token's starting endpoint. Acceptance requires reaching the character
length in `span-end`. Forest nodes, packed alternatives, and concrete tree
leaves carry those same character spans. Result metadata declares the offset
unit and local origin, and includes the parsing unit's absolute source span.

Whitespace consumption is expressed in grammar productions. There is no
implicit whitespace transition in either engine. Retain the current grammar's
nonempty-production restriction: optional whitespace is written as explicit
alternatives, not by adding nullable-grammar behavior in this change.

Preserve incremental decoding, finite-context splitting, source provenance,
bounded unit reads, archive validation, atomic publication, convergence checks,
resource limits, and bounded forest enumeration. The new splitter retains
separators at the end of emitted units. Reject `retain: gap` and manual gap
pieces; otherwise a whitespace separator could bypass tokenization. Empty
pieces may still be dropped because they contain no source characters.

## Alternatives considered

1. Change the existing example's skip rule into a token rule. This is a useful
   proof that whitespace tokens already fit the matching algorithm, but it
   leaves token-index MM2 facts, archive schemas, and parser output unchanged.
   It does not implement the requested span contract.
2. Add a mode to the existing packages. This shares more code but mixes two
   incompatible token identities and archive schemas in one implementation.
   The user explicitly requested an adjacent implementation instead.
3. Fork the production modules into one independent package and change the
   contract throughout. This duplicates established support code but keeps
   both implementations runnable and imports unambiguous. This is the chosen
   approach; future fixes to common mechanisms must be assessed in both copies.

Use unit-local character coordinates rather than absolute coordinates inside
each independent MORK space. This preserves the existing per-unit execution
model and a zero origin for each grammar demand. Adding the unit's source
start to any local endpoint yields its absolute source offset without mapping
through token ordinals.

## Implementation and verification

1. Establish the original test baseline and preserve its files unchanged.
2. Fork modules, change models/specifications/validation/serialization, and
   migrate the new envelope and archive implementations to the new records.
3. Change both MM2 engines, forest interpretation, result metadata, and CLIs.
4. Add whitespace-sensitive expression and line-splitting examples, with exact
   lexical and parser facts documented.
5. Validate token coverage, Unicode and CRLF spans, chunk reconstruction,
   archive/index/MM2 consistency, corruption rejection, late-failure cleanup,
   old-contract rejection, split provenance, and grammar-sensitive whitespace.
6. Exercise both engines under actual MORK, including rejection, incomplete
   runs, ambiguity, cycles, forest leaves, and multi-unit source mapping. Check
   that parser positions use character endpoints that differ from token counts.
7. Run the new suite and confirm the original suites still pass. Record the
   actual commands and limitations in `spans/README.md`.

Baseline: 118 lexer tests and 85 Earley tests passed on 2026-11-29 with the
repository's Python 3.14 environment and release MORK binary.

## Completed implementation

The independent package, versioned archives, both character-span MM2 engines,
source-coordinate result metadata, examples, and documentation are present in
[`spans/`](../../spans/README.md). The new suite passed 53 tests, including
real MORK runs and public CLI examples. The original 118 lexer tests and 85
parser tests passed again after implementation. No existing implementation
files were changed. Large-source benchmarks for the new contract remain a
separate follow-up; the prior pipeline's measurements are not reused as
performance evidence for this version.
