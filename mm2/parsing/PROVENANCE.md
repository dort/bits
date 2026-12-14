# Parsing code provenance and attribution

Recorded 2026-12-14. Keep this file, its source links, and existing source
notices when extending or copying these components. This records contributions
and dependencies; it does not replace upstream licenses or assign ownership.

## Project contributions and source lineage

The project is directed and maintained by **charlie derr**. Git commits are
usually recorded under that name, including work developed with AI assistants;
the commit author alone does not identify every implementation contributor.
The following assignments are supported by commit messages, the retained
handoff documents, and the development conversation.

| Component used by the email-date implementation | Provenance and credited work |
| --- | --- |
| `lexer/tokenizer/` | Original Python 3.14 generic lexer implemented with **OpenAI Codex**, with planning/review input from **Anthropic Claude**, under charlie derr's direction. First implementation: `4c5068988d2e47ff987b95bb3757dcfb61e2787a`. |
| Source envelopes, bundles, splitter, and source benchmarks | Codex implementation; retained records include [bundle implementation](docs/dev_plans/bundle_v2_implementation.md), [splitter implementation](docs/dev_plans/splitter_implementation.md), and [source benchmarks](docs/dev_plans/source_benchmark_implementation.md). |
| `earley/earley.mm2`, `earley/earley_forest.mm2`, grammar compiler, runner, and forest traversal | Implemented with **Anthropic Claude**, with Codex design/review contributions and subsequent corrections. Engine/compiler commit `40694d40e1f4a71220d2080d841efba3d452b1ee`; runner/forest commit `5165d33ed85845267856f1a99bf90cddbff4aca7`. Both commits explicitly carry a Claude coauthor trailer. See the [dated implementation handoff](docs/dev_plans/claude_implementation_handoff.md). |
| Span-based constituent identity and shared child references | **Remy's contribution**, retained in [remy.mm2](remy.mm2), commit `1cf8fc6`. The [Claude design document](docs/dev_plans/earley_span_forest_parser.md) and [Codex review](docs/dev_plans/review_earley_span_forest_parser.md) describe which ideas were adopted. Credit the source sketch without attributing later engine/runner work solely to it. |
| `spans/tokenizer/` and `spans/grammarc/` | Codex's whitespace-preserving, character-span adaptation of the preceding lexer/parser code, based on `9688058`; introduced in `f97b5d6`, with subsequent changes including `3adf876`. These are derived components and retain the original contributors' attribution. See the [span plan](docs/dev_plans/whitespace_span_pipeline.md) and [readable-value refactor](docs/dev_plans/readable_span_values.md). |
| `email_dates/` and semantic-module support in the span runner | New work developed with Codex on 2026-12-14, under charlie derr's requirements. Imports and extends the components above. The date grammar, MM2 field extraction, CLI, and tests are project-specific implementation work; Python does not delegate production date parsing to an external date library. |

The original span adaptation copied project modules deliberately; the new date
application imports them. Attribution to Claude and Remy therefore remains
applicable even when a caller imports only `spans.*` and never imports the
original `earley.*` package.

## MORK runtime and grounded arithmetic

[MORK — MeTTa Optimal Reduction Kernel](https://github.com/trueagi-io/MORK)
is developed by the **MORK / trueagi-io contributors**. We use its MM2 matcher,
space, execution machinery, and Rust `pure` operations rather than claiming
those implementations as this project's work.

The local checkout inspected for this feature is `/home/ni/repos/m/MORK`,
at `e5519241c8e3df15da9a0a0462c1965c85ea96b5`. This records the inspected source
revision, not a claim that the local executable was reproducibly built from
that exact revision. Its `kernel/src/pure.rs` history credits **Adam Vandervorst**
and **ClarkeRemy** (Git author name), including commits `daa412f`, `d6ebaa3`,
`51553b5`, and `878c961`. Other runtime components have additional contributors;
upstream Git history remains the complete attribution record.

The date rules call these existing integer operations; they neither copy
their Rust implementation nor add a new date-specific native operation.

## Algorithms and specifications

- **Jay Earley**, *An Efficient Context-Free Parsing Algorithm*,
  Communications of the ACM 13(2), 94–102 (1970),
  [original paper](https://www.cs.yale.edu/homes/radev/nlpclass/slides2017/245.pdf),
  DOI `10.1145/362007.362035`. The project-specific MM2 implementation and
  packed-forest representation have the separate contributor history above.
- **Tomohiko Sakamoto**, Gregorian weekday calculation using month offsets
  and a January/February year adjustment. The MM2 calendar check implements
  this method; attribution is also retained beside the rules in
  [date.mm2](email_dates/date.mm2). The method and attribution appear in
  **Steve Summit's comp.lang.c FAQ**, question 20.31 in the
  [archived FAQ posting](https://groups.google.com/g/comp.lang.c.moderated/c/lgDp-iNS8zQ).
  No FAQ prose or C implementation is vendored here.
- **Pete Resnick (editor), IETF RFC 5322**, [Internet Message Format](https://www.rfc-editor.org/rfc/rfc5322.html),
  especially date-time syntax, semantic requirements, and obsolete zones.
  The first-stage grammar implements a documented subset and is not a copy
  of a third-party parser implementation.
- **IANA Time Zone Database contributors**, [Asia timezone source](https://data.iana.org/time-zones/tzdb/asia),
  consulted to confirm non-half-hour offsets such as Nepal's +05:45. Timezone
  data is not bundled and named-region timezone conversion is not implemented.
- **Python Software Foundation and CPython contributors**: Python 3.14 and
  its standard library provide regular expressions, Unicode/JSON handling,
  hashing, and process/file APIs. Standard-library `datetime` appears only
  in date tests as an independent calendar oracle.

## Maintaining this record

For future imported or adapted code, record the source project and URL,
source revision, author/contributor credits, original notices, and the local
files that use it. Distinguish copied code, adapted code, runtime dependencies,
algorithmic ideas, and standards. Link new implementations back to this record
and keep existing attribution when moving code between packages.
