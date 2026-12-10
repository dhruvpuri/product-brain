# Tests for the pure parts of capture/: text splitters, issue helpers and the link rules. No network.
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from brain import db
from capture import api_reference, changelog, code, docs, gofuncs, issues, links

GO = """package x

// Doc line one.
// swagger:operation GET /repos/{owner}/{repo}/labels issue issueListLabels
func ListLabels(ctx *Context) {
\tif x {
\t}
}

func (l *Label) BeforeInsert() {}

func helper(a int,
\tb int) int {
\treturn a
}
"""

SWAGGER = {
    "parameters": {"labelsParam": {"name": "labels", "in": "query", "type": "string", "description": "names"}},
    "responses": {"Label": {"description": "A label"}},
    "paths": {
        "/repos/{owner}/{repo}/labels": {"get": {"summary": "List", "responses": {"200": {"$ref": "#/responses/Label"}}}},
        "/repos/{owner}/{repo}/issues": {"get": {"summary": "Issues", "parameters": [{"$ref": "#/parameters/labelsParam"}]}},
        "/version": {"get": {"summary": "Version"}},
    },
}


class SplitterTest(unittest.TestCase):
    def test_markdown_split_by_heading_skips_section_links_and_fenced_code(self) -> None:
        text = "# Labels\nIntro\n\n## Scoped Labels\n[Section titled \"Scoped\"](#scoped-labels)\n```\n# not a heading\n```\nBody\n\n## Scoped Labels\nAgain"
        parts = docs.split_headings(text)
        self.assertEqual([a for a, _ in parts], ["labels", "scoped-labels", "scoped-labels-1"])
        self.assertIn("# not a heading", parts[1][1])
        self.assertNotIn("Section titled", parts[1][1])

    def test_go_functions_with_doc_comments_methods_and_one_liners(self) -> None:
        funcs = gofuncs.split_functions(GO)
        self.assertEqual([(f.name, f.start, f.end) for f in funcs], [("ListLabels", 3, 8), ("Label.BeforeInsert", 10, 10), ("helper", 12, 15)])
        self.assertTrue(funcs[0].text.startswith("// Doc line one."))
        self.assertEqual(gofuncs.func_name(funcs[0].text), "ListLabels")

    def test_api_operations_by_path_or_labels_parameter(self) -> None:
        found = dict(api_reference.operations(SWAGGER))
        self.assertEqual(sorted(found), ["api-reference:GET /repos/{owner}/{repo}/issues", "api-reference:GET /repos/{owner}/{repo}/labels"])
        self.assertIn("- 200: A label", found["api-reference:GET /repos/{owner}/{repo}/labels"])
        self.assertIn("- labels (query, string): names", found["api-reference:GET /repos/{owner}/{repo}/issues"])

    def test_changelog_keeps_only_label_entries(self) -> None:
        log = "## 2.0.0 - d\n\n* BUGFIXES\n  * Fix label sort (#1)\n  * Fix other (#2)\n\n## 1.0.0 - d\n\n* FEATURES\n  * Add x (#3)\n"
        self.assertEqual(changelog.entries(log), [("CHANGELOG.md#2.0.0", "Version 2.0.0\n[BUGFIXES] Fix label sort (#1)")])

    def test_label_source_paths(self) -> None:
        self.assertTrue(code.is_label_source("models/issues/label.go"))
        self.assertFalse(code.is_label_source("models/issues/label_test.go"))
        self.assertFalse(code.is_label_source("cmd/label.go"))


class IssueHelperTest(unittest.TestCase):
    def test_mentions_and_pr_numbers(self) -> None:
        self.assertTrue(issues.mentions("see #30226 for more", [30226]))
        self.assertFalse(issues.mentions("see #302267", [30226]))
        self.assertEqual(issues.pr_numbers(["Fix labels (#123)", "no number"]), [123])

    def test_held_out_issues_and_anything_mentioning_them_never_reach_the_notebook(self) -> None:
        item = lambda number, title, body="": {"number": number, "title": title, "body": body, "state": "open", "labels": []}
        chosen = [("title", item(11, "held out")), ("title", item(12, "clean", "see #11")), ("bug", item(13, "keep")),
                  ("bug", item(13, "keep")), ("git-log", item(14, "pull", "fine"))]
        with tempfile.TemporaryDirectory() as folder:
            heldout = Path(folder) / "heldout.json"
            heldout.write_text("[11]")
            conn = db.connect(":memory:")
            with mock.patch.object(issues, "HELDOUT_FILE", heldout), mock.patch.object(issues, "selection", return_value=chosen), \
                    mock.patch.object(issues, "trusted_comments", return_value=[]):
                self.assertEqual(issues.capture(conn, "v28.0.0"), 2)
        self.assertEqual(sorted(r["locator"] for r in db.list_evidence(conn, "issue", "v28.0.0")), ["#13", "#14"])

    def test_search_asks_for_exactly_the_pages_that_exist(self) -> None:
        for total, last_page in ((342, 4), (300, 3), (1500, 10)):
            with mock.patch.object(issues, "search_page", return_value={"items": [], "total_count": total}) as fetch:
                issues.search_all("q")
            self.assertEqual([c.args[1] for c in fetch.call_args_list], list(range(1, last_page + 1)))

    def test_item_text_is_trimmed(self) -> None:
        item = {"number": 5, "title": "t", "state": "open", "labels": [{"name": "a"}], "body": "x" * 9000}
        text = issues.format_item(item, False, [])
        self.assertEqual(len(text), issues.TEXT_LIMIT)
        self.assertTrue(text.startswith("Issue #5: t\nState: open\nLabels: a"))


class LinksTest(unittest.TestCase):
    def test_handler_and_test_links_quote_stored_evidence(self) -> None:
        conn = db.connect(":memory:")
        r = "v28.0.0"
        db.add_evidence(conn, "code", "routers/api/v1/repo/label.go:3-8", r, GO.split("\n", 2)[2].split("\n\nfunc (l")[0])
        db.add_evidence(conn, "code", "models/issues/label.go:1-3", r, "func GetLabelByID(id int) {\n}")
        db.add_evidence(conn, "test", "models/issues/label_test.go:1-4", r, "func TestGetLabel(t *testing.T) {\n\tl := GetLabelByID(1)\n}")
        self.assertEqual(links.capture(conn, r), 2)
        facts = {f["predicate"]: f for f in db.all_facts(conn)}
        self.assertEqual((facts["handled_by"]["subject"], facts["handled_by"]["object"]),
                         ("GET /repos/{owner}/{repo}/labels", "routers/api/v1/repo/label.go:ListLabels"))
        self.assertEqual((facts["tested_by"]["subject"], facts["tested_by"]["object"], facts["tested_by"]["quote"]),
                         ("models/issues/label.go:GetLabelByID", "models/issues/label_test.go:TestGetLabel", "l := GetLabelByID(1)"))

    def test_a_test_whose_only_call_is_on_its_func_line_is_skipped(self) -> None:
        conn = db.connect(":memory:")
        r = "v28.0.0"
        db.add_evidence(conn, "code", "models/issues/label.go:1-2", r, "func Keep(x int) {\n}")
        db.add_evidence(conn, "test", "models/issues/label_test.go:1-1", r, "func TestX(t *testing.T) { Keep(1) }")
        self.assertEqual(links.capture(conn, r), 0)
        self.assertEqual(db.all_facts(conn), [])

    def test_tested_by_quote_is_the_call_not_the_test_declaration(self) -> None:
        conn = db.connect(":memory:")
        r = "v28.0.0"
        db.add_evidence(conn, "code", "models/issues/label.go:1-2", r, "func SortLabelsForDisplay(x int) {\n}")
        db.add_evidence(conn, "test", "models/issues/label_test.go:1-3", r, "func TestSortLabelsForDisplay(t *testing.T) {\n\tSortLabelsForDisplay(x)\n}")
        links.capture(conn, r)
        self.assertEqual(db.all_facts(conn)[0]["quote"], "SortLabelsForDisplay(x)")


if __name__ == "__main__":
    unittest.main()
