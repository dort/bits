# Readable MM2 values for the span pipeline

2026-12-02. Replace hex-encoded lexemes in `parsing/spans/` with unquoted
Unicode atoms. The user explicitly excludes quoting, defers the MORK 63 limits,
and authorizes named whitespace tokens and grammar-based whitespace grouping.

## Representation

Ordinary values such as `abc`, `β`, `alpha`, `123`, and `+` are bare atoms.
Whitespace and MM2 syntax characters use named, counted expressions, for
example `(SPACE 1)`, `(TAB 1)`, `(NEWLINE 1)`, `(LINEFEED 1)`, and `(LPAREN 1)`.
`NEWLINE` denotes carriage return in value data; `LINEFEED` denotes LF, so a
CRLF pair remains distinguishable from either character alone. Other
nonprinting Unicode characters use `(CODEPOINT decimal-value repeat-count)`.
The two integers denote a Unicode scalar value and a positive repetition count.

A lexeme becomes an ordered sequence of maximal bare-text runs and repeated
special-character runs. There are no fixed-size byte chunks. In
`span-value-part`, the final value is either a bare atom or a named expression.
A literal word `SPACE` therefore differs from the expression `(SPACE 1)`.
The sequence ordinal reconstructs a lexeme; it is not a parser token index.
The size fact records the original UTF-8 byte count and number of parts and is
emitted after the parts, allowing the encoder to stream them.

The lexical contract advances to 3 and bundles to 4. Update the writer, both
reader paths, both MM2 engine guards, decoder, CLI metadata, tests, and docs
together. Older bundles must be regenerated. JSON record text remains exact;
MM2 file bytes become UTF-8. SHA-256 fingerprints remain hex digests because
they represent hashes, not encoded lexical text.

The expression example emits individual `SPACE` and `TAB` tokens. Its `spacing`
nonterminal combines one or more horizontal whitespace tokens. Individual CR
and LF characters are `NEWLINE` and `LINEFEED` tokens. The `linebreak`
nonterminal recognizes CR, LF, or CR followed by LF. Optional spacing uses
explicit alternatives; no implicit skip or epsilon production is introduced.

## Alternatives

- Quote arbitrary strings: preserves text, but the user explicitly rejected
  quoting. MORK also retains the quote/escape spelling as symbol bytes rather
  than interpreting it as JSON string contents.
- Output raw whitespace or parentheses: changes the MM2 expression structure
  and cannot preserve those characters as standalone atoms.
- Omit their MM2 values and rely only on JSON: loses the ability to reconstruct
  exact lexemes from MM2. Named expressions preserve that ability and keep the
  ordinary text directly readable.

The local MORK reader was inspected in `frontend/src/bytestring_parser.rs` and
`kernel/src/space.rs`. Actual MORK load/dump preserved all four requested bare
examples exactly. Non-interned symbols still have a separate 63-byte limit;
the user has deferred this work. Do not silently restore size-based chunking
or claim long-symbol runtime support. Serialization and Python round trips can
cover longer values; actual MORK verification uses values within its existing
limit. There is no change to MORK itself.

## Validation

Baseline: all 53 span-pipeline tests passed. A new regression test failed for
all four requested examples because the old encoder emitted hex.

Verify readable literals, named whitespace, ambiguous-looking literal names,
mixed text, structural characters, Unicode, CRLF, malformed parts, UTF-8 byte
ranges, and published-archive round trips. Run both parser engines and check
that individual spaces/tabs remain in forests while the grammar combines them.
Exercise real MORK load/dump for ordinary and structural values. Retain tests
for oversized symbols as serialization-only evidence of the deferred scope.

Completed verification: all **60 span-pipeline tests passed** on 2026-12-02.
Real MORK load/dump preserved bare Unicode values and named structural values,
and both Earley engines passed their CLI and forest tests. Mixed spaces, tabs,
CR, and LF are retained as individual example tokens and combined by grammar.
