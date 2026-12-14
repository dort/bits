# Email structure and date parsing

Date: 2026-12-14. Scope agreed from `bits/mm2/email/beginning` and
`bits/mm2/email/input`. Implement the timestamp stage now; the remaining
email stages below are planned work.

Retain explicit contributor and source attribution as components are extended.
The [provenance record](../../PROVENANCE.md) credits the existing lexer, Claude's
Earley/runner work, Remy's span design, MORK contributors, and the algorithms
and standards used here. Link future copied/adapted components to that record.

## Destination

Represent each email as an ordered collection of header occurrences, a
subject, and a body, with links to the original corpus. Preserve repeated
headers, especially `Received`, and unknown header names. Parse structured
header values into further MM2 elements without losing their original text
or source spans. Attachments should be references with optional type, size,
and hash metadata; copying attachment payloads is unnecessary.

The current `spans/` system supplies Python 3.14 tokenization, readable
unquoted MM2 values, source envelopes, archive validation, and MM2 Earley
parsing. Whitespace remains tokenized. Positions count Unicode code points
in decoded text; byte offsets must be recorded separately when corpus byte
ranges are introduced. Never treat the two coordinate systems as equivalent.

## Architecture and stages

1. **Timestamp values, implemented first.** Reuse `spans.tokenizer` with an
   email-date specification. Reuse the MM2 Earley forest engine with a date
   grammar, followed by MM2 semantic rules in the same sweep schedule. Emit
   weekday, day of month, month, year, hour, minute, second, and zone anchor.
   Test the actual `email/input` file, which presently contains 33 dates.
2. **Message and header boundaries.** Introduce a separate email application
   over the generic lexer/parser. Locate the header/body separator, retain
   physical lines and folded continuations, and assign message and header
   occurrence identities. Recognize header names case-insensitively while
   preserving spelling, order, duplicates, raw values, and source locations.
   A malformed header must produce a diagnostic without silently absorbing
   the following message. Select an archive adapter, including mbox if needed,
   only when its input framing and escaping rules have been specified.
3. **Header dispatch.** Emit one header-value unit per occurrence. Dispatch
   `Date`, `Resent-Date`, and the date-time portion of `Received` to the date
   parser. Add address-list and message-ID grammars, then `Received` clauses
   (`from`, `by`, `with`, `id`, `for`, and its timestamp). Handle the separating
   semicolon structurally, respecting comments and other nested syntax.
   Preserve vendor extensions and headers that have no specialized parser.
4. **Other structured headers.** Add MIME parameters, language fields,
   authentication results, DKIM signature tag/value structure, and other
   identified needs. Parsing authentication claims does not verify them;
   cryptographic verification would be a separately specified feature.
5. **Subject and body.** Treat `Subject` as a header with raw text and a
   decoded view. The body starts after the header separator; `Body:` is not
   normally a message header. Decode encoded words and MIME transfer encodings
   under explicit charset/error policies, retaining source mappings. Handle
   multipart boundaries, plain text, HTML, and attachments as separate MIME
   parts. Prefer meaningful HTML content extraction as a later optional step.
6. **Corpus operation.** Define stable corpus identities, byte-range retrieval,
   limits, resumability, duplicate handling, and benchmarks on real archives.
   Keep completion, invalid syntax, semantic invalidity, and resource exhaustion
   distinguishable. Avoid publishing partial result sets as successful runs.

## First-stage contract

The implementation lives in `parsing/email_dates/`; the original `lexer/`
and `earley/` implementations remain separate. Its public tokenizer command
produces the standard version-4 span bundle, including exact whitespace and
unquoted lexical values. The corpus command treats each physical input line
as one timestamp, retaining its line ending. A single-value mode accepts a
folded date value without splitting its continuation lines. These are value
inputs, not a full email or a `Date:` header name plus value.

`day` means the optional weekday; `date` means day of month. Numbers in
semantic output are decimal integers without leading zeroes. Source tokens
retain original spelling and leading zeroes. Month and weekday names use
canonical English three-letter forms. Absent weekday or seconds use `none`;
the parser does not infer values that were not written.

For the first supplied date, the output contains:

```lisp
(email-date mail dates_u0 email_date
  (day Sat) (date 7) (month Nov) (year 2026)
  (hour 16) (minute 25) (second 40) (anchor negative 5 0))
```

Here `mail` is the namespace, `dates_u0` identifies the first input unit, and
`email_date` identifies the grammar. Accompanying facts identify component
spans and the unit's absolute source span. These let later header parsing
relate date fields to their enclosing message without token indices.

The anchor has exactly three values: sign (`positive`, `negative`, or `none`),
hours, and minutes. Numeric zones retain the written sign: `+0000` becomes
`(anchor positive 0 0)`, while `-0000` becomes `(anchor negative 0 0)` and
retains its meaning of unspecified local timezone. `UT` and `GMT` have
`(anchor none 0 0)`. Known obsolete US abbreviations can be mapped explicitly;
other abbreviations and absent zones must not guess the machine's timezone.
Offset minutes support 0 through 59, including 15 and 45. Nepal's +05:45
demonstrates why whole/half-hour-only handling would lose valid information.
The numeric zone syntax has two hour digits and two minute digits; it is not
restricted to a catalog of currently inhabited civil timezones.

Supported first-stage syntax: case-insensitive three-letter weekdays/months,
one- or two-digit day of month, four-digit years 1900–9999, two-digit hour and
minute, optional two-digit seconds, required zone, spaces/tabs and CRLF
folding at date whitespace positions, and trailing comments including nesting
and quoted pairs. Line-oriented corpus input accepts LF or CRLF terminators.
Calendar checks validate month lengths, Gregorian leap years, and a supplied
weekday. Seconds 60 are retained for leap-second notation; verifying an actual
historical leap-second event requires a separate policy/data source.

Two-/three-digit obsolete years, longer years, obsolete comments between all
date components, unsupported timezone names, and repair of malformed dates
are later scope. This first stage is an explicitly bounded email-date profile,
not a claim to implement every obsolete form of Internet Message Format.

## Python and MM2 responsibilities

Python recognizes lexical classes and preserves their text. It does not use
`email.utils`, `datetime`, or a full-date regular expression to extract the
requested values. The MM2 grammar determines field roles. MM2 rules derive
values from the accepted forest and use existing Rust `pure` integer
operations to normalize numbers, separate offset hours/minutes, and perform
calendar validation. No new Rust operation is needed.

Extend the shared span runner to load trusted semantic rule modules and
return their derived facts. All changing semantic predicates must participate
in convergence comparisons; an unchanged Earley chart alone cannot establish
that semantic extraction has finished. Preserve existing timeout, output,
memory, and sweep limits. Semantic output has its own completion indication.
The date command distinguishes syntactic rejection from calendar/range
rejection and incomplete computation. Both generic engines retain their
existing behavior when no semantic module is loaded.

## Alternatives considered

| Approach | Benefits | Costs / decision |
| --- | --- | --- |
| Python's email/date parser | Mature and quick to integrate | Would perform the requested parsing outside MM2; unsuitable as implementation, useful as an independent test oracle where semantics agree. |
| A separate hand-written MM2 date recognizer | Small for one rigid timestamp form | Duplicates parsing and execution mechanisms and grows awkwardly with comments/folding. |
| Existing span Earley engine plus MM2 semantic rules | Reuses whitespace, spans, forests, and bounded execution; prepares structured-header work | Requires a small shared runner extension and explicit semantic convergence; chosen. |

The source fixture uses one date per line, but email headers may fold across
lines. Keep line splitting a corpus input choice, never a date grammar rule
that globally discards newlines. Future header extraction will pass the
complete value with its parent source mapping.

## Validation and completion criteria

- Baseline: all 60 existing span tests pass before this work.
- Reconstruct exact input from tokenizer output, including whitespace and
  line endings; validate full and indexed bundle reads.
- Execute actual MORK for all supplied dates and inspect all eight elements,
  source order, and spans. The first result must match the example above.
- Exercise positive, negative, whole-hour, half-hour, quarter-hour, zero,
  and negative-zero offsets; absent weekday/seconds; letter case; folding;
  nested/escaped trailing comments; and EOF without a line terminator.
- Reject invalid month/day combinations, non-leap February 29, mismatched
  weekdays, bad time/offset ranges, missing zones, trailing junk, and partial
  matches. Preserve `incomplete` when limits stop a run.
- Verify the shared runner's semantic closure with a derivation that continues
  after Earley recognition stabilizes, and run the existing span regression
  suite after changes.
- Publish runnable commands and a generated result set for `email/input`.

## Open decisions intentionally deferred

- **MORK symbol-size and expression-arity limits**, including the currently
  discussed 63-character/byte and 63-arity boundaries. Decide representations
  for large values/structures with the user later; do not change MORK, split
  long symbols, or add new encodings to solve them in this stage.
- Exact archive framing, malformed-message recovery, source byte/character
  mappings across charset decoding, and stable identities across corpus edits.
- Obsolete date forms, repair versus strict acceptance, long-year support,
  ambiguous timezone names, and historical leap-second validation.
- Encoded subject policy, MIME nesting limits, attachment hash semantics
  (encoded or decoded bytes), and HTML extraction goals.

## Implementation record

The first stage is implemented in [email_dates/](../../email_dates/README.md).
Python emits the existing span bundle; the shared MM2 Earley forest engine
and `email_dates/date.mm2` produce validated fields. The shared runner now
loads semantic modules, tracks all their changing predicates in convergence,
and returns their facts with an explicit completion flag.

On 2026-12-14, the supplied input produced **33 units, 594 tokens, and 33
accepted timestamp results**, with all eight elements and component spans.
The 11 date tests pass, as do the 61 span tests, including the new semantic
convergence regression. Date tests include real MORK execution, an independent
calendar oracle, all source-fixture values, quarter-hour and negative-zero
offsets, folding/nested comments, invalid dates, and resource exhaustion.
The generated example is under `email_dates/output/input-20261214/`.

Full message/header extraction, subject/body decoding, MIME and attachments,
obsolete date-profile expansion, and the MORK size/arity decisions remain
future work. The original generic `lexer/` and `earley/` packages were not
changed by this date implementation.

## References

- [Internet Message Format: date-time and semantic requirements](https://www.rfc-editor.org/rfc/rfc5322.html#section-3.3).
- [Internet Message Format: obsolete date syntax and timezone names](https://www.rfc-editor.org/rfc/rfc5322.html#section-4.3).
- [IANA timezone source: Asia/Kathmandu uses +05:45](https://data.iana.org/time-zones/tzdb/asia).
- Local application outline: `bits/mm2/email/beginning`.
