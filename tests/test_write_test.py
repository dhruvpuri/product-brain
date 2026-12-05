# Tests for the test author's reply parsing, file wrapping and budget mark, and the budget helper.
import unittest

from agents import budget, write_test

REPLY = 'FACTS: 12, 15\n```python\npage.goto(f"{base_url}/{repo}/labels")\nassert "Labels" in page.title(), "title"\n```'
FACTS = [{"id": 12, "statement": "Labels page lists labels.", "locator": "docs#a"}, {"id": 15, "statement": "Title says Labels.", "locator": "x.go:1-2"}]


class ParseReplyTest(unittest.TestCase):
    def test_ids_and_snippet(self) -> None:
        ids, snippet = write_test.parse_reply("Here:\n" + REPLY)
        self.assertEqual(ids, [12, 15])
        self.assertTrue(snippet.startswith("page.goto"))

    def test_reply_without_the_expected_shape_is_refused(self) -> None:
        with self.assertRaises(ValueError):
            write_test.parse_reply("I could not do it")


class WrapTest(unittest.TestCase):
    def test_wrapped_file_is_valid_python_with_the_header_and_indented_body(self) -> None:
        text = write_test.wrap_test("scoped label", 'page.goto(f"{base_url}/{repo}/labels")\nassert True, "x"', FACTS)
        compile(text, "test_scoped_label.py", "exec")
        self.assertIn("#   fact 12: Labels page lists labels. (evidence: docs#a)", text)
        self.assertIn("class TestScopedLabel(unittest.TestCase):", text)
        self.assertIn("                page.goto(", text)
        self.assertIn("org = live_child.make_org(api)", text)
        self.assertIn("live_child.make_repo(api, org)", text)

    def test_slug(self) -> None:
        self.assertEqual(write_test.slug("Organization label!"), "organization_label")


class BudgetTest(unittest.TestCase):
    def test_over_budget_by_tokens_or_cost(self) -> None:
        self.assertFalse(budget.over_budget({"output_tokens": 100, "cost_usd": 0.01}, 200, 0.05))
        self.assertTrue(budget.over_budget({"output_tokens": 300, "cost_usd": 0.01}, 200, 0.05))
        self.assertTrue(budget.over_budget({"output_tokens": 100, "cost_usd": 0.5}, 200, 0.05))


if __name__ == "__main__":
    unittest.main()
