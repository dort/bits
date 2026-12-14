"""Run MM2 date parsing and publish its derived fields with source spans.

Python selects and renders MM2-produced facts; it does not parse date values
or calculate their numeric/calendar meanings.
"""

import hashlib
import json
import os
from pathlib import Path
import tempfile

from spans.grammarc import Runner, load_grammar
from spans.grammarc.facts import render, select
from spans.tokenizer.model import OutputError
from spans.tokenizer.serialize import publish_directory

PROJECT = Path(__file__).resolve().parent
GRAMMAR_PATH = PROJECT / "specs/grammar.json"
RULES_PATH = PROJECT / "date.mm2"
GRAMMAR_ID = "email_date"
SEMANTIC_HEADS = (
    "dt-walk", "dt-node", "dt-number", "dt-field", "dt-span", "dt-zone",
    "dt-calendar", "dt-valid-date", "dt-valid", "email-date", "email-date-span",
)


def date_runner(**options):
    """The shared bounded runner with the date grammar and semantic module."""
    return Runner(load_grammar(GRAMMAR_PATH), GRAMMAR_ID, engine="forest",
                  semantic_rules=(RULES_PATH,), semantic_heads=SEMANTIC_HEADS,
                  work_dir=PROJECT / "output/runtime", **options)


def result_row(unit):
    """Select MM2 semantic output and distinguish syntax from date validity."""
    key = (unit.namespace, unit.stream_id, GRAMMAR_ID)
    dates = select(unit.semantic_facts, "email-date", *key)
    if len(dates) > 1:
        raise RuntimeError(f"conflicting MM2 date meanings for {unit.stream_id}")
    if dates:
        status, reason = "accepted", unit.reason
    elif unit.recognition == "rejected":
        status, reason = "rejected", "timestamp syntax outside the supported profile"
    elif unit.semantic_complete:
        status, reason = "rejected", "invalid field width, range, calendar date, or weekday"
    else:
        status, reason = "incomplete", unit.reason
    fields = None
    if dates:
        date, = dates
        fields = {field[0]: list(field[1:]) if field[0] == "anchor" else field[1]
                  for field in date[4:]}
    spans = {fact[4]: [int(fact[5]), int(fact[6])]
             for fact in select(unit.semantic_facts, "email-date-span", *key)}
    return {"namespace": unit.namespace, "source_id": unit.source_id,
            "stream_id": unit.stream_id, "unit_index": unit.unit_index,
            "source_span": list(unit.source_span),
            "position_unit": unit.position_unit, "span_origin": unit.span_origin,
            "status": status, "syntax": unit.recognition,
            "complete": unit.semantic_complete is True,
            "reason": reason, "fields": fields, "field_spans": spans,
            "budgets": list(unit.budgets)}, dates


def parse_bundle(bundle_path, output_dir, **options):
    """Publish date results atomically. Return the summary and command status."""
    runner = date_runner(**options)
    destination = Path(output_dir).absolute()
    if os.path.lexists(destination):
        raise OutputError("output directory already exists", source=str(destination))
    destination.parent.mkdir(parents=True, exist_ok=True)
    counts = {"accepted": 0, "rejected": 0, "incomplete": 0}
    unfinished = 0
    with tempfile.TemporaryDirectory(prefix=f".{destination.name}.",
                                     dir=destination.parent) as temporary:
        staging = Path(temporary)
        with (staging / "dates.mm2").open("x", encoding="utf-8") as facts, \
             (staging / "results.jsonl").open("x", encoding="utf-8") as rows:
            for unit in runner.run_bundle(bundle_path):
                row, dates = result_row(unit)
                counts[row["status"]] += 1
                unfinished += not row["complete"]
                rows.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
                # Include identity and absolute unit range even for rejected units.
                facts.write(render(("email-date-source", unit.namespace, unit.stream_id,
                                    unit.source_id, *(str(n) for n in unit.source_span))) + "\n")
                facts.write(render(("email-date-status", unit.namespace, unit.stream_id,
                                    GRAMMAR_ID, row["status"],
                                    "complete" if row["complete"] else "incomplete")) + "\n")
                for fact in sorted(dates, key=render):
                    facts.write(render(fact) + "\n")
                for fact in sorted(select(unit.semantic_facts, "email-date-span",
                                          unit.namespace, unit.stream_id, GRAMMAR_ID), key=render):
                    facts.write(render(fact) + "\n")
        summary = {
            "bundle": str(bundle_path), "grammar": str(GRAMMAR_PATH),
            "grammar_fingerprint": runner.grammar.fingerprint,
            "engine": str(runner.engine_path),
            "engine_sha256": hashlib.sha256(runner.engine_path.read_bytes()).hexdigest(),
            "semantic_modules": runner.semantic_modules,
            "semantic_heads": list(SEMANTIC_HEADS),
            "units": sum(counts.values()), "counts": counts,
            "incomplete_results": unfinished,
            "limits": {"initial_rounds": runner.initial_rounds,
                       "max_sweeps": runner.max_sweeps,
                       "timeout_seconds": runner.timeout_seconds,
                       "max_dump_bytes": runner.max_dump_bytes,
                       "max_process_bytes": runner.max_process_bytes,
                       **runner.read_limits},
        }
        (staging / "summary.json").write_text(json.dumps(summary, indent=2) + "\n",
                                             encoding="utf-8")
        publish_directory(staging, destination)
    code = 3 if unfinished else 1 if counts["rejected"] else 0
    return summary, code
