import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class AppSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.js = (ROOT / "app.js").read_text(encoding="utf-8")
        cls.css = (ROOT / "styles.css").read_text(encoding="utf-8")

    def test_application_assets_exist_and_are_linked(self):
        self.assertIn('href="./styles.css"', self.html)
        self.assertIn('src="./app.js"', self.html)
        self.assertTrue((ROOT / "styles.css").is_file())
        self.assertTrue((ROOT / "app.js").is_file())

    def test_all_script_element_lookups_exist_in_the_page(self):
        referenced_ids = set(re.findall(r'\$\("#([A-Za-z][\w-]*)"\)', self.js))
        declared_ids = set(re.findall(r'\bid="([A-Za-z][\w-]*)"', self.html))
        self.assertEqual(referenced_ids - declared_ids, set())

    def test_sample_data_covers_core_support_flows(self):
        for scenario in ("missing", "late", "undelivered", "wrong", "refund", "quality", "cancel"):
            self.assertRegex(self.js, rf'kind: "{scenario}"')
        self.assertEqual(len(re.findall(r'id: "SW-\d+"', self.js)), 8)

    def test_risk_is_bounded_explained_and_not_automatically_decisive(self):
        self.assertIn("Math.max(0, Math.min(100, score))", self.js)
        self.assertIn("factors.push", self.js)
        self.assertIn("This score is not a decision.", self.js)
        self.assertIn("must not be used to automatically approve or reject", self.html)

    def test_policy_assistant_has_sources_and_safe_unknown_handling(self):
        for policy in ("delivery", "items", "refunds", "cancellations"):
            self.assertIn(f'id: "{policy}"', self.js)
        self.assertIn("couldn't find a matching source", self.js)
        self.assertIn("Human review recommended", self.js)
        self.assertIn("function findPolicy(question)", self.js)

    def test_user_content_is_escaped_before_insertion_into_html(self):
        self.assertIn("const safeText = (value)", self.js)
        self.assertIn("safeText(question)", self.js)
        self.assertIn("safeText(ticket.name)", self.js)

    def test_styles_support_small_screens_and_reduced_motion(self):
        self.assertIn("@media (max-width: 520px)", self.css)
        self.assertIn("@media (prefers-reduced-motion: reduce)", self.css)


if __name__ == "__main__":
    unittest.main()
