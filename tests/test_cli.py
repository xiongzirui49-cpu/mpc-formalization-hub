import unittest
from mpc_hub.cli import qa_check_text, parse_simple_watch_yaml
from pathlib import Path
from tempfile import TemporaryDirectory
from scripts.proof_zone_gate import strip_comments

class TestCLI(unittest.TestCase):
    def test_ocr_clean(self):
        self.assertEqual(qa_check_text("A mathematical statement with sufficiently long prose and $x < y$.")["grade"],"A_clean_syntax")
    def test_unclosed(self):
        self.assertIn("unbalanced_inline_math",qa_check_text("A theorem $x < y")["warnings"])
    def test_confusable(self):
        self.assertTrue(any("cyrillic" in w for w in qa_check_text("$х = 1$")["warnings"]))
    def test_wrong_environment(self):
        self.assertIn("mismatched_latex_environment",qa_check_text(r"\begin{align}x=y\end{equation}")["warnings"])
    def test_uncertain(self):
        self.assertEqual(qa_check_text("[?UNCERTAIN formula]")["grade"],"C_manual_review_required")
    def test_nested_comments(self):
        s=strip_comments("/- sorry /- admit -/ -/\n theorem x : True := by trivial -- axiom")
        self.assertNotIn("sorry",s)
        self.assertNotIn("admit",s)
        self.assertNotIn("axiom",s)
        self.assertIn("theorem",s)
    def test_watch(self):
        with TemporaryDirectory() as d:
            p=Path(d)/"watch.yaml"
            p.write_text("max_results_per_source: 2\n- name: demo\n  query: prime gaps\n  sources: [zbmath, crossref]\n")
            n,q=parse_simple_watch_yaml(p)
            self.assertEqual(n,2)
            self.assertEqual(q[0]["sources"],["zbmath","crossref"])

if __name__=="__main__":
    unittest.main()
