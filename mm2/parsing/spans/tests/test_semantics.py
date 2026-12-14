from spans.grammarc import Runner, compile_grammar
from spans.tokenizer import write_bundle
from spans.tests.support import TempCase, envelope


class SemanticRunnerTests(TempCase):
    def test_semantic_derivations_participate_in_closure(self):
        grammar = compile_grammar({"version": 1, "start": "word", "productions": [
            {"name": "word", "lhs": "word", "rhs": [{"t": "WORD"}]}]})
        bundle = self.directory / "bundle"
        write_bundle(envelope("alpha"), bundle)
        rules = self.directory / "semantics.mm2"
        # Descending rule dependencies force one additional derivation per sweep.
        rules.write_text("\n".join([
            '((prule zzzy) (, (accepted $ns $s $g)) (, (meaning $ns $s $g 0)))',
            *[f'((prule a{i:03d}) (, (meaning $ns $s $g {9-i})) '
              f'(, (meaning $ns $s $g {10-i})))' for i in range(10)],
        ]) + "\n", encoding="utf-8")
        for engine in ("recognition", "forest"):
            with self.subTest(engine=engine):
                runner = Runner(grammar, "g", engine=engine, initial_rounds=2,
                                semantic_rules=(rules,), semantic_heads=("meaning",),
                                work_dir=self.directory / "work")
                result, = runner.run_bundle(bundle)
                self.assertTrue(result.semantic_complete)
                self.assertIn(("meaning", "demo", "s", "g", "10"),
                              result.semantic_facts)
                self.assertGreaterEqual(result.budgets[-1], 16)
                limited, = Runner(
                    grammar, "g", engine=engine, initial_rounds=2, max_sweeps=4,
                    semantic_rules=(rules,), semantic_heads=("meaning",),
                    work_dir=self.directory / "work").run_bundle(bundle)
                self.assertFalse(limited.semantic_complete)
                self.assertFalse(limited.closure_complete)
                self.assertIn("sweep", limited.reason)
