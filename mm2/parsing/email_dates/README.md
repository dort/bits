# Email timestamp tokenizer and MM2 parser

Python 3.14 tokenizes timestamp values using the existing whitespace-preserving
span lexer. The MM2 Earley forest engine recognizes their structure;
[`date.mm2`](date.mm2) extracts fields and checks numeric ranges, month lengths,
leap years, and weekdays using MORK's Rust `pure` operations.

This extends work by Claude, Codex, and Remy and depends on MORK and established
algorithms. See [explicit provenance and attribution](../PROVENANCE.md),
including source commits and upstream credits. The [broader email plan](../docs/dev_plans/email_headers_and_dates.md)
covers whole headers, body/subject, structured sub-parsing, and attachment
references. Only timestamp values are implemented at this stage.

## Run the supplied input

From `bits/mm2/parsing/`:

```bash
lexer/.venv/bin/python -m email_dates tokenize \
  --input ../email/input \
  --output-dir email_dates/output/example/tokens

lexer/.venv/bin/python -m email_dates parse \
  --tokens email_dates/output/example/tokens \
  --output-dir email_dates/output/example/parsed
```

Each destination must be new. The tokenizer emits a standard version-4 bundle:
`tokens.mm2`, `tokens.jsonl`, `streams.jsonl`, and `manifest.json`. Each physical
line is a separate timestamp; its LF or CRLF terminator remains tokenized.
The parser emits `dates.mm2`, `results.jsonl`, and `summary.json`.

The actual run recorded on 2026-12-14 used `email_dates/output/input-20261214/`:
33 timestamp units, 594 tokens, and 33 accepted dates. The generated files are
ignored outputs and can be reproduced with the commands above. A new run's
summary records the grammar fingerprint, MM2 engine/module hashes, and limits.

For a complete date value containing folded continuation lines, add
`--single-value` to `tokenize`. This preserves the whole input as one unit.
Inputs are date values: omit the enclosing `Date:` header name. A future
header parser will provide values and their enclosing-message locations.

Set `MORK=/absolute/path/to/mork`, or pass `parse --mork ...`, to choose a
runtime. The default is `/home/ni/repos/m/MORK/target/release/mork`.
No Python package installation is needed when running from `parsing/`.

## Elements and locations

The first line of `email/input` is `Sat, 07 Nov 2026 16:25:40 -0500`.
Its semantic result is:

```lisp
(email-date mail dates_u0 email_date
  (day Sat) (date 7) (month Nov) (year 2026)
  (hour 16) (minute 25) (second 40) (anchor negative 5 0))
```

`mail` is the namespace, `dates_u0` is the unit identity, and `email_date`
identifies the grammar. `day` is the weekday; `date` is the day of the month.
Numeric values are normalized to unpadded decimal atoms by MM2 `pure` calls.
Raw tokens retain `07`, `-`, and `0500`, and all intervening whitespace.

Additional facts connect fields to the original input:

```lisp
(email-date-source mail dates_u0 dates 0 32)
(email-date-status mail dates_u0 email_date accepted complete)
(email-date-span mail dates_u0 email_date date 5 7)
(email-date-span mail dates_u0 email_date anchor 26 31)
```

Source ranges include a unit's terminal line ending. Field spans are local,
half-open character ranges and exclude separators outside that field. Add the
unit's absolute start to a field endpoint to recover its source endpoint.
`results.jsonl` records the same mapping, parsed fields, syntax verdict,
semantic verdict, completion flag, and sweep budgets. MM2 atom values remain
strings in JSON, including numeric atoms; spans are JSON integers.

## Supported values

- Optional case-insensitive weekday with comma; one-/two-digit day of month;
  three-letter month; four-digit year 1900–9999.
- Two-digit hour and minute with optional two-digit seconds. An omitted
  weekday or second becomes `none`, with no fabricated field span.
- Required numeric `+HHMM` / `-HHMM` zone, or explicit mappings for `UT`, `GMT`,
  `EST`, `EDT`, `CST`, `CDT`, `MST`, `MDT`, `PST`, and `PDT`.
- Spaces, tabs, CRLF followed by whitespace at folding positions, and trailing
  comments including nested parentheses and escaped characters.
- Gregorian calendar validity and weekday agreement. Seconds 60 are retained
  as leap-second notation; actual historical leap-second occurrence is not
  verified.

Anchor values are sign, hours, and minutes. Examples:

| Input zone | MM2 anchor |
| --- | --- |
| `-0500` | `(anchor negative 5 0)` |
| `+0530` | `(anchor positive 5 30)` |
| `+0545` | `(anchor positive 5 45)` |
| `-0030` | `(anchor negative 0 30)` |
| `+0000` | `(anchor positive 0 0)` |
| `-0000` | `(anchor negative 0 0)` |
| `GMT` or `UT` | `(anchor none 0 0)` |

The sign applies to the entire offset. Zero minutes are emitted explicitly.
Minutes may be 0–59; Nepal uses +05:45, as recorded in the
[IANA Asia timezone source](https://data.iana.org/time-zones/tzdb/asia).
The two-digit hour field follows email syntax, rather than checking against a
catalog of currently inhabited timezones. Unknown zone abbreviations and
missing zones are rejected. No timezone is taken from the machine running it.

`-0000` denotes an unspecified local timezone, while `+0000` identifies a
zero offset. Keeping their signs preserves this distinction from
[RFC 5322](https://www.rfc-editor.org/rfc/rfc5322.html#section-3.3).
`none` is the absent written sign of a recognized zero-offset alphabetic zone;
it does not mean that a required zone was missing.

The first-stage profile excludes obsolete short years, years over four digits,
comments between arbitrary date components, unsupported alphabetic zones,
and malformed-input repair. Full RFC 5322/obsolete syntax support remains
planned. MORK symbol-size and arity decisions also remain open, as requested.

## Execution and verification

The module walks only forest prefixes reachable from a fully accepted root.
It derives component values from those spans, then emits a complete date only
after calendar and range checks. Numbers inside comments cannot become date
fields. All eleven changing semantic predicates participate in the shared
runner's convergence check.

The parser preserves the existing process, dump-size, wall-time, and token
limits. Exit status is 0 for completed valid dates, 1 for completed rejection,
2 for diagnostics, 3 for incomplete computation, and 130 for interruption.
An accepted date can still have incomplete computation; inspect `complete`
and the exit status before claiming a completed result set. Result directories
are staged and published atomically.

```bash
lexer/.venv/bin/python -m unittest discover -s email_dates/tests -t . -v
lexer/.venv/bin/python -m unittest discover -s spans/tests -t . -v
```

Tests execute MORK, compare supplied dates against Python's standard library
as an independent oracle, check exact lexical preservation and spans, and
exercise offsets, folding/comments, calendar errors, rejection, and limits.
Production code never uses the standard-library date parser to derive fields.
Verified on 2026-12-14: all 11 date tests and all 61 span tests pass.
