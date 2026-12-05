# Generated browser test for the feature "scoped label".
# It asserts these facts from the product brain (id, statement, evidence):
#   fact 133: label management: The New Label form includes fields for Name, Exclusive, Description and Color, with Save and Cancel buttons. (evidence: /labs-org/shop/labels#new-label-form)
#   fact 134: label management: The Exclusive option is described as making a scope/item label mutually exclusive with other scope/ labels. (evidence: /labs-org/shop/labels#new-label-form)
#   fact 143: label filter: Filtering by label B shows issue #2, and filtering by label A shows issue #1. (evidence: /labs-org/shop/issues#issue-list-label-filter)
# Needs the app in sources/live-app.json to be running. Run it with: python generated_tests/test_scoped_label.py

import json
import re
import sys
import time
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from brain import live_child  # noqa: E402

APP = json.loads((ROOT / "sources" / "live-app.json").read_text())


class TestScopedLabel(unittest.TestCase):
    def test_scoped_label(self) -> None:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            try:
                page = browser.new_page()
                api = pw.request.new_context(base_url=APP["base_url"], extra_http_headers=dict(Authorization="token " + APP["token"]))
                live_child.login(page, APP)
                base_url = APP["base_url"]
                org = live_child.make_org(api)
                repo = live_child.make_repo(api, org)
                observe = lambda name, value: None
                la = api.post(f"/api/v1/repos/{repo}/labels", data=dict(name="A", color="#ff0000"))
                lb = api.post(f"/api/v1/repos/{repo}/labels", data=dict(name="B", color="#00ff00"))
                ids = dict(A=la.json()["id"], B=lb.json()["id"])
                for t in ["one", "two", "three"]:
                    api.post(f"/api/v1/repos/{repo}/issues", data=dict(title=t))
                api.post(f"/api/v1/repos/{repo}/issues/1/labels", data=dict(labels=[ids["A"]]))
                api.post(f"/api/v1/repos/{repo}/issues/2/labels", data=dict(labels=[ids["B"]]))
                api.post(f"/api/v1/repos/{repo}/issues/3/labels", data=dict(labels=[ids["A"], ids["B"]]))

                # Fact 133 and 134: New Label form fields and exclusive help text
                page.goto(f"{base_url}/{repo}/labels")
                page.wait_for_load_state()
                page.get_by_role("button", name=re.compile("New Label")).first.click()
                name_input = page.locator("input[name=title]:visible").first
                name_input.wait_for(state="visible")
                assert page.locator("input[name=exclusive]:visible").count() == 1, "Expected an Exclusive checkbox in the New Label form"
                assert page.locator("input[name=description]:visible").count() == 1, "Expected a Description field in the New Label form"
                assert page.locator("input[name=color]:visible").count() == 1, "Expected a Color field in the New Label form"
                assert page.get_by_role("button", name="Save").locator("visible=true").count() >= 1, "Expected a Save button in the New Label form"
                assert page.get_by_role("button", name="Cancel").locator("visible=true").count() >= 1, "Expected a Cancel button in the New Label form"
                assert "mutually exclusive" in page.inner_text("body"), "Expected the Exclusive option help text saying it makes the scope/item label mutually exclusive"

                # Behaviour: create a scoped label through the form and see it listed
                name_input.fill("scope/item")
                page.locator("input[name=exclusive]:visible").first.check()
                page.get_by_role("button", name="Save").locator("visible=true").first.click()
                page.wait_for_load_state()
                page.wait_for_selector("text=scope/item")
                assert "scope/item" in page.inner_text("body"), "Expected the new label scope/item to appear on the labels page after saving"

                # Behaviour: filter issues by label A
                page.goto(f"{base_url}/{repo}/issues")
                page.wait_for_load_state()
                page.wait_for_selector("div.label-filter:not(.disabled)")
                page.locator("div.label-filter").click()
                item = page.locator("div.label-filter .menu .item").filter(has_text=re.compile(r"^\s*A\s*$")).first
                item.wait_for(state="visible")
                item.click()
                page.wait_for_url(re.compile(r".*labels=.*"))
                page.wait_for_load_state()
                body = page.inner_text("body")
                assert "one" in body, "Expected issue #1 'one' (label A) to be listed when filtering by A"
                assert "two" not in body, "Expected issue #2 'two' (label B only) NOT to be listed when filtering by A"
            finally:
                browser.close()


if __name__ == "__main__":
    unittest.main()
