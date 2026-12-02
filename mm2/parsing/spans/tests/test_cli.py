import json
import subprocess
import sys

from spans.tests.support import PROJECT, TempCase


class CliTests(TempCase):
    def command(self, module, *arguments, stdin=None):
        return subprocess.run([sys.executable, "-m", module, *map(str, arguments)],
                              cwd=PROJECT.parent, input=stdin, capture_output=True,
                              timeout=30)

    def make_bundle(self, source="expression.txt", *, split=False):
        target = self.directory / "bundle"
        arguments = ["--spec", PROJECT / "specs/expression.json", "--input", PROJECT / "examples" / source,
                     "--namespace", "demo", "--stream-id", "s", "--output-dir", target]
        if split:
            arguments.extend(["--split-spec", PROJECT / "specs/lines.json"])
        result = self.command("spans.tokenizer", *arguments)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        return target

    def parse(self, bundle, output, engine, *options):
        return self.command("spans.grammarc", "parse", "--grammar", PROJECT / "specs/expression_grammar.json",
                            "--grammar-id", "expr", "--tokens", bundle, "--output-dir", output,
                            "--engine", engine, *options)

    def test_documented_expression_runs_through_both_engines(self):
        bundle = self.make_bundle()
        for engine in ("recognition", "forest"):
            output = self.directory / engine
            options = ("--max-trees", 10, "--max-depth", 32) if engine == "forest" else ()
            result = self.parse(bundle, output, engine, *options)
            self.assertEqual(result.returncode, 0, result.stderr.decode())
            row, = [json.loads(line) for line in (output / "results.jsonl").read_text().splitlines()]
            self.assertEqual(row["recognition"], "accepted")
            self.assertEqual(row["source_span"], [0, 14])
            self.assertEqual(row["position_unit"], "unicode-code-point")
            summary = json.loads((output / "summary.json").read_text())
            self.assertEqual(summary["bundle_version"], 4)
            self.assertEqual(summary["incomplete_results"], 0)
            if engine == "forest":
                forest = json.loads((output / "forests.jsonl").read_text())
                self.assertEqual(forest["source_span"], [0, 14])
                self.assertEqual(forest["graph"]["length"], 14)
                self.assertTrue(forest["graph_complete"])
                tree, = row["trees"]
                leaves = []
                stack = [tree]
                while stack:
                    node = stack.pop()
                    if "t" in node:
                        leaves.append(node)
                    else:
                        stack.extend(reversed(node["children"]))
                self.assertEqual([leaf["t"] for leaf in leaves],
                                 ["IDENT", "SPACE", "SPACE", "PLUS", "SPACE", "INT", "NEWLINE", "LINEFEED"])

    def test_mixed_whitespace_is_combined_by_grammar_rules(self):
        text = " \tβ\t  +\t123 \r\n"
        target = self.directory / "bundle"
        result = self.command("spans.tokenizer", "--spec", PROJECT / "specs/expression.json",
                              "--input", "-", "--namespace", "demo", "--stream-id", "s",
                              "--output-dir", target, stdin=text.encode("utf-8"))
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        records = [json.loads(line) for line in (target / "tokens.jsonl").read_text().splitlines()]
        tokens = [record for record in records if record["type"] == "token"]
        self.assertTrue(all(len(token["lexeme"]) == 1 for token in tokens
                            if token["kind"] in ("SPACE", "TAB", "NEWLINE", "LINEFEED")))
        self.assertEqual([token["kind"] for token in tokens[-2:]], ["NEWLINE", "LINEFEED"])
        output = self.directory / "forest"
        parsed = self.parse(target, output, "forest", "--max-trees", 10, "--max-depth", 32)
        self.assertEqual(parsed.returncode, 0, parsed.stderr.decode())
        row = json.loads((output / "results.jsonl").read_text())
        self.assertTrue(row["enumeration_complete"])
        self.assertEqual(len(row["trees"]), 1)

    def test_split_cli_preserves_line_separators_and_source_spans(self):
        bundle = self.make_bundle("lines.txt", split=True)
        output = self.directory / "forest"
        result = self.parse(bundle, output, "forest", "--max-trees", 10, "--max-depth", 32)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        rows = [json.loads(line) for line in (output / "results.jsonl").read_text().splitlines()]
        self.assertEqual([row["recognition"] for row in rows], ["accepted"] * 4)
        self.assertEqual([row["source_span"] for row in rows], [[0, 14], [14, 21], [21, 28], [28, 29]])
        self.assertTrue(all(row["enumeration_complete"] for row in rows))

    def test_stdin_and_configuration_error_before_source_access(self):
        target = self.directory / "stdin"
        result = self.command("spans.tokenizer", "--spec", PROJECT / "specs/expression.json",
                              "--input", "-", "--namespace", "demo", "--stream-id", "s",
                              "--output-dir", target, stdin="λ \t\r\n".encode())
        self.assertEqual(result.returncode, 0, result.stderr.decode())
        spec = self.directory / "invalid.json"
        spec.write_text(json.dumps({"version": 1, "rules": [
            {"name": "space", "pattern": r"\s+", "skip": True}]}))
        result = self.command("spans.tokenizer", "--spec", spec, "--input", self.directory / "absent",
                              "--namespace", "demo", "--stream-id", "s", "--output-dir", self.directory / "bad")
        self.assertEqual(result.returncode, 2)
        self.assertIn(b"configuration", result.stderr)
        self.assertIn(b"skip", result.stderr)
        self.assertFalse((self.directory / "bad").exists())

    def test_existing_result_and_incomplete_results_remain_explicit(self):
        bundle = self.make_bundle()
        existing = self.directory / "existing"
        existing.mkdir()
        marker = existing / "marker"
        marker.write_text("keep")
        result = self.parse(bundle, existing, "recognition")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(marker.read_text(), "keep")
        output = self.directory / "incomplete"
        result = self.parse(bundle, output, "recognition", "--max-tokens", 1)
        self.assertEqual(result.returncode, 3)
        row = json.loads((output / "results.jsonl").read_text())
        self.assertEqual(row["recognition"], "incomplete")
        self.assertIn("max_tokens", row["reason"])

    def test_original_and_parallel_packages_can_coexist(self):
        script = """
import sys
sys.path.insert(0, 'lexer')
import tokenizer
import spans.tokenizer as spans
assert tokenizer.Token is not spans.Token
assert 'index' in tokenizer.Token.__dataclass_fields__
assert 'index' not in spans.Token.__dataclass_fields__
original = tokenizer.compile_spec({'version': 1, 'rules': [
    {'name':'space','literal':' ','skip':True}]})
assert any(isinstance(r, tokenizer.Skipped) for r in tokenizer.tokenize(
    ' ', original, namespace='demo', stream_id='s'))
new = spans.compile_spec({'version': 1, 'rules': [
    {'name':'space','literal':' ','kind':'HSPACE'}]})
assert any(isinstance(r, spans.Token) for r in spans.tokenize(
    ' ', new, namespace='demo', stream_id='s'))
"""
        result = subprocess.run([sys.executable, "-c", script], cwd=PROJECT.parent,
                                capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr.decode())
