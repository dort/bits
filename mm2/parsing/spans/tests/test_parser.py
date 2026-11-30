import io

from spans.grammarc import Runner, compile_grammar
from spans.tokenizer import (DecodedStream, compile_split_spec, source_records,
                             split_chunks, write_bundle)
from spans.tests.support import TempCase, envelope, lexical


def grammar(*alternatives):
    return compile_grammar({"version": 1, "start": "start", "productions": [
        {"name": f"p{i}", "lhs": "start", "rhs": [{"t": kind} for kind in kinds]}
        for i, kinds in enumerate(alternatives)]})


class ParserTests(TempCase):
    def parse(self, text, compiled, engine="recognition", **options):
        target = self.directory / f"bundle{len(list(self.directory.iterdir()))}"
        write_bundle(envelope(text), target)
        runner = Runner(compiled, "g", engine=engine, work_dir=self.directory / "work", **options)
        result, = runner.run_bundle(target)
        return result

    def test_both_engines_use_character_spans_and_retain_whitespace_leaves(self):
        text = "αλ  + 123\r\n"
        kinds = ("WORD", "HSPACE", "PLUS", "HSPACE", "INT", "NEWLINE")
        for engine in ("recognition", "forest"):
            with self.subTest(engine=engine):
                options = dict(max_trees=10, max_depth=10) if engine == "forest" else {}
                result = self.parse(text, grammar(kinds), engine, **options)
                self.assertEqual(result.recognition, "accepted")
                self.assertTrue(result.closure_complete)
                self.assertEqual(result.source_span, (0, len(text)))
                if engine == "forest":
                    self.assertTrue(result.forest_complete)
                    self.assertTrue(result.enumeration_complete)
                    self.assertEqual(result.graph["position_unit"], "unicode-code-point")
                    self.assertEqual(result.graph["span_origin"], "unit")
                    tree, = result.trees
                    self.assertEqual(tree["span"], [0, len(text)])
                    self.assertEqual([leaf["t"] for leaf in tree["children"]], list(kinds))
                    self.assertEqual([text[s:e] for s, e in
                                      (leaf["span"] for leaf in tree["children"])],
                                     ["αλ", "  ", "+", " ", "123", "\r\n"])

    def test_whitespace_must_be_consumed_by_the_grammar(self):
        for engine in ("recognition", "forest"):
            result = self.parse("abc + 123", grammar(("WORD", "PLUS", "INT")), engine)
            self.assertEqual(result.recognition, "rejected")
            self.assertTrue(result.closure_complete)

    def test_end_is_source_length_not_token_count_or_prefix(self):
        # Three tokens, but offset 3 ends only the prefix "ab ".
        for engine in ("recognition", "forest"):
            result = self.parse("ab cd", grammar(("WORD", "HSPACE")), engine)
            self.assertEqual(result.recognition, "rejected")
            self.assertTrue(result.closure_complete)
            trailing = self.parse("word ", grammar(("WORD",)), engine)
            self.assertEqual(trailing.recognition, "rejected")

    def test_whitespace_only_and_empty_input(self):
        for engine in ("recognition", "forest"):
            self.assertEqual(self.parse(" \t\r\n", grammar(("HSPACE", "NEWLINE")), engine).recognition,
                             "accepted")
            empty = self.parse("", grammar(("WORD",)), engine)
            self.assertEqual(empty.recognition, "rejected")
            self.assertTrue(empty.closure_complete)

    def test_ambiguous_whitespace_grammar_packs_both_character_trees(self):
        compiled = compile_grammar({"version": 1, "start": "expr", "productions": [
            {"name": "join", "lhs": "expr", "rhs": [{"nt": "expr"}, {"t": "HSPACE"}, {"nt": "expr"}]},
            {"name": "word", "lhs": "expr", "rhs": [{"t": "WORD"}]},
        ]})
        result = self.parse("aa bb cc", compiled, "forest", max_trees=10, max_depth=10)
        self.assertTrue(result.enumeration_complete)
        self.assertEqual(len(result.trees), 2)
        self.assertEqual([tree["span"] for tree in result.trees], [[0, 8], [0, 8]])
        self.assertIn(["expr", 0, 8], result.graph["nodes"])

    def test_cyclic_forest_enumeration_is_bounded(self):
        compiled = compile_grammar({"version": 1, "start": "a", "productions": [
            {"name": "ab", "lhs": "a", "rhs": [{"nt": "b"}]},
            {"name": "ba", "lhs": "b", "rhs": [{"nt": "a"}]},
            {"name": "word", "lhs": "b", "rhs": [{"t": "WORD"}]},
        ]})
        result = self.parse("word", compiled, "forest", max_trees=10, max_depth=6)
        self.assertEqual(result.recognition, "accepted")
        self.assertTrue(result.forest_complete)
        self.assertFalse(result.enumeration_complete)
        self.assertTrue(result.trees)
        self.assertTrue(all(tree["span"] == [0, 4] for tree in result.trees))

    def test_limits_do_not_report_rejection(self):
        limited = self.parse("a b", grammar(("WORD", "HSPACE", "WORD")), max_tokens=2)
        self.assertEqual(limited.recognition, "incomplete")
        self.assertIn("max_tokens", limited.reason)
        compiled = compile_grammar({"version": 1, "start": "a", "productions": [
            {"name": "ab", "lhs": "a", "rhs": [{"nt": "b"}]},
            {"name": "bc", "lhs": "b", "rhs": [{"nt": "c"}]},
            {"name": "cd", "lhs": "c", "rhs": [{"nt": "d"}]},
            {"name": "word", "lhs": "d", "rhs": [{"t": "WORD"}]},
        ]})
        unfinished = self.parse("word", compiled, initial_rounds=1, max_sweeps=1)
        self.assertEqual(unfinished.recognition, "incomplete")
        self.assertIn("sweep", unfinished.reason)

    def test_split_units_map_local_spans_back_to_source(self):
        text = "αλ \r\nabcd\n"
        splitting = compile_split_spec({"version": 1, "max_unit_chars": 64,
                                        "separator": {"pattern": r"\r\n|\n", "max_length": 2}})
        decoded = DecodedStream(io.BytesIO(text.encode()), chunk_size=1)
        target = self.directory / "bundle"
        write_bundle(source_records(split_chunks(decoded, splitting), lexical(),
                                    namespace="demo", source_id="source", max_unit_chars=64,
                                    split_fingerprint=splitting.fingerprint), target)
        compiled = grammar(("WORD", "HSPACE", "NEWLINE"), ("WORD", "NEWLINE"))
        for engine in ("recognition", "forest"):
            options = dict(max_trees=10, max_depth=10) if engine == "forest" else {}
            results = list(Runner(compiled, "g", engine=engine, work_dir=self.directory / "work",
                                  **options).run_bundle(target))
            self.assertEqual([r.recognition for r in results], ["accepted", "accepted"])
            self.assertEqual([r.source_span for r in results], [(0, 5), (5, 10)])
            if engine == "forest":
                for result in results:
                    tree, = result.trees
                    self.assertEqual(tree["span"], [0, 5])
                    start = result.source_span[0]
                    self.assertEqual("".join(text[start+a:start+b] for a, b in
                                             (leaf["span"] for leaf in tree["children"])),
                                     text[start:start+5])
