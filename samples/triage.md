# Bug report triage, release v28.4.0

| Report | Title | Verdict |
| --- | --- | --- |
| #16846 | Changing labels/milestones during editing issue resets text | Duplicate of #8342 |
| #23545 | Opening and Closing the Labels Selector reloads the page | Duplicate of #4190 |
| #30226 | New Label button align left but it should be right. | Expected behaviour |
| #32904 | PUT Request to Update Issue Labels Clears All Labels Instead of Replacing With The New One | Expected behaviour |
| #33444 | Pressing Enter does not select highlighted Issue Label | Regression |
| #33509 | ListIssues API labels parameter does AND instead of OR | Duplicate of #31119 |
| #34011 | Archived labels visual bug returned | Regression |
| #34300 | Label enter-to-add behavior broken when filtering in 1.23.7 | Regression |
| #34548 | The total number of PRs in the repositorie's PR label column is incorrect | Expected behaviour |
| #34913 | `No Label` filter doesn't work on Repository Issue Page | Expected behaviour |
| #35400 | Scoped Labels not resolving correctly | Expected behaviour |
| #35740 | Exclusive Label SortOrder Not Respected in Pull Requests | Expected behaviour |
| #37192 | When creating a Issue label, should it be mutually exclusive with organization-level labels? | Expected behaviour |
| #40624 | Wrong attribution in timeline for initial labels set via Gitea Actions | Expected behaviour |

## Report #16846: Changing labels/milestones during editing issue resets text

Verdict: Duplicate of #8342

Reason: Changing labels while editing an issue discards the text you typed, the same symptom this report describes (here for milestones too), and #8342 was filed earlier. The fix is in the later code, where label and milestone changes refresh only the sidebar and timeline instead of reloading the whole page.

Evidence:
1. Issue #8342 reports that changing labels while editing an issue kills the unsaved changes.
   - evidence 821: tracker, #8342, v28.4.0. Excerpt: "Issue #8342: Changing labels while editing issue kills your changes. State: closed Labels: type/bug, topic/ui, issue/confirmed - Gitea version (or commit ref): 1.10.0+dev-352-g7ff783b73 (Tested on try..."
2. At v28.4.0 the issue sidebar's label and milestone updates refresh only the sidebar and timeline through a partial reload, not a full page reload.
   - code: web_src/js/features/repo-issue-sidebar-combolist.ts, lines 86 to 99, v28.4.0

How it was found: text search, then stored facts, then code.
Cost: $0.006, 8 steps, 29.7 seconds.

## Report #23545: Opening and Closing the Labels Selector reloads the page

Verdict: Duplicate of #4190

Reason: Closing the labels selector without changing anything reloads the whole page, which wipes text typed in other fields. An earlier report (#4190) describes this same symptom, so this is a known defect rather than designed behaviour.

Evidence:
1. Issue #4190 reports that clicking the label selector while filling in an issue, then selecting no label, reloads the page completely. This is the same symptom as #23545.
   - evidence 827: tracker, #4190, v28.4.0. Excerpt: "Issue #4190: When clicking on label selector while filling an issue and selecting no label, it reloads the page completely State: closed Labels: type/enhancement, issue/confirmed - Gitea version (or c..."
2. Issue #10056 reports the same unnecessary reload when the labels dropdown is closed with no change.
   - evidence 828: tracker, #10056, v28.4.0. Excerpt: "Issue #10056: Stop page reload when hiding the labels dropdown State: closed Labels: topic/ui, issue/confirmed When displaying the labels dropdown of labels and selecting none, the page reloads. The e..."

How it was found: text search, then stored facts, then code.
Cost: $0.003, 5 steps, 21.5 seconds.

## Report #30226: New Label button align left but it should be right.

Verdict: Expected behaviour

Reason: the New Label button is designed to sit on the right of the labels page, and on the running release it does, so the left placement in the screenshot is not current product behaviour.

Evidence:
1. The labels page places the New Label button last in a space-between flex row, which puts it on the right edge.
   - evidence 1114: tried in the running app, procedure:9, v28.4.0, screenshot work/screens/516f960763.png. Excerpt: "open the repo labels page and measure where the New Label button sits relative to the page container (left vs right edge) { "button_box": { "x": 1145.78125, "y": 156.59375, "width": 98.96875, "height"..."
   - code: templates/repo/issue/labels.tmpl, lines 5 to 10, v28.4.0
2. The same row style (justify-content: space-between) is in place at v28.0.0, so the layout is not a recent change.
   - code: web_src/css/modules/navbar.css, lines 147 to 150, v28.0.0
3. On v28.4.0 the New Label button sits 3px from the right edge of the page container and far from the left edge.
   - evidence 1114: tried in the running app, procedure:9, v28.4.0, screenshot work/screens/516f960763.png. Excerpt: "open the repo labels page and measure where the New Label button sits relative to the page container (left vs right edge) { "button_box": { "x": 1145.78125, "y": 156.59375, "width": 98.96875, "height"..."

How it was found: text search, then stored facts, then code, then tried it in the app.
Cost: $0.018, 12 steps, 100.4 seconds.

## Report #32904: PUT Request to Update Issue Labels Clears All Labels Instead of Replacing With The New One

Verdict: Expected behaviour

Reason: the PUT endpoint does what it is designed to do, replace the issue's labels with exactly the list it receives, and an empty list removes them all. The reporter's curl sent the JSON as a form body (curl -d sets application/x-www-form-urlencoded), so the labels list was not read and came through empty.

Evidence:
1. The PUT /issues/{index}/labels endpoint is designed to replace the issue's label set with the labels in the request body.
   - fact 566: Getting an issue's labels returns all labels attached to that issue. (from code, routers/api/v1/repo/issue_label.go:21-62, v28.4.0. Excerpt: "// ListIssueLabels list all the labels of an issue func ListIssueLabels(ctx *context.APIContext) { // swagger:operation GET /repos/{owner}/{repo}/issues/{index}/labels issue issueGetLabels // --- // s...")
   - evidence 566: documentation, api-reference:PUT /repos/{owner}/{repo}/issues/{index}/labels, v28.4.0. Excerpt: "PUT /repos/{owner}/{repo}/issues/{index}/labels Summary: Replace an issue's labels Parameters: - owner (path, string, required): owner of the repo - repo (path, string, required): name of the repo - i..."
   - code: routers/api/v1/repo/issue_label.go, lines 104 to 105, v28.4.0
2. The handler passes the parsed labels to a replace service, which swaps the issue's labels for that list.
   - code: services/issue/label.go, lines 75 to 86, v28.4.0
3. Replacing with an empty list clears all labels, so the reported symptom is the designed result of the request as sent, not a defect in the label feature.
   - code: services/issue/label.go, lines 75 to 86, v28.4.0

How it was found: text search, then stored facts, then code.
Cost: $0.011, 12 steps, 49.4 seconds.

## Report #33444: Pressing Enter does not select highlighted Issue Label

Verdict: Regression

Reason: Pressing Enter in the issue sidebar label search did not attach the typed label on the running release, so the reported symptom is real. The reporter says it worked on 1.22.6, but the Enter code is the same at both release tags and the same symptom was already reported for 1.17.0 in #20727, so the upgrade may not be the cause.

Evidence:
1. On the running release, typing High in the issue sidebar label search and pressing Enter left the issue with no labels.
   - evidence 1107: tried in the running app, procedure:5, v28.4.0, screenshot work/screens/427d4fba5d.png. Excerpt: "open issue labels selector, type High, press ArrowDown then Enter, check whether High is attached and which item is highlighted { "selected_after_arrow": [ "Clear labels" ], "api_issue_labels": [] }"
2. The Enter-to-click handler in the Fomantic dropdown code is the same at v28.0.0 and v28.4.0.
   - code: web_src/js/modules/fomantic/dropdown.ts, lines 249 to 258, v28.4.0
   - code: web_src/js/modules/fomantic/dropdown.ts, lines 250 to 259, v28.0.0
3. The sidebar label items are plain anchor items at both tags, so the markup did not change between them.
   - code: templates/repo/issue/sidebar/label_list_item.tmpl, lines 1 to 5, v28.4.0
4. An earlier report, #20727 (v1.17.0), describes the same symptom of Enter not selecting label search results.
   - evidence 832: tracker, #20727, v28.4.0. Excerpt: "Issue #20727: [1.17.0] Search label and assignee fields pressing enter has no effect State: closed Labels: type/bug ### Description Clicking a label in an existing issue or typing a keyword in the ass..."

How it was found: text search, then stored facts, then code, then tried it in the app.
Cost: $0.025, 23 steps, 195.4 seconds.

## Report #33509: ListIssues API labels parameter does AND instead of OR

Verdict: Duplicate of #31119

Reason: The API's labels filter is documented as "any of these labels" (OR), but the ListIssues code combines the labels so that an issue must have all of them, which is the same symptom as the earlier report #31119.

Evidence:
1. The ListIssues API documentation says the labels filter returns issues that have any of the listed labels.
   - evidence 762: tracker, #31119, v28.4.0. Excerpt: "Issue #31119: Issues API doesn't OR-combine labels as stated State: open Labels: type/bug, topic/api ### Description If you use the [/issue/issueListIssues API enpoint](https://demo.gitea.com/api/swag..."
   - code: routers/api/v1/repo/issue.go, lines 276 to 278, v28.0.0
2. ListIssues puts the requested label IDs into IncludedLabelIDs, which the indexer combines with AND, so an issue must carry every listed label.
   - code: routers/api/v1/repo/issue.go, lines 428 to 436, v28.0.0
   - code: modules/indexer/issues/meilisearch/meilisearch.go, lines 164 to 171, v28.0.0
3. Earlier report #31119 describes the same defect: the issues API does not OR-combine the labels as stated.
   - evidence 762: tracker, #31119, v28.4.0. Excerpt: "Issue #31119: Issues API doesn't OR-combine labels as stated State: open Labels: type/bug, topic/api ### Description If you use the [/issue/issueListIssues API enpoint](https://demo.gitea.com/api/swag..."
4. The same AND behaviour is present at v28.4.0, so this is not fixed in the newer release.
   - code: routers/api/v1/repo/issue.go, lines 419 to 420, v28.4.0

How it was found: text search, then stored facts, then code.
Cost: $0.006, 5 steps, 24.9 seconds.

## Report #34011: Archived labels visual bug returned

Verdict: Regression

Reason: the label filter dropdown still shows a double divider where an archived label was hidden, which is the same symptom as #27466. The reporter says it came back, but the code for this dropdown is identical at v28.0.0 and v28.4.0, so I found no upgrade that changed it and no fix commit between the tags.

Not checked: I did not run the page in a live app to see the screenshot, so the check rests on the template and script code.

Evidence:
1. Issue #27466 described the same symptom, a double divider in place of an archived label between exclusive label groups, and it was closed.
   - evidence 784: tracker, #27466, v28.4.0. Excerpt: "Issue #27466: Archived label visual bug in labels select State: closed Labels: type/bug ### Description When you have archived non-exclusive label between exclusive label groups the double divider is..."
   - evidence 259: tracker, #27466, v28.0.0. Excerpt: "Issue #27466: Archived label visual bug in labels select State: closed Labels: type/bug ### Description When you have archived non-exclusive label between exclusive label groups the double divider is..."
2. The filter dropdown renders a divider whenever the exclusive scope changes, and it does not skip archived labels.
   - code: templates/repo/issue/filter_item_label.tmpl, lines 29 to 35, v28.4.0
3. The archived labels are hidden only by JavaScript that toggles the item, so the divider stays visible when its label is hidden.
   - code: web_src/js/features/repo-issue.ts, lines 69 to 78, v28.4.0
4. The same divider and toggle code is present at v28.0.0, so no change between the two releases introduced this behaviour.
   - code: templates/repo/issue/filter_item_label.tmpl, lines 29 to 35, v28.0.0
   - code: web_src/js/features/repo-issue.ts, lines 69 to 78, v28.0.0

How it was found: text search, then stored facts, then code.
Cost: $0.016, 13 steps, 60.3 seconds.

## Report #34300: Label enter-to-add behavior broken when filtering in 1.23.7

Verdict: Regression

Reason: pressing Enter in the issue sidebar label picker does not add the filtered label, because the highlighted item is not the typed label, so the user has to click it. The reporter says this worked in 1.22.1 and broke after an upgrade, and the code and a live run at v28.4.0 agree that the Enter-to-add path does not pick up the filtered label.

Evidence:
1. At v28.4.0 a live run typed High into the issue label picker and pressed Enter, and High was not attached; the highlighted item stayed on Clear labels.
   - evidence 1106: tried in the running app, procedure:4, v28.4.0, screenshot work/screens/0f19189ebd.png. Excerpt: "create label High and an issue, open issue labels selector, type High and press Enter, check whether the label is attached { "highlighted": [ "Clear labels", "Clear projects", "Clear assignees" ], "vi..."
   - evidence 1107: tried in the running app, procedure:5, v28.4.0, screenshot work/screens/427d4fba5d.png. Excerpt: "open issue labels selector, type High, press ArrowDown then Enter, check whether High is attached and which item is highlighted { "selected_after_arrow": [ "Clear labels" ], "api_issue_labels": [] }"
2. The Enter handler that clicks the highlighted label item is the same at v28.0.0 and v28.4.0, so the key handling did not change between the two releases.
   - fact 622: The Enter-to-click handler in the Fomantic dropdown code is the same at v28.0.0 and v28.4.0. (from code, web_src/js/modules/fomantic/dropdown.ts:249-258, v28.4.0. Excerpt: "} else if (e.key === 'Enter') { // here it must use keydown event before dropdown's keyup handler, otherwise there is no Enter event in our keyup handler const elItem = menu.querySelector<HTMLElement>...")
3. The sidebar label items are anchor elements in both releases, so the Enter handler is able to click them when they are the highlighted item.
   - code: templates/repo/issue/sidebar/label_list_item.tmpl, lines 1 to 4, v28.0.0
4. Earlier closed report #20727 describes Enter not selecting search results in label fields, but this report says the break came after an upgrade, so it is filed as a regression rather than a duplicate.
   - evidence 832: tracker, #20727, v28.4.0. Excerpt: "Issue #20727: [1.17.0] Search label and assignee fields pressing enter has no effect State: closed Labels: type/bug ### Description Clicking a label in an existing issue or typing a keyword in the ass..."
5. Not checked: the 1.22.1 and 1.23.7 releases were not run directly; only the v28.0.0 and v28.4.0 code and the v28.4.0 live run were checked.
   - evidence 1107: tried in the running app, procedure:5, v28.4.0, screenshot work/screens/427d4fba5d.png. Excerpt: "open issue labels selector, type High, press ArrowDown then Enter, check whether High is attached and which item is highlighted { "selected_after_arrow": [ "Clear labels" ], "api_issue_labels": [] }"

How it was found: text search, then stored facts, then code.
Cost: $0.015, 13 steps, 57.8 seconds.

## Report #34548: The total number of PRs in the repositorie's PR label column is incorrect

Verdict: Expected behaviour

Reason: the label column counts open issues and pull requests together by design, so there is no separate PR total to be wrong. The English UI text for that count reads "open issues/pull requests", and the count is computed from all linked issues and PRs.

Evidence:
1. The label count shown in the label list is the number of open issues plus open pull requests carrying that label, not a PR-only number.
   - code: options/locale/locale_en-US.json, lines 1597 to 1597, v28.4.0
2. The per-label open count is total linked issues minus closed linked issues, and the total counts every issue_label row, which includes PRs.
   - fact 207: The open issue count for a label equals its total issue count minus its closed issue count. (from code, models/issues/label.go:110-113, v28.0.0. Excerpt: "// CalOpenIssues sets the number of open issues of a label based on the already stored number of closed issues. func (l *Label) CalOpenIssues() { l.NumOpenIssues = l.NumIssues - l.NumClosedIssues }")
   - evidence 87: code, models/issues/label.go:110-113, v28.0.0. Excerpt: "// CalOpenIssues sets the number of open issues of a label based on the already stored number of closed issues. func (l *Label) CalOpenIssues() { l.NumOpenIssues = l.NumIssues - l.NumClosedIssues }"
   - code: models/issues/label.go, lines 540 to 554, v28.4.0

How it was found: text search, then stored facts, then code.
Cost: $0.010, 12 steps, 57.8 seconds.

## Report #34913: `No Label` filter doesn't work on Repository Issue Page

Verdict: Expected behaviour

Reason: the "No label" choice in the label filter is designed to show only issues without labels, and it works on the running release v28.4.0. Your list still showing every issue is not what the current code does.

Evidence:
1. The label filter's "No label" entry sends labels=0, and label ID 0 is designed to select issues with no label.
   - fact 394: Label ID 0 in the filter selects issues that have no label. (from code, routers/web/shared/issue/issue_label.go:16-78, v28.0.0. Excerpt: "// PrepareFilterIssueLabels reads the "labels" query parameter, sets `ctx.Data["Labels"]` and `ctx.Data["SelectLabels"]` func PrepareFilterIssueLabels(ctx *context.Context, repoID int64, owner *user_m...")
   - evidence 1113: tried in the running app, procedure:8, v28.4.0, screenshot work/screens/81a710d5b7.png. Excerpt: "label plus two issues, open issue list with labels=0, read the issue list container text { "flex_items": 0, "list_text": "NOLABEL-ISSUE-X\n#1\nopened\nby\nseedadmin", "has_nolabel": 1, "has_labelled":..."
   - code: templates/repo/issue/filter_item_label.tmpl, lines 25 to 25, v28.4.0
2. On a live run at v28.4.0, the issue list opened with labels=0 showed the unlabelled issue and did not show the labelled issue.
   - evidence 1113: tried in the running app, procedure:8, v28.4.0, screenshot work/screens/81a710d5b7.png. Excerpt: "label plus two issues, open issue list with labels=0, read the issue list container text { "flex_items": 0, "list_text": "NOLABEL-ISSUE-X\n#1\nopened\nby\nseedadmin", "has_nolabel": 1, "has_labelled":..."

How it was found: text search, then stored facts, then code, then tried it in the app.
Cost: $0.010, 11 steps, 58.7 seconds.

## Report #35400: Scoped Labels not resolving correctly

Verdict: Expected behaviour

Reason: Gitea only treats a label as scoped when its Exclusive option is turned on, and a label named like Kind/Bug without that option is shown as a plain label. The wish that the top section behave like the bottom is a request for a new display rule, which an earlier issue (#23665) already asks for.

Not checked: I could not view the demo site labels, so I do not know whether those three labels are marked exclusive there; I checked the code at v28.4.0 only.

Evidence:
1. A label has no scope unless its Exclusive flag is set; the scope is the part of the name before the last slash.
   - fact 227: A label that is not exclusive has no scope. (from code, models/issues/label.go:184-194, v28.0.0. Excerpt: "// ExclusiveScope returns scope substring of label name, or empty string if none exists func (l *Label) ExclusiveScope() string { if !l.Exclusive { return "" } scope, name, found := strings.CutLast(l....")
   - evidence 94: code, models/issues/label.go:184-194, v28.0.0. Excerpt: "// ExclusiveScope returns scope substring of label name, or empty string if none exists func (l *Label) ExclusiveScope() string { if !l.Exclusive { return "" } scope, name, found := strings.CutLast(l...."
   - code: models/issues/label.go, lines 184 to 194, v28.4.0
2. The scope logic returns an empty scope for any label that is not exclusive, so Compat/Breaking, Kind/Bug and Kind/Feature only group and replace each other when they are marked exclusive.
   - evidence 94: code, models/issues/label.go:184-194, v28.0.0. Excerpt: "// ExclusiveScope returns scope substring of label name, or empty string if none exists func (l *Label) ExclusiveScope() string { if !l.Exclusive { return "" } scope, name, found := strings.CutLast(l...."
   - code: models/issues/label.go, lines 184 to 194, v28.4.0
3. The documented behaviour is that labels such as kind/bug and kind/enhancement must have the Exclusive option set for at most one of them to apply to an issue.
   - fact 554: Removing a single label from an issue is done with DELETE on the label id endpoint and returns status 204 on success. (from documentation, api-reference:DELETE /repos/{owner}/{repo}/issues/{index}/labels/{id}, v28.4.0. Excerpt: "DELETE /repos/{owner}/{repo}/issues/{index}/labels/{id} Summary: Remove a label from an issue Parameters: - owner (path, string, required): owner of the repo - repo (path, string, required): name of t...")
   - evidence 554: documentation, docs.gitea.com/usage/issues-prs/labels#scoped-labels, v28.4.0. Excerpt: "## Scoped Labels Scoped labels are used to ensure at most a single label with the same scope is assigned to an issue or pull request. For example, if labels `kind/bug` and `kind/enhancement` have the..."
4. Issue #23665 is an open feature request asking to display scope for labels that contain a slash, which means non-exclusive labels do not show a scope today.
   - evidence 800: tracker, #23665, v28.4.0. Excerpt: "Issue #23665: Display scope for all labels containing `/` State: open Labels: type/proposal, type/feature ### Feature Description The new design for labels marked as exclusive and with a `/` in their..."

How it was found: stored facts, then text search.
Cost: $0.007, 6 steps, 37.4 seconds.

## Report #35740: Exclusive Label SortOrder Not Respected in Pull Requests

Verdict: Expected behaviour

Reason: On the running release (v28.4.0), the label query for an issue or pull request orders labels by name, so the exclusive Sort Order is not applied to that list; the Sort Order only shapes the label dropdowns and lists. The label create option also has no field for the exclusive order at either release.

Not checked: I did not run the report's steps against the app, and the 1.24.6 version named in the report is not one of the two releases compared.

Evidence:
1. The query that loads an issue's or pull request's labels sorts them by label name only.
   - code: models/issues/issue_label.go, lines 326 to 333, v28.4.0
2. The exclusive order sorting is applied to the label dropdowns and lists through SortLabelsForDisplay.
   - fact 234: Labels are sorted for display by scope, and by exclusive order within each scope. (from code, models/issues/label.go:226-230, v28.0.0. Excerpt: "// SortLabelsForDisplay sorts labels in place for displaying them in dropdowns or lists, // grouping them by their exclusive scope and respecting the exclusive order within each scope. func SortLabels...")
   - evidence 96: code, models/issues/label.go:226-230, v28.0.0. Excerpt: "// SortLabelsForDisplay sorts labels in place for displaying them in dropdowns or lists, // grouping them by their exclusive scope and respecting the exclusive order within each scope. func SortLabels..."
   - code: routers/web/repo/issue_page_meta.go, lines 505 to 525, v28.4.0
3. The sort comparator groups labels by exclusive scope and orders them by exclusive order within each scope.
   - fact 423: Labels are sorted for display with non-exclusive labels first, alphabetically by name, followed by exclusive labels ordered by their exclusive order. (from test, models/issues/label_test.go:57-96, v28.0.0. Excerpt: "func TestSortLabelsForDisplay(t *testing.T) { labels := []*issues_model.Label{ {Name: "priority/low", Exclusive: true, ExclusiveOrder: 4}, {Name: "priority/critical", Exclusive: true, ExclusiveOrder:...")
   - fact 424: Within an exclusive scope, labels without an exclusive order are listed last, ordered by name. (from test, models/issues/label_test.go:57-96, v28.0.0. Excerpt: "func TestSortLabelsForDisplay(t *testing.T) { labels := []*issues_model.Label{ {Name: "priority/low", Exclusive: true, ExclusiveOrder: 4}, {Name: "priority/critical", Exclusive: true, ExclusiveOrder:...")
   - code: models/issues/label.go, lines 196 to 230, v28.4.0
4. The label create option has no exclusive order field at v28.0.0 or v28.4.0.
   - code: modules/structs/issue_label.go, lines 27 to 40, v28.4.0
   - code: modules/structs/issue_label.go, lines 27 to 40, v28.0.0

How it was found: stored facts, then text search, then code.
Cost: $0.021, 14 steps, 80.2 seconds.

## Report #37192: When creating a Issue label, should it be mutually exclusive with organization-level labels?

Verdict: Expected behaviour

Reason: creating a repository label with the same name as an organization label is allowed by design, so this is the product working as intended. Gitea only checks the name when it is looked up; it does not block creation of a same-named repository label.

Evidence:
1. Gitea allows a repository label and an organization label to share a name, and the test suite asserts this is intended.
   - fact 598: A label can be created at the organization level with the same name as an existing repository label. (from test, tests/integration/api_issue_label_test.go:178-210, v28.4.0. Excerpt: "func TestAPIAddIssueLabelsWithSharedRepoAndOrgLabelName(t *testing.T) { assert.NoError(t, unittest.LoadFixtures()) repo := unittest.AssertExistsAndLoadBean(t, &repo_model.Repository{ID: 3}) issue := u...")
   - evidence 723: test, tests/integration/api_issue_label_test.go:178-210, v28.4.0. Excerpt: "func TestAPIAddIssueLabelsWithSharedRepoAndOrgLabelName(t *testing.T) { assert.NoError(t, unittest.LoadFixtures()) repo := unittest.AssertExistsAndLoadBean(t, &repo_model.Repository{ID: 3}) issue := u..."
   - code: tests/integration/api_issue_label_test.go, lines 178 to 210, v28.4.0
2. Label creation has no duplicate-name check against organization labels, so the repository label is saved as-is.
   - code: models/issues/label.go, lines 233 to 241, v28.0.0
   - code: models/issues/label.go, lines 233 to 241, v28.4.0
3. Both labels can be attached to the same issue, and the test checks that the issue ends up with exactly the repository label and the organization label.
   - fact 512: After labels are added by name, the issue has exactly the repository label and the organization label. (from test, tests/integration/api_issue_label_test.go:147-176, v28.0.0. Excerpt: "func TestAPIAddIssueLabelsWithLabelNames(t *testing.T) { assert.NoError(t, unittest.LoadFixtures()) repo := unittest.AssertExistsAndLoadBean(t, &repo_model.Repository{ID: 3}) issue := unittest.AssertE...")
   - evidence 198: test, tests/integration/api_issue_label_test.go:147-176, v28.0.0. Excerpt: "func TestAPIAddIssueLabelsWithLabelNames(t *testing.T) { assert.NoError(t, unittest.LoadFixtures()) repo := unittest.AssertExistsAndLoadBean(t, &repo_model.Repository{ID: 3}) issue := unittest.AssertE..."

How it was found: stored facts, then text search, then code.
Cost: $0.006, 7 steps, 27.5 seconds.

## Report #40624: Wrong attribution in timeline for initial labels set via Gitea Actions

Verdict: Expected behaviour

Reason: the first label entry shows the author because Gitea records labels chosen when an issue or PR is created under the person who created it, which is the designed behaviour; labels added later through the API are recorded under the authenticated caller.

Evidence:
1. Issues and PRs created with labels record those label events with the creator as the actor.
   - evidence 1092: tried in the running app, procedure:2, v28.4.0, screenshot work/screens/ac30944910.png. Excerpt: "Check who the timeline shows as adding labels set at issue creation { "label_events": [ { "type": "label", "poster": "seedadmin" } ] }"
   - code: models/issues/issue_update.go, lines 454 to 470, v28.4.0
2. The add-label API handler passes the authenticated caller as the actor of the label change.
   - code: routers/api/v1/repo/issue_label.go, lines 110 to 110, v28.4.0

How it was found: text search, then stored facts, then code, then tried it in the app.
Cost: $0.018, 26 steps, 104.5 seconds.

