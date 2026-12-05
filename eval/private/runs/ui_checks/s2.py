ids = {}
for n, c in (("a", "#00aa00"), ("b", "#aa00aa")):
    ids[n] = api.post(f"/api/v1/repos/{repo}/labels", data={"name": n, "color": c}).json()["id"]
for title, labs in (("only-a-issue", ["a"]), ("both-ab-issue", ["a", "b"]), ("only-b-issue", ["b"])):
    api.post(f"/api/v1/repos/{repo}/issues", data={"title": title, "labels": [ids[x] for x in labs]})
page.goto(f"{base_url}/{repo}/issues?state=all&labels={ids['a']},{ids['b']}", wait_until="domcontentloaded")
page.wait_for_timeout(2000)
body = page.locator("div.page-content").inner_text()
observe("url", page.url.replace(base_url, ""))
observe("titles_shown_two_labels", [t for t in ("only-a-issue", "both-ab-issue", "only-b-issue") if t in body])
page.goto(f"{base_url}/{repo}/issues?state=all&labels={ids['a']}", wait_until="domcontentloaded")
page.wait_for_timeout(2000)
body = page.locator("div.page-content").inner_text()
observe("titles_shown_label_a_only", [t for t in ("only-a-issue", "both-ab-issue", "only-b-issue") if t in body])
page.goto(f"{base_url}/{repo}/issues?state=all&labels=-{ids['a']}", wait_until="domcontentloaded")
page.wait_for_timeout(2000)
body = page.locator("div.page-content").inner_text()
observe("titles_shown_excluding_a", [t for t in ("only-a-issue", "both-ab-issue", "only-b-issue") if t in body])
