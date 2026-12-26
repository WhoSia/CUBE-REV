#!/usr/bin/env python3
"""Unit tests for the 0.30 changing-errors manuscript drift checker."""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE / "exact_changing_errors"))

import check_manuscript_claims as cm  # noqa: E402

TEX = ROOT / "papers/0.30/changing_errors_manuscript/manuscript.tex"
LEAN_DIR = ROOT / "formal/030"


class ManuscriptClaimCheckerTests(unittest.TestCase):
    def test_repository_passes(self):
        report = cm.run_checks(ROOT)
        self.assertEqual(report["errors"], [])
        self.assertTrue(report["ok"])
        self.assertGreaterEqual(report["stats"]["bibitems"], 1)

    def test_table_mutation_is_detected(self):
        tex = TEX.read_text(encoding="utf-8").replace("24&41&48", "25&41&48", 1)
        self.assertTrue(cm.check_table(tex))

    def test_q_value_mutation_is_detected(self):
        tex = TEX.read_text(encoding="utf-8").replace("33,58,62,83,87", "33,58,62,83,88", 1)
        self.assertTrue(cm.check_formulas(tex))

    def test_missing_bibitem_is_detected(self):
        tex = TEX.read_text(encoding="utf-8").replace("\\bibitem{Pelc}", "\\bibitem{PelcX}", 1)
        errors = cm.check_citations(tex)
        self.assertTrue(any("without bibitem" in e for e in errors))

    def test_lean_comment_is_ignored_but_code_sorry_flags(self):
        commented = cm.strip_lean_comments_and_strings("-- sorry\n/- native_decide -/\ntheorem t : True := trivial\n")
        self.assertIsNone(cm.RE_LEAN_FORBIDDEN.search(commented))
        code = cm.strip_lean_comments_and_strings("theorem t : True := by sorry\n")
        self.assertIsNotNone(cm.RE_LEAN_FORBIDDEN.search(code))

    def test_real_lean_tree_has_no_forbidden_tokens(self):
        texts = {p.name: p.read_text(encoding="utf-8") for p in sorted(LEAN_DIR.glob("*.lean"))}
        self.assertEqual(cm.check_lean_text(texts), [])

    def test_receipt_milestone_missing_is_detected(self):
        receipt = (ROOT / "scripts/cuberev-observation/exact_changing_errors/receipt.txt").read_text(encoding="utf-8")
        self.assertEqual(cm.check_receipt(receipt), [])
        self.assertTrue(cm.check_receipt(receipt.replace("PASS 66 switches 7045", "PASS 65 switches 7045")))

    def test_graph_and_cube_closed_forms_agree(self):
        for e in range(1, 51):
            self.assertEqual(cm.graph_value(e), cm.cube_optimum(e))
        self.assertEqual([cm.cube_optimum(e) for e in range(1, 11)],
                         [24, 41, 48, 65, 72, 89, 96, 113, 120, 137])


if __name__ == "__main__":
    unittest.main()
