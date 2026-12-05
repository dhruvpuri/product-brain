name = "dup-test-" + str(int(time.time()))
page.goto(f"{base_url}/{repo}/labels", wait_until="domcontentloaded")
page.wait_for_timeout(2500)
resps = []
page.on("response", lambda r: resps.append(f"{r.request.method} -> {r.status}") if r.request.method != "GET" else None)

def create_label(label_name):
    page.locator("button.new-label").first.click(force=True)
    page.wait_for_timeout(1200)
    page.evaluate("(n) => { document.querySelector('#issue-label-edit-modal input.label-name-input').value = n; document.querySelector('#issue-label-edit-modal input[name=color]').value = '#0366d6'; }", label_name)
    page.locator("#issue-label-edit-modal button.approve").click(force=True)
    page.wait_for_timeout(3500)

create_label(name)
create_label(name)
page.wait_for_timeout(1500)
observe("post_responses", list(resps))
body = page.locator("div.page-content").inner_text()
observe("name_occurrences_on_page", body.count(name))
observe("count_line", [l for l in body.splitlines() if l.strip().endswith("labels")][:3])
flash = page.locator(".flash-message, .ui.negative.message, .ui.error.message, .flash-error, .ui.red.message")
observe("flash_or_error", [t.strip() for t in flash.all_inner_texts() if t.strip()])
r = api.get(f"/api/v1/repos/{repo}/labels")
observe("api_same_name_count", len([d for d in r.json() if d["name"] == name]))
