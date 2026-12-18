import tempfile
import unittest
from pathlib import Path

from skillcompass import keywords, main, parse_frontmatter, scan


def skill(name, desc):
    return f"---\nname: {name}\ndescription: {desc}\n---\n# {name}\nBody.\n"


class SkillCompassTests(unittest.TestCase):
    def make(self, skills):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        for folder, text in skills.items():
            d = root / folder
            d.mkdir()
            (d / "SKILL.md").write_text(text, encoding="utf-8")
        return root

    def test_distinct_skills_clean(self):
        root = self.make({
            "notes": skill("tidy-notes", "Use when the user asks to tidy meeting notes into decisions."),
            "invoices": skill("invoice-chase", "Use when the user asks about overdue invoice payment reminders."),
        })
        result = scan(root)
        self.assertEqual(len(result["skills"]), 2)
        self.assertEqual(result["findings"], [])

    def test_overlap_detected(self):
        root = self.make({
            "a": skill("email-writer", "Use when the user asks to write email replies to customers quickly."),
            "b": skill("mail-helper", "Use when the user asks to write email replies to customers politely."),
        })
        result = scan(root)
        self.assertTrue(any(f["code"] == "trigger-overlap" for f in result["findings"]))
        self.assertEqual(main([str(root), "--fail-on-overlap"]), 1)

    def test_duplicate_name_and_missing_trigger(self):
        root = self.make({
            "a": skill("same", "Handles spreadsheets and charts for monthly finance reporting packs."),
            "b": skill("same", "Use when the user asks for travel planning and hotel comparisons."),
        })
        codes = {f["code"] for f in scan(root)["findings"]}
        self.assertIn("duplicate-name", codes)
        self.assertIn("no-trigger", codes)

    def test_frontmatter_and_keywords(self):
        fm = parse_frontmatter(skill("x", "Use when testing parsers carefully today."))
        self.assertEqual(fm["name"], "x")
        self.assertIn("parsers", keywords("Use when testing parsers"))
        self.assertNotIn("when", keywords("when the user asks"))


if __name__ == "__main__":
    unittest.main()
