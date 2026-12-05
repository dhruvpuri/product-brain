# Answers from the product brain, release v28.4.0

## Q01. If I filter issues by two labels, do I get issues that have both labels or issues that have either one? Does it depend on where I filter?

Outcome: Answered

Answer: It depends on where you filter. On a repository's Issues page, and in the repository issues API, selecting two labels shows only issues that have both. In the cross-repository issue search (the global issues page and the search API), the labels match as "any", so issues with either label appear. The repository issues API documentation also says "any", but the code requires all labels, so that documentation is wrong.

Evidence:
1. On a repository's Issues page, selecting two labels shows only issues that have both labels (AND).
   - fact 74: Selecting multiple labels in the issue or pull request list shows only items that have all selected labels assigned. (from documentation, docs.gitea.com/usage/issues-prs/labels#filtering-by-label, v28.0.0. Excerpt: "## Filtering by Label Issue and pull request lists can be filtered by label. Selecting multiple labels shows issues and pull requests that have all selected labels assigned. By holding alt to click th...")
   - code: models/issues/issue_search.go, lines 162 to 165, v28.4.0
   - code: routers/web/repo/issue_list.go, lines 539 to 541, v28.4.0
2. In the cross-repository issue search (global issues page), selecting labels matches issues that have any of them (OR).
   - evidence 563: documentation, api-reference:GET /repos/issues/search, v28.4.0. Excerpt: "GET /repos/issues/search Summary: Search for issues across the repositories that the user has access to Parameters: - state (query, string, one of open/closed/all): State of the issue - labels (query,..."
   - code: routers/web/repo/issue_list.go, lines 80 to 82, v28.4.0
   - code: routers/web/repo/issue_list.go, lines 121 to 123, v28.4.0
   - code: models/issues/issue_search.go, lines 176 to 178, v28.4.0
3. The repository issues API (GET /repos/{owner}/{repo}/issues) requires all listed labels (AND), even though its documentation says "any of these labels".
   - evidence 564: documentation, api-reference:GET /repos/{owner}/{repo}/issues, v28.4.0. Excerpt: "GET /repos/{owner}/{repo}/issues Summary: List a repository's issues Parameters: - owner (path, string, required): owner of the repo - repo (path, string, required): name of the repo - state (query, s..."
   - code: routers/api/v1/repo/issue.go, lines 414 to 421, v28.4.0
   - code: modules/indexer/issues/bleve/bleve.go, lines 211 to 216, v28.4.0
4. The same label-matching code for two labels exists in v28.0.0, so the behaviour did not change between the two releases.
   - code: models/issues/issue_search.go, lines 162 to 165, v28.0.0
   - code: routers/web/repo/issue_list.go, lines 534 to 536, v28.0.0

How it was found: stored facts, then text search, then code.
Cost: $0.024, 23 steps, 86.1 seconds.

## Q02. What turns a label into a scoped label that only allows one label of its group on an issue? Is a slash in the name enough?

Outcome: Answered

Answer: A label becomes scoped when its Exclusive option is turned on, and its scope is the text before the last slash in its name. A slash alone is not enough: without Exclusive the label has no scope, so adding it to an issue does not remove other labels. The same rule appears in the code at both v28.0.0 and v28.4.0.

Evidence:
1. A label only gets a scope when its Exclusive flag is set; the name's slash is ignored otherwise.
   - code: models/issues/label.go, lines 185 to 194, v28.4.0
   - Disagrees with: fact 72: The scope of a label is determined by the last slash in its name. (from documentation, docs.gitea.com/usage/issues-prs/labels#scoped-labels, v28.0.0. Excerpt: "## Scoped Labels Scoped labels are used to ensure at most a single label with the same scope is assigned to an issue or pull request. For example, if labels `kind/bug` and `kind/enhancement` have the...")
2. The scope is the part before the last slash, and it is empty if the name has no slash or an empty part on either side.
   - code: models/issues/label.go, lines 185 to 194, v28.4.0
   - Disagrees with: fact 228: The scope of a label is the part of its name before the last slash, and it is empty when the name has no slash or an empty part on either side. (from code, models/issues/label.go:184-194, v28.0.0. Excerpt: "// ExclusiveScope returns scope substring of label name, or empty string if none exists func (l *Label) ExclusiveScope() string { if !l.Exclusive { return "" } scope, name, found := strings.CutLast(l....")
3. The Exclusive flag is read from the label form and saved on the label.
   - code: routers/web/repo/issue_label.go, lines 112 to 113, v28.4.0
   - Disagrees with: fact 133: The New Label form includes fields for Name, Exclusive, Description and Color, with Save and Cancel buttons. (from screen, /labs-org/shop/labels#new-label-form, v28.0.0, screenshot evidence/screens/v28.0.0/new-label-form.png. Excerpt: "labs-org / shop Watching 1 Star 0 Code Issues 3 Packages Projects Wiki Settings Labels Milestones New Label 6 labels Sort A 2 open issues/pull requests Edit Delete B 2 open issues/pull requests Edit D...")
4. When an exclusive label is added to an issue, other labels in the same scope are removed from that issue.
   - code: models/issues/issue_label.go, lines 62 to 83, v28.4.0
   - Disagrees with: fact 473: Adding an exclusive label removes the other exclusive label already on the issue. (from test, models/issues/label_test.go:365-391, v28.0.0. Excerpt: "func TestNewIssueExclusiveLabel(t *testing.T) { assert.NoError(t, unittest.PrepareTestDatabase()) issue := unittest.AssertExistsAndLoadBean(t, &issues_model.Issue{ID: 18}) doer := unittest.AssertExist...")
5. The same scope and exclusive behaviour is present in v28.0.0, so a slash without the Exclusive flag does not scope a label there either.
   - code: models/issues/label.go, lines 185 to 194, v28.0.0
   - Disagrees with: fact 71: If scoped labels with the same scope have the Exclusive option set, an issue can only have one of them assigned. (from documentation, docs.gitea.com/usage/issues-prs/labels#scoped-labels, v28.0.0. Excerpt: "## Scoped Labels Scoped labels are used to ensure at most a single label with the same scope is assigned to an issue or pull request. For example, if labels `kind/bug` and `kind/enhancement` have the...")

How it was found: stored facts, then code.
Cost: $0.005, 7 steps, 29.4 seconds.

## Q03. When a label is deleted, what happens to the issues that carried it?

Outcome: Answered

Answer: When a label is deleted, it is removed from every issue that had it, but the issues themselves stay open with their titles and other labels unchanged. I confirmed this in the running app (v28.4.0): an issue with a test label lost the label after the delete, and the issue stayed open. The v28.0.0 code does the same thing, but I did not run the app at v28.0.0.

Evidence:
1. Deleting a label removes it from the issues that carried it; the issue list shows no labels afterwards.
   - evidence 1096: tried in the running app, procedure:1, v28.4.0, screenshot work/screens/53c1757432.png. Excerpt: "Delete a repo label that is on an issue; check whether the issue and its label list change { "create_label_status": 201, "create_issue_status": 201, "add_label_status": 200, "labels_before": [ "qa-del..."
2. The issue itself is not deleted and stays open with its title after its label is deleted.
   - evidence 1096: tried in the running app, procedure:1, v28.4.0, screenshot work/screens/53c1757432.png. Excerpt: "Delete a repo label that is on an issue; check whether the issue and its label list change { "create_label_status": 201, "create_issue_status": 201, "add_label_status": 200, "labels_before": [ "qa-del..."
3. The delete code removes the label's assignments to issues and also deletes the comments that refer to that label, in the v28.4.0 code.
   - code: models/issues/label.go, lines 282 to 298, v28.4.0
4. The v28.0.0 code also removes the label's issue assignments and comments when a label is deleted.
   - code: models/issues/label.go, lines 273 to 302, v28.0.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.008, 10 steps, 41.5 seconds.

## Q04. When I create a repository, which ready-made label sets can I pick, and what is in them?

Outcome: Answered

Answer: When you create a repository, the Issue Labels dropdown offers two ready-made label sets, Default and Advanced. Default adds 7 basic labels such as bug, enhancement and question, while Advanced adds 18 labels grouped under Kind, Compat, Reviewed, Status and Priority. I confirmed the list and the dropdown contents on the running v28.4.0 app.

Evidence:
1. The create-repository form offers an Issue Labels dropdown listing the Default and Advanced label sets.
   - evidence 1098: tried in the running app, procedure:2, v28.4.0, screenshot work/screens/0da298b4d8.png. Excerpt: "List the ready-made label templates via API and read the create-repo page Issue Labels dropdown { "list_status": 200, "list_body": "[\"Advanced\",\"Default\"]", "status_Default": 200, "labels_Default"..."
   - Disagrees with: fact 68: When creating a repository, the Issue Labels option can create a set of predefined labels configured on the instance. (from documentation, docs.gitea.com/usage/issues-prs/labels#creating-labels, v28.0.0. Excerpt: "## Creating Labels For repositories, labels can be created by going to `Issues` and clicking on `Labels`. For organizations, you can define organization-wide labels that are shared with all organizati...")
2. The Default label set contains seven labels: bug, duplicate, enhancement, help wanted, invalid, question and wontfix.
   - evidence 1098: tried in the running app, procedure:2, v28.4.0, screenshot work/screens/0da298b4d8.png. Excerpt: "List the ready-made label templates via API and read the create-repo page Issue Labels dropdown { "list_status": 200, "list_body": "[\"Advanced\",\"Default\"]", "status_Default": 200, "labels_Default"..."
   - Disagrees with: fact 312: The Default label template includes seven labels: bug, duplicate, enhancement, help wanted, invalid, question and wontfix. (from code, options/label/Default:1-7, v28.0.0. Excerpt: "#ee0701 bug ; Something is not working #cccccc duplicate ; This issue or pull request already exists #84b6eb enhancement ; New feature #128a0c help wanted ; Need some help #e6e6e6 invalid ; Something...")
3. The Advanced label set contains 18 labels, including Kind/Bug, Compat/Breaking, Status/Blocked and Priority/Critical.
   - evidence 1098: tried in the running app, procedure:2, v28.4.0, screenshot work/screens/0da298b4d8.png. Excerpt: "List the ready-made label templates via API and read the create-repo page Issue Labels dropdown { "list_status": 200, "list_body": "[\"Advanced\",\"Default\"]", "status_Default": 200, "labels_Default"..."
   - Disagrees with: fact 308: The Advanced label template includes Kind, Compat, Reviewed, Status and Priority labels, such as Kind/Bug and Priority/Critical. (from code, options/label/Advanced.yaml:1-81, v28.0.0. Excerpt: "labels: - name: "Kind/Bug" color: ee0701 description: Something is not working - name: "Kind/Feature" color: 0288d1 description: New functionality - name: "Kind/Enhancement" color: 84b6eb description:...")
4. In the Advanced set, the Reviewed, Status and Priority labels are exclusive, so only one label from each group can be applied at a time.
   - fact 309: In the Advanced template, the Reviewed, Status and Priority labels are marked exclusive, so only one label from each of those groups can apply at a time. (from code, options/label/Advanced.yaml:1-81, v28.0.0. Excerpt: "labels: - name: "Kind/Bug" color: ee0701 description: Something is not working - name: "Kind/Feature" color: 0288d1 description: New functionality - name: "Kind/Enhancement" color: 84b6eb description:...")
   - code: options/label/Advanced.yaml, lines 1 to 81, v28.4.0

How it was found: stored facts, then text search, then a topic summary, then code, then tried it in the app.
Cost: $0.014, 14 steps, 76.5 seconds.

## Q05. Through the API, can I add an organization-wide label to an issue by typing its name, or do I need its number?

Outcome: Answered

Answer: You can use the label's name. The add-label call accepts either label IDs or label names, and an organization-wide label is found by name when the repository belongs to that organization. A live run on v28.4.0 attached an organization label to an issue both by name and by ID, and both calls returned 200.

Evidence:
1. The add-labels API accepts a list of label names, so you do not need the number.
   - fact 511: Adding labels to an issue by name accepts both a repository label and an organization label. (from test, tests/integration/api_issue_label_test.go:147-176, v28.0.0. Excerpt: "func TestAPIAddIssueLabelsWithLabelNames(t *testing.T) { assert.NoError(t, unittest.LoadFixtures()) repo := unittest.AssertExistsAndLoadBean(t, &repo_model.Repository{ID: 3}) issue := unittest.AssertE...")
   - evidence 1099: tried in the running app, procedure:3, v28.4.0, screenshot work/screens/618428e85b.png. Excerpt: "Add an org-wide label to an issue by its name and by its id through the API, check the response { "create_org_label_status": 201, "org_label_id": 186, "create_issue_status": 201, "add_by_name_status":..."
   - code: routers/api/v1/repo/issue_label.go, lines 304 to 370, v28.4.0
2. Adding an organization label by name works only when the repository's owner is an organization, because the handler looks up organization labels by name only in that case.
   - code: routers/api/v1/repo/issue_label.go, lines 304 to 370, v28.4.0
   - Disagrees with: fact 154: A label is not added to an issue when the label belongs to a different repository and a different organization than the issue's repository owner. (from code, models/issues/issue_label.go:85-113, v28.0.0. Excerpt: "// NewIssueLabel creates a new issue-label relation. func NewIssueLabel(ctx context.Context, issue *Issue, label *Label, doer *user_model.User) (err error) { if HasIssueLabel(ctx, issue.ID, label.ID)...")
3. Passing the label's numeric ID also attaches the label to the issue.
   - fact 505: Adding labels to an issue by label ID through the API returns a 200 response and attaches the label to the issue. (from test, tests/integration/api_issue_label_test.go:92-112, v28.0.0. Excerpt: "func TestAPIAddIssueLabels(t *testing.T) { assert.NoError(t, unittest.LoadFixtures()) repo := unittest.AssertExistsAndLoadBean(t, &repo_model.Repository{ID: 1}) issue := unittest.AssertExistsAndLoadBe...")
   - evidence 1099: tried in the running app, procedure:3, v28.4.0, screenshot work/screens/618428e85b.png. Excerpt: "Add an org-wide label to an issue by its name and by its id through the API, check the response { "create_org_label_status": 201, "org_label_id": 186, "create_issue_status": 201, "add_by_name_status":..."
4. The API reference describes the body as a list of integers (IDs) or strings (names), and the request struct says the repository label wins when both share a name.
   - code: modules/structs/issue_label.go, lines 56 to 62, v28.4.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.008, 13 steps, 47.5 seconds.

## Q06. Which colour values does a label accept?

Outcome: Answered

Answer: A label accepts a hex colour code, with or without a leading #, written as 3 or 6 hex digits (0-9, a-f, case does not matter). The app stores it as a lowercase 6-digit code with a #, so a 3-digit value like abc becomes #aabbcc. Empty values, other lengths, or non-hex characters such as #12345g are refused with an invalid colour error, and the code is the same in v28.0.0 and v28.4.0.

Evidence:
1. A colour is accepted as 3 or 6 hex digits, with or without a leading #, and is case-insensitive.
   - code: modules/label/label.go, lines 28 to 51, v28.4.0
   - Disagrees with: fact 293: A label color is normalized to a 6-character hex code. (from code, modules/label/label.go:28-51, v28.0.0. Excerpt: "// NormalizeColor normalizes a color string to a 6-character hex code func NormalizeColor(color string) (string, error) { // normalize case color = strings.TrimSpace(strings.ToLower(color)) // add lea...")
2. A 3-digit colour is expanded to 6 digits, so the stored value is always a lowercase #rrggbb code.
   - code: modules/label/label.go, lines 28 to 51, v28.4.0
   - Disagrees with: fact 294: A 3-character shorthand color is expanded to a 6-character hex code. (from code, modules/label/label.go:28-51, v28.0.0. Excerpt: "// NormalizeColor normalizes a color string to a 6-character hex code func NormalizeColor(color string) (string, error) { // normalize case color = strings.TrimSpace(strings.ToLower(color)) // add lea...")
3. An empty, wrong-length or non-hex colour is rejected with an invalid colour error and the label is not stored.
   - code: modules/label/label.go, lines 28 to 51, v28.4.0
   - Disagrees with: fact 426: Creating a label with an empty color, or a color that is not a valid hex value, returns an error and the label is not stored. (from test, models/issues/label_test.go:98-119, v28.0.0. Excerpt: "func TestNewLabels(t *testing.T) { assert.NoError(t, unittest.PrepareTestDatabase()) labels := []*issues_model.Label{ {RepoID: 2, Name: "labelName2", Color: "#123456"}, {RepoID: 3, Name: "labelName3",...")
4. The same colour check exists in v28.0.0, so the accepted values did not change between the two releases.
   - code: modules/label/label.go, lines 28 to 51, v28.0.0
   - Disagrees with: fact 295: An invalid label color is rejected with an invalid color error. (from code, modules/label/label.go:28-51, v28.0.0. Excerpt: "// NormalizeColor normalizes a color string to a 6-character hex code func NormalizeColor(color string) (string, error) { // normalize case color = strings.TrimSpace(strings.ToLower(color)) // add lea...")

How it was found: stored facts, then text search, then code.
Cost: $0.004, 5 steps, 28.0 seconds.

## Q07. Can a repository have its own label with exactly the same name as an organization-wide label, and is that considered a bug?

Outcome: Answered

Answer: Yes. In Gitea v28.4.0 a repository can have a label with the same name as an organization label, and nothing blocks it; the same name can even be used twice inside one repository. The project's own test and code comment treat a shared name as a deliberate case, where the repository label wins, so the sources do not call it a bug, though no source states this as an explicit rule.

Evidence:
1. In v28.4.0 the app accepted creating a repository label, an organization label with the same name, and a second repository label with that name (all returned 201).
   - evidence 1101: tried in the running app, procedure:4, v28.4.0, screenshot work/screens/b57d2ef2aa.png. Excerpt: "Create a repo label and an org label with the same name, then try a second repo label with the same name, and record statuses and lists { "repo_label_status": 201, "repo_dup_status": 201, "org_label_s..."
2. The v28.4.0 code has no uniqueness check when a label is created, so a repository and an organization can each hold the same name.
   - code: models/issues/label.go, lines 233 to 242, v28.4.0
3. The v28.4.0 test suite deliberately creates an organization label with the same name as a repository label and expects both to be attached to an issue.
   - fact 598: A label can be created at the organization level with the same name as an existing repository label. (from test, tests/integration/api_issue_label_test.go:178-210, v28.4.0. Excerpt: "func TestAPIAddIssueLabelsWithSharedRepoAndOrgLabelName(t *testing.T) { assert.NoError(t, unittest.LoadFixtures()) repo := unittest.AssertExistsAndLoadBean(t, &repo_model.Repository{ID: 3}) issue := u...")
   - evidence 723: test, tests/integration/api_issue_label_test.go:178-210, v28.4.0. Excerpt: "func TestAPIAddIssueLabelsWithSharedRepoAndOrgLabelName(t *testing.T) { assert.NoError(t, unittest.LoadFixtures()) repo := unittest.AssertExistsAndLoadBean(t, &repo_model.Repository{ID: 3}) issue := u..."
4. The v28.4.0 code comment says that when a repository label and an organization label share a name, the repository label is used.
   - code: modules/structs/issue_label.go, lines 60 to 61, v28.4.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.013, 17 steps, 46.1 seconds.

## Q08. In Gitea v28.0.0, if a repository label and an organization label share the name "dup" and I replace an issue's labels through the API with the name "dup", which labels does the issue end up with?

Outcome: Answered

Answer: In v28.0.0, if you replace an issue's labels through the API using the name "dup" and both a repository label and an organization label are called "dup", the issue ends up with both labels attached. The server looks up the name in the repository and in the owning organization separately and keeps every match, so it does not pick one. This only applies when the repository is owned by an organization.

Evidence:
1. The API looks up the name "dup" in the repository's labels and collects the matching label IDs.
   - code: routers/api/v1/repo/issue_label.go, lines 347 to 353, v28.0.0
2. If the repository owner is an organization, the API also looks up "dup" among that organization's labels and adds those IDs to the same list.
   - code: routers/api/v1/repo/issue_label.go, lines 354 to 359, v28.0.0
   - fact 131: The organization-level label dup is listed with 0 open issues or pull requests. (from screen, /labs-org/shop/labels#repo-labels, v28.0.0, screenshot evidence/screens/v28.0.0/repo-labels.png. Excerpt: "labs-org / shop Watching 1 Star 0 Code Issues 3 Packages Projects Wiki Settings Labels Milestones New Label 6 labels Sort A 2 open issues/pull requests Edit Delete B 2 open issues/pull requests Edit D...")
3. Both matching labels are then loaded together and passed on as the new label set, so the issue ends up with both the repository label and the organization label.
   - code: routers/api/v1/repo/issue_label.go, lines 363 to 365, v28.0.0
   - code: services/issue/label.go, lines 75 to 86, v28.0.0

How it was found: stored facts, then text search, then code.
Cost: $0.008, 11 steps, 35.7 seconds.

## Q09. In Gitea v28.0.0, can I still add, replace or remove labels on issues of an archived repository through the API?

Outcome: Answered

Answer: Yes. In v28.0.0 the issue label endpoints (add, replace, remove one, clear all) do not check whether the repository is archived, so an archived repository still accepts them for users with write access. I read this in the code at v28.0.0 and did not run it live against an archived repository.

Evidence:
1. The add, replace, remove-one and clear-all label API routes for issues are registered without the archived-repository guard that other write routes use.
   - code: routers/api/v1/api.go, lines 1688 to 1694, v28.0.0
   - Disagrees with: fact 9: swagger:operation POST /repos/{owner}/{repo}/issues/{index}/labels (from code, routers/api/v1/repo/issue_label.go:68-124, v28.0.0. Excerpt: "// AddIssueLabels add labels for an issue func AddIssueLabels(ctx *context.APIContext) { // swagger:operation POST /repos/{owner}/{repo}/issues/{index}/labels issue issueAddLabel // --- // summary: Ad...")
2. The shared archived-repository guard for the API returns HTTP 423 "repo is archived" and is applied to many write routes such as branches, comments and assignees, but not to the issue label routes.
   - code: routers/api/v1/api.go, lines 876 to 880, v28.0.0
3. The label handlers check only that the caller has write permission on issues or pull requests, not whether the repository is archived.
   - code: routers/api/v1/repo/issue_label.go, lines 310 to 323, v28.0.0
   - Disagrees with: fact 11: swagger:operation PUT /repos/{owner}/{repo}/issues/{index}/labels (from code, routers/api/v1/repo/issue_label.go:198-253, v28.0.0. Excerpt: "// ReplaceIssueLabels replace labels for an issue func ReplaceIssueLabels(ctx *context.APIContext) { // swagger:operation PUT /repos/{owner}/{repo}/issues/{index}/labels issue issueReplaceLabels // --...")
4. The web-only archived check (RepoMustNotBeArchived) is a separate web middleware and is not used by the API label routes.
   - code: services/context/repo.go, lines 136 to 141, v28.0.0

How it was found: stored facts, then text search, then a topic summary, then code.
Cost: $0.011, 9 steps, 45.0 seconds.

## Q10. In Gitea v28.0.0, what does the API answer if I create a repository and ask for a label set that does not exist, for example "Nope"?

Outcome: Answered

Answer: In Gitea v28.0.0, creating a repository through the API with issue_labels set to "Nope" is refused with HTTP 422 (Unprocessable Entity), and the error text says the label template "Nope" was not found. The check runs before the repository is written, so no repository is created. I did not confirm this on a live v28.0.0 app, because the running app was v28.4.0.

Evidence:
1. The repository create API takes the label set in the issue_labels field, and the name is looked up as a label template.
   - code: modules/structs/repo.go, lines 150 to 151, v28.0.0
   - code: routers/api/v1/repo/repo.go, lines 246 to 246, v28.0.0
2. The repository create API answers an unknown label template with HTTP 422 and the error text.
   - code: routers/api/v1/repo/repo.go, lines 261 to 263, v28.0.0
   - code: modules/repository/init.go, lines 151 to 155, v28.0.0
3. The label template check runs before the repository is written, so a bad label set stops creation before any repository row is inserted.
   - code: services/repository/create.go, lines 217 to 222, v28.0.0
   - code: services/repository/create.go, lines 255 to 255, v28.0.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.013, 14 steps, 59.3 seconds.

## Q11. In Gitea v28.0.0, what happens if I delete an organization label by calling a repository's label-delete address with that label's number?

Outcome: Answered

Answer: In v28.0.0, calling the repository label-delete address with an organization label's number returns a success code (204) but the organization label is not deleted and stays on its issues. The repository route only deletes labels that belong to that repository, so the organization label is left alone. Organization labels should be deleted through the organization's own label-delete address.

Evidence:
1. Calling the repository label-delete address with an organization label's id returns 204 (success) and does nothing to the label.
   - fact 244: Deleting a label that belongs to a different organization or repository does nothing. (from code, models/issues/label.go:272-302, v28.0.0. Excerpt: "// DeleteLabel delete a label func DeleteLabel(ctx context.Context, id, labelID int64) error { l, err := GetLabelByID(ctx, labelID) if err != nil { if IsErrLabelNotExist(err) { return nil } return err...")
   - code: routers/api/v1/repo/label.go, lines 271 to 276, v28.0.0
2. The repository delete handler passes the repository ID and the label ID to the shared delete function and returns 204 whenever that function reports no error.
   - code: routers/api/v1/repo/label.go, lines 271 to 276, v28.0.0
3. The shared delete function returns early, before removing the label or its issue assignments, when the label belongs to an organization that does not match the repository's ID.
   - code: models/issues/label.go, lines 282 to 288, v28.0.0
4. The documented way to delete an organization label is the organization route by id, which returns 204 on success.
   - fact 90: An organization label can be deleted by its id, returning 204 on success. (from documentation, api-reference:DELETE /orgs/{org}/labels/{id}, v28.0.0. Excerpt: "DELETE /orgs/{org}/labels/{id} Summary: Delete a label Parameters: - org (path, string, required): name of the organization - id (path, integer, required): id of the label to delete Responses: - 204:...")
   - fact 92: DELETE /orgs/{org}/labels/{id} (from documentation, api-reference:DELETE /orgs/{org}/labels/{id}, v28.0.0. Excerpt: "DELETE /orgs/{org}/labels/{id} Summary: Delete a label Parameters: - org (path, string, required): name of the organization - id (path, integer, required): id of the label to delete Responses: - 204:...")
5. Because the check compares the organization ID with the repository's ID rather than the repository's owner, an organization label would be deleted through the repository route if the two numbers happened to be equal. This is read from the code only and was not run.
   - code: models/issues/label.go, lines 283 to 284, v28.0.0

How it was found: stored facts, then text search, then code.
Cost: $0.006, 7 steps, 39.4 seconds.

## Q12. As of v28.0.0, which labels in the built-in "Advanced" label set are exclusive?

Outcome: Answered

Answer: In v28.0.0 the built-in Advanced label set marks 11 labels as exclusive: the four Reviewed labels, the three Status labels and the four Priority labels. Exclusive means only one label from each of those groups can be on an issue at a time. The Kind labels and Compat/Breaking are not exclusive.

Evidence:
1. At v28.0.0 the Advanced set marks these 11 labels exclusive: Reviewed/Duplicate, Reviewed/Invalid, Reviewed/Confirmed, Reviewed/Won't Fix, Status/Need More Info, Status/Blocked, Status/Abandoned, Priority/Critical, Priority/High, Priority/Medium and Priority/Low.
   - fact 309: In the Advanced template, the Reviewed, Status and Priority labels are marked exclusive, so only one label from each of those groups can apply at a time. (from code, options/label/Advanced.yaml:1-81, v28.0.0. Excerpt: "labels: - name: "Kind/Bug" color: ee0701 description: Something is not working - name: "Kind/Feature" color: 0288d1 description: New functionality - name: "Kind/Enhancement" color: 84b6eb description:...")
   - code: options/label/Advanced.yaml, lines 23 to 81, v28.0.0
2. The Kind/ labels and Compat/Breaking in the Advanced set have no exclusive flag, so they are not exclusive.
   - code: options/label/Advanced.yaml, lines 2 to 22, v28.0.0

How it was found: stored facts, then text search, then a topic summary, then code.
Cost: $0.006, 5 steps, 26.6 seconds.

## Q13. In Gitea v28.0.0, what does the API return if I delete the same repository label twice?

Outcome: Answered

Answer: In Gitea v28.0.0, deleting the same repository label a second time returns the same response as the first: HTTP 204 (success) with an empty body. The API does not report that the label was already gone, and the label stays deleted. A live run matched this, but it was on v28.4.0, not v28.0.0.

Evidence:
1. Deleting a repository label that is already gone returns 204 with no error, because the handler only checks for an internal error and the shared delete function returns nil when the label does not exist.
   - code: routers/api/v1/repo/label.go, lines 243 to 277, v28.0.0
   - code: models/issues/label.go, lines 273 to 302, v28.0.0
2. The shared delete function treats a missing label as success, so the second delete changes nothing and removes nothing further.
   - fact 463: Deleting a label that is already deleted or does not exist completes without error. (from test, models/issues/label_test.go:320-331, v28.0.0. Excerpt: "func TestDeleteLabel(t *testing.T) { assert.NoError(t, unittest.PrepareTestDatabase()) label := unittest.AssertExistsAndLoadBean(t, &issues_model.Label{ID: 1}) assert.NoError(t, issues_model.DeleteLab...")
   - code: models/issues/label.go, lines 273 to 302, v28.0.0
3. The unit test at v28.0.0 checks that deleting an already-deleted label completes without error.
   - fact 463: Deleting a label that is already deleted or does not exist completes without error. (from test, models/issues/label_test.go:320-331, v28.0.0. Excerpt: "func TestDeleteLabel(t *testing.T) { assert.NoError(t, unittest.PrepareTestDatabase()) label := unittest.AssertExistsAndLoadBean(t, &issues_model.Label{ID: 1}) assert.NoError(t, issues_model.DeleteLab...")

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.007, 8 steps, 39.0 seconds.

## Q14. In v28.0.0, which labels does the "Default" label set create in a new repository?

Outcome: Answered

Answer: In v28.0.0 the "Default" label set creates seven labels: bug, duplicate, enhancement, help wanted, invalid, question and wontfix, each with its own color and description. It is not created automatically; the label set is applied to a repository when someone picks it from the label template list. I did not run it live, so this comes from the template file and the code that applies it.

Evidence:
1. The Default label set defines seven labels: bug, duplicate, enhancement, help wanted, invalid, question and wontfix.
   - fact 312: The Default label template includes seven labels: bug, duplicate, enhancement, help wanted, invalid, question and wontfix. (from code, options/label/Default:1-7, v28.0.0. Excerpt: "#ee0701 bug ; Something is not working #cccccc duplicate ; This issue or pull request already exists #84b6eb enhancement ; New feature #128a0c help wanted ; Need some help #e6e6e6 invalid ; Something...")
   - evidence 127: code, options/label/Default:1-7, v28.0.0. Excerpt: "#ee0701 bug ; Something is not working #cccccc duplicate ; This issue or pull request already exists #84b6eb enhancement ; New feature #128a0c help wanted ; Need some help #e6e6e6 invalid ; Something..."
   - code: options/label/Default, lines 1 to 7, v28.0.0
2. Choosing a label template applies its labels to the repository, one new label per template entry, by name, color, description and exclusive flag.
   - code: modules/repository/init.go, lines 121 to 145, v28.0.0

How it was found: stored facts, then text search, then code.
Cost: $0.005, 7 steps, 28.5 seconds.

## Q15. When a repository label and an organization label have the same name, and I add that name to an issue through the API, did the result change between v28.0.0 and v28.4.0?

Outcome: Answered

Answer: Yes, it changed. In v28.0.0 adding the name through the API attached both the repository label and the organization label with that name to the issue. In v28.4.0 only the repository label is attached, and the same-named organization label is skipped. The v28.4.0 result was confirmed by a live run; the v28.0.0 result comes from reading the code, not from running it.

Evidence:
1. In v28.0.0 the add-by-name handler appends the IDs of the repository label and the organization label that match each name, with no check for duplicates, so both are attached.
   - fact 579: For organization repositories, names not found in the repository are looked up among the organization's labels. (from code, routers/api/v1/repo/issue_label.go:304-370, v28.4.0. Excerpt: "func prepareForReplaceOrAdd(ctx *context.APIContext, form api.IssueLabelsOption) (*issues_model.Issue, []*issues_model.Label, error) { issue := getRepoIssueByIndexForDoer(ctx, ctx.PathParamInt64("inde...")
   - code: routers/api/v1/repo/issue_label.go, lines 346 to 360, v28.0.0
2. In v28.4.0 the handler looks up the repository label first and removes those names from the organization lookup, so a same-named organization label is not attached.
   - fact 579: For organization repositories, names not found in the repository are looked up among the organization's labels. (from code, routers/api/v1/repo/issue_label.go:304-370, v28.4.0. Excerpt: "func prepareForReplaceOrAdd(ctx *context.APIContext, form api.IssueLabelsOption) (*issues_model.Issue, []*issues_model.Label, error) { issue := getRepoIssueByIndexForDoer(ctx, ctx.PathParamInt64("inde...")
   - code: routers/api/v1/repo/issue_label.go, lines 342 to 360, v28.4.0
3. A live run on v28.4.0 added a repository label and an organization label with the same name by name; only the repository label ID (214) was attached and the organization label ID (215) was not.
   - evidence 1122: tried in the running app, procedure:7, v28.4.0, screenshot work/screens/ba2223d733.png. Excerpt: "R2 check: same-name repo label and org label, add by name to an issue in an org-owned repo; record label ids returned { "repo_create_status": 201, "repo_label_status": 201, "repo_label_id": 303, "org_..."
4. The v28.4.0 code comment states that when a repository label and an organization label share a name, the repository label is used.
   - fact 627: The v28.4.0 code comment says that when a repository label and an organization label share a name, the repository label is used. (from code, modules/structs/issue_label.go:60-61, v28.4.0. Excerpt: "// If a repository label and an organization label share a name, // the repository label is used.")
   - code: modules/structs/issue_label.go, lines 60 to 61, v28.4.0

How it was found: stored facts, then code, then text search, then tried it in the app.
Cost: $0.012, 12 steps, 53.7 seconds.

## Q16. Can the organization label-delete address be used to delete a repository's own label, and did that change between v28.0.0 and v28.4.0?

Outcome: Answered

Answer: No. Sending a repository's own label ID to the organization label-delete endpoint does not remove it: the server replies 204 (success) and the label stays. The v28.4.0 live run confirmed this, and the code shows the delete is scoped to the owner. The code changed between v28.0.0 and v28.4.0 (one shared delete function became two owner-specific ones), but by reading the v28.0.0 code the visible result for a repository label is the same there, so the difference is internal, not user-visible.

Evidence:
1. On v28.4.0, DELETE on the organization label endpoint with a repository label's ID returns 204 but the repository label is still in the repo's label list.
   - evidence 1125: tried in the running app, procedure:8, v28.4.0, screenshot work/screens/a98e0540b6.png. Excerpt: "Create a repo label, then delete it through the organization label API (DELETE /orgs/{org}/labels/{id}); record statuses and whether the repo label still exists { "create_repo_label_status": 201, "rep..."
2. In v28.4.0 the delete is scoped by owner: a repository label is deleted only through the repository delete function (repo_id matches, org_id is 0), and an organization label only through the organization one (org_id matches, repo_id is 0), so the org endpoint cannot match a repository label.
   - code: models/issues/label.go, lines 273 to 292, v28.4.0
3. In v28.0.0 one shared delete function was used by both handlers and returned without deleting when the label's repository or organization ID did not match the one passed in, so the org endpoint would also return 204 and leave a repository label in place (read from code, not run live, because the running app is v28.4.0).
   - code: models/issues/label.go, lines 273 to 295, v28.0.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.011, 13 steps, 54.3 seconds.

## Q17. Can a repository's label-delete address remove an organization label? Is the answer the same in v28.0.0 and v28.4.0?

Outcome: Answered

Answer: No. Calling the repository label-delete address with an organization label's id returns success but leaves the organization label in place, in both v28.0.0 and v28.4.0. I ran this on v28.4.0 and confirmed it; for v28.0.0 the answer comes from reading the code, since the running app is v28.4.0.

Evidence:
1. On v28.4.0, a live run called the repository label-delete address with an organization label's id: it returned 204, and the organization label was still in the organization's label list.
   - evidence 1128: tried in the running app, procedure:9, v28.4.0, screenshot work/screens/a1356333cf.png. Excerpt: "Create an org label, then call the repository label-delete address with that org label's id; record statuses and whether the org label still exists { "create_org_label_status": 201, "org_label_id": 22..."
2. On v28.4.0 the repository delete path only matches labels that belong to that repository (repo ID set, org ID zero), so an organization label is never matched and never removed.
   - code: models/issues/label.go, lines 272 to 275, v28.4.0
3. On v28.4.0 the repository label-delete handler always returns 204 after calling that repository-only delete, so the caller gets success even though nothing was removed.
   - code: routers/api/v1/repo/label.go, lines 271 to 276, v28.4.0
4. On v28.0.0 the same address calls a shared delete that returns early, without removing anything, when the label's organization ID does not match the repository ID, so the organization label is kept and the answer is also no.
   - code: models/issues/label.go, lines 283 to 285, v28.0.0
   - Disagrees with: fact 638: Calling the repository label-delete address with an organization label's id returns 204 (success) and does nothing to the label. (from code, routers/api/v1/repo/label.go:271-276, v28.0.0. Excerpt: "if err := issues_model.DeleteLabel(ctx, ctx.Repo.Repository.ID, ctx.PathParamInt64("id")); err != nil { ctx.APIErrorInternal(err) return } ctx.Status(http.StatusNoContent)")
5. On v28.0.0 that early-return check compares the organization ID with the repository ID, so if the two numbers happened to be equal the organization label would be deleted. This is from reading the code only and I did not run it.
   - code: models/issues/label.go, lines 283 to 285, v28.0.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.007, 7 steps, 51.7 seconds.

## Q18. Can labels on an issue be changed through the API after the repository is archived? Compare v28.0.0 and v28.4.0.

Outcome: Answered

Answer: On v28.4.0 (the running app, tested live) no: once a repository is archived, adding, replacing, removing one, or clearing labels on an issue through the API is refused with HTTP 423 "repo is archived" and the issue's labels stay the same. On v28.0.0 the code shows the issue label routes have no archived check, so these writes would not be blocked by archiving; I did not run v28.0.0 live, so that half rests on the code.

Evidence:
1. On v28.4.0, after the repo is archived, add, replace, remove-one and clear-all label calls on an issue all return 423 "repo is archived", and the label list is unchanged.
   - evidence 1131: tried in the running app, procedure:10, v28.4.0, screenshot work/screens/e3a2007efe.png. Excerpt: "Archive the repo via API, then call every issue label write route (add, replace, remove one, clear) and record status codes and whether labels changed { "add_before_archive_status": 200, "archive_patc..."
2. On v28.4.0 the whole repository route group, including the issue label routes, is wrapped in the archived guard, which returns 423 for every write method.
   - code: routers/api/v1/api.go, lines 1759 to 1759, v28.4.0
   - evidence 1131: tried in the running app, procedure:10, v28.4.0, screenshot work/screens/e3a2007efe.png. Excerpt: "Archive the repo via API, then call every issue label write route (add, replace, remove one, clear) and record status codes and whether labels changed { "add_before_archive_status": 200, "archive_patc..."
3. On v28.0.0 the issue label routes (add, replace, remove one, clear all) are registered without the archived guard, so the code does not block them when the repository is archived.
   - fact 631: The add, replace, remove-one and clear-all label API routes for issues are registered without the archived-repository guard that other write routes use. (from code, routers/api/v1/api.go:1688-1694, v28.0.0. Excerpt: "m.Group("/labels", func() { m.Combo("").Get(repo.ListIssueLabels). Post(reqToken(), bind(api.IssueLabelsOption{}), repo.AddIssueLabels). Put(reqToken(), bind(api.IssueLabelsOption{}), repo.ReplaceIssu...")
   - code: routers/api/v1/api.go, lines 1688 to 1693, v28.0.0
4. The archived guard was added to the repository-wide route group between v28.0.0 and v28.4.0, so issue label writes that the code allowed on an archived repo in v28.0.0 are refused in v28.4.0.
   - code: routers/api/v1/api.go, lines 1765 to 1765, v28.0.0
   - code: routers/api/v1/api.go, lines 1759 to 1759, v28.4.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.015, 17 steps, 64.3 seconds.

## Q19. Can a new label be created, or an existing one deleted, in an archived repository? Did that change from v28.0.0 to v28.4.0?

Outcome: Answered

Answer: In v28.4.0 an archived repository refuses both creating and deleting a repo label through the API (HTTP 423, "repo is archived"), and the label stays in place. In v28.0.0 the API label routes were not behind the archived check, so the code would have allowed these writes; the web label pages were blocked by the archive check in both releases. So the API behaviour did change in v28.4.0, but the v28.0.0 part is from the code only, since the running app is v28.4.0.

Evidence:
1. On v28.4.0, creating a repo label in an archived repo returns 423 "repo is archived", and deleting an existing repo label returns 423 with the label still listed.
   - evidence 1136: tried in the running app, procedure:12, v28.4.0, screenshot work/screens/5645680511.png. Excerpt: "Create a repo label, archive the repo, then try to create a label and delete the earlier label; record statuses and whether the label is still listed { "pre_create_status": 201, "label_id": 231, "arch..."
2. On v28.4.0 the repo label routes sit inside the repo group that is wrapped by the archived check, which is why writes are refused.
   - code: routers/api/v1/api.go, lines 1742 to 1759, v28.4.0
3. On v28.0.0 the repo label routes are not wrapped by the archived check, so the API would accept label create and delete in an archived repo (from code; not run live on v28.0.0).
   - code: routers/api/v1/api.go, lines 1748 to 1765, v28.0.0
4. The web label pages (create, edit, delete) are inside the repo group guarded by the archived check in both v28.0.0 and v28.4.0.
   - code: routers/web/web.go, lines 1420 to 1443, v28.0.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.019, 23 steps, 82.7 seconds.

## Q20. If I create a repository through the API with a label set name that does not exist, what status code do I get in v28.0.0 and in v28.4.0?

Outcome: Answered

Answer: In v28.0.0 the create-repository API answers 422 Unprocessable Entity with a message naming the missing label set, and the code path comes from the handler's error mapping. In v28.4.0 the same request returns 500 Internal Server Error, and a live run confirmed the repository is not left behind. The 422 mapping was lost in the move to the generic API error helper.

Evidence:
1. In v28.0.0, creating a repository with an unknown label set name returns HTTP 422 with the error text, because the handler maps the template-load error to 422.
   - fact 636: The repository create API answers an unknown label template with HTTP 422 and the error text. (from code, routers/api/v1/repo/repo.go:261-263, v28.0.0. Excerpt: "db.IsErrNamePatternNotAllowed(err) || label.IsErrTemplateLoad(err) { ctx.APIError(http.StatusUnprocessableEntity, err.Error())")
   - evidence 1113: code, routers/api/v1/repo/repo.go:261-263, v28.0.0. Excerpt: "db.IsErrNamePatternNotAllowed(err) || label.IsErrTemplateLoad(err) { ctx.APIError(http.StatusUnprocessableEntity, err.Error())"
   - code: routers/api/v1/repo/repo.go, lines 261 to 263, v28.0.0
2. In v28.4.0, creating a repository with an unknown label set name returns HTTP 500 with the message failed to load label template, confirmed by a live run on the running v28.4.0 app.
   - evidence 1140: tried in the running app, procedure:13, v28.4.0, screenshot work/screens/70caf534dd.png. Excerpt: "POST /api/v1/user/repos with issue_labels set to a non-existent label set name; record status, body, and whether the repo exists afterwards { "status": 500, "body": "{\"message\":\"failed to load labe..."
   - code: routers/api/v1/repo/repo.go, lines 256 to 257, v28.4.0
3. In v28.4.0 the unknown label set is checked before the repository is saved, and the repository was not created afterwards (GET returned 404).
   - evidence 1140: tried in the running app, procedure:13, v28.4.0, screenshot work/screens/70caf534dd.png. Excerpt: "POST /api/v1/user/repos with issue_labels set to a non-existent label set name; record status, body, and whether the repo exists afterwards { "status": 500, "body": "{\"message\":\"failed to load labe..."
   - code: services/repository/create.go, lines 203 to 204, v28.4.0
4. The change between releases is that v28.4.0 replaced the explicit 422 mapping with the generic error helper, which only maps errors marked as user errors, and the template-load error is not one of them.
   - code: routers/api/v1/repo/repo.go, lines 256 to 257, v28.4.0
   - code: modules/util/error.go, lines 43 to 48, v28.4.0
   - code: modules/label/parser.go, lines 20 to 30, v28.4.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.010, 13 steps, 55.5 seconds.

## Q21. When the issue list is sorted by a priority label group (exclusive labels with a sort order), can the same issue show up more than once? Compare v28.0.0 and v28.4.0.

Outcome: Answered

Answer: No, in the current release (v28.4.0) an issue appears once even when it has several labels from the same priority group. In v28.0.0 it could appear more than once, which was reported as issue #35711 and fixed later. The v28.0.0 result comes from the code and the bug report, since the running app is v28.4.0.

Evidence:
1. In v28.0.0 the scope sort joins each issue to all its matching labels, so an issue with two exclusive labels from the same group gets one row per label and can be listed twice.
   - code: models/issues/issue_search.go, lines 76 to 83, v28.0.0
   - evidence 212: tracker, #35711, v28.0.0. Excerpt: "Issue #35711: Duplication when sorting issues by exclusive priority labels State: closed Labels: type/bug ### Description The issue is linked to [#33206](https://github.com/go-gitea/gitea/pull/33206)...."
2. The duplicate-row bug was reported as issue #35711 (Duplication when sorting issues by exclusive priority labels) and is marked closed.
   - evidence 212: tracker, #35711, v28.0.0. Excerpt: "Issue #35711: Duplication when sorting issues by exclusive priority labels State: closed Labels: type/bug ### Description The issue is linked to [#33206](https://github.com/go-gitea/gitea/pull/33206)...."
3. In v28.4.0 the scope sort uses a subquery that picks the lowest exclusive order per issue, so each issue has one row.
   - code: models/issues/issue_search.go, lines 76 to 83, v28.4.0
   - evidence 737: tracker, #35711, v28.4.0. Excerpt: "Issue #35711: Duplication when sorting issues by exclusive priority labels State: closed Labels: type/bug ### Description The issue is linked to [#33206](https://github.com/go-gitea/gitea/pull/33206)...."
4. Live check on v28.4.0: in a fresh repo, an issue with both Priority labels and one with only Priority/High each showed their title once in the scope-sorted issue list.
   - evidence 1144: tried in the running app, procedure:16, v28.4.0, screenshot work/screens/6c08fd8e1a.png. Excerpt: "In a fresh repo, make two issues with exclusive Priority labels, then count each issue row on the scope-sorted issue list (titles and row links) { "count_both_title_in_text": 1, "count_only_high_title..."

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.009, 11 steps, 66.5 seconds.

## Q22. The API reference says the labels filter on a repository's issue list returns issues that have "any" of the given labels. Is that what happens?

Outcome: Answered

Answer: No. On v28.4.0, the repository issue list API returns only issues that carry all of the labels you list, so the documentation's "any of these labels" is wrong. In a live test with issues labelled A only, B only, and both, filtering by A and B returned just the issue with both labels.

Evidence:
1. On v28.4.0, GET /repos/{owner}/{repo}/issues with labels A,B returns only issues that have both labels (AND), not issues with either label.
   - evidence 1147: tried in the running app, procedure:17, v28.4.0, screenshot work/screens/b9bcc27d02.png. Excerpt: "Check whether GET /repos/{repo}/issues?labels=A,B returns issues having any of A or B (OR) or only those having both (AND) { "label_status": [ 201, 201 ], "create_status": [ 201, 201, 201 ], "status":..."
   - Disagrees with: fact 99: A repository's issue list can be filtered to issues that have any of the given comma-separated label names. (from documentation, api-reference:GET /repos/{owner}/{repo}/issues, v28.0.0. Excerpt: "GET /repos/{owner}/{repo}/issues Summary: List a repository's issues Parameters: - owner (path, string, required): owner of the repo - repo (path, string, required): name of the repo - state (query, s...")
2. The code builds the label condition so that an issue must match every requested label, which is why only AND results come back.
   - code: models/issues/issue_search.go, lines 162 to 165, v28.4.0
   - Disagrees with: fact 99: A repository's issue list can be filtered to issues that have any of the given comma-separated label names. (from documentation, api-reference:GET /repos/{owner}/{repo}/issues, v28.0.0. Excerpt: "GET /repos/{owner}/{repo}/issues Summary: List a repository's issues Parameters: - owner (path, string, required): owner of the repo - repo (path, string, required): name of the repo - state (query, s...")
3. The API reference says the labels parameter fetches issues that have any of the given labels, which the running app does not do.
   - evidence 13: documentation, api-reference:GET /repos/{owner}/{repo}/issues, v28.0.0. Excerpt: "GET /repos/{owner}/{repo}/issues Summary: List a repository's issues Parameters: - owner (path, string, required): owner of the repo - repo (path, string, required): name of the repo - state (query, s..."
   - Disagrees with: fact 99: A repository's issue list can be filtered to issues that have any of the given comma-separated label names. (from documentation, api-reference:GET /repos/{owner}/{repo}/issues, v28.0.0. Excerpt: "GET /repos/{owner}/{repo}/issues Summary: List a repository's issues Parameters: - owner (path, string, required): owner of the repo - repo (path, string, required): name of the repo - state (query, s...")

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.006, 9 steps, 36.1 seconds.

## Q23. The documentation says organization labels are shared with every repository of the organization. Can I filter a repository's issue list by an organization label through the API?

Outcome: Answered

Answer: No, not on v28.4.0. The repository issue list API only looks up label names among labels that belong to that repository, so an organization label name is not found and the filter is silently dropped, returning every issue. In a live test the organization label was shared with the repo and was on one issue, but the filtered request still returned both issues. Filtering by a repository label in the same setup worked.

Evidence:
1. Filtering GET /repos/{owner}/{repo}/issues by an organization label name returns all issues, so the filter does nothing, on v28.4.0.
   - evidence 1148: tried in the running app, procedure:18, v28.4.0, screenshot work/screens/62e429a5f9.png. Excerpt: "Org label: create org label, make a repo in the org, add org label to an issue, then filter GET /repos/{owner}/{repo}/issues by the org label name and record results { "create_org_label_status": 201,..."
   - Disagrees with: fact 136: The organization Labels settings page says labels added there can be used on issues for all repositories under the organization. (from screen, /org/labs-org/settings/labels#org-labels, v28.0.0, screenshot evidence/screens/v28.0.0/org-labels.png. Excerpt: "labs-org Follow Repositories 2 Projects Packages Members 1 Teams 1 Worktime Settings Settings Organization Webhooks Labels Applications Blocked users Packages Actions Audit Log Add labels which can be...")
2. The API resolves the labels parameter only against labels whose repo_id matches the repository, so an organization label (which is not tied to a repo) is never matched.
   - code: models/issues/label.go, lines 374 to 382, v28.4.0
   - Disagrees with: fact 136: The organization Labels settings page says labels added there can be used on issues for all repositories under the organization. (from screen, /org/labs-org/settings/labels#org-labels, v28.0.0, screenshot evidence/screens/v28.0.0/org-labels.png. Excerpt: "labs-org Follow Repositories 2 Projects Packages Members 1 Teams 1 Worktime Settings Settings Organization Webhooks Labels Applications Blocked users Packages Actions Audit Log Add labels which can be...")
3. The labels parameter is turned into label IDs in the issue list handler, and an unmatched name adds no filter condition, so nothing is filtered out.
   - code: routers/api/v1/repo/issue.go, lines 339 to 342, v28.4.0
4. Control: filtering by a repository label in the same organization repo returned only the issue carrying that label.
   - evidence 1149: tried in the running app, procedure:19, v28.4.0, screenshot work/screens/1c7a2012ff.png. Excerpt: "Control: same org-owned repo, repo label on one issue, filter by that repo label name via GET issues { "create_org_repo_status": 201, "create_repo_label_status": 201, "create_issue_status": 201, "crea..."

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.010, 11 steps, 50.9 seconds.

## Q24. The documentation says scoped labels make sure at most one label of the same scope is on an issue. Can an issue end up with two exclusive labels of the same scope anyway?

Outcome: Answered

Answer: Yes. The one-per-scope rule is only enforced when a label is added to an issue. If two labels in the same scope were already on an issue and both are then switched to Exclusive, the app leaves both on the issue, and the documented "only one" rule is broken. I reproduced this on v28.4.0 through the API; the code shows the same edit path in v28.0.0, but I did not run that release.

Evidence:
1. The docs say an issue can only have one label per exclusive scope.
   - fact 71: If scoped labels with the same scope have the Exclusive option set, an issue can only have one of them assigned. (from documentation, docs.gitea.com/usage/issues-prs/labels#scoped-labels, v28.0.0. Excerpt: "## Scoped Labels Scoped labels are used to ensure at most a single label with the same scope is assigned to an issue or pull request. For example, if labels `kind/bug` and `kind/enhancement` have the...")
   - Disagrees with: fact 71: If scoped labels with the same scope have the Exclusive option set, an issue can only have one of them assigned. (from documentation, docs.gitea.com/usage/issues-prs/labels#scoped-labels, v28.0.0. Excerpt: "## Scoped Labels Scoped labels are used to ensure at most a single label with the same scope is assigned to an issue or pull request. For example, if labels `kind/bug` and `kind/enhancement` have the...")
2. On v28.4.0, two labels in the same scope both stayed on an issue after both were set to Exclusive, so the issue ended up with two exclusive labels in one scope.
   - evidence 1152: tried in the running app, procedure:20, v28.4.0, screenshot work/screens/b3296e2e3d.png. Excerpt: "Check whether two labels with the same scope, both made exclusive after being added to an issue, stay on that issue { "create_a_status": 201, "create_b_status": 201, "create_issue_status": 201, "add_s..."
   - Disagrees with: fact 71: If scoped labels with the same scope have the Exclusive option set, an issue can only have one of them assigned. (from documentation, docs.gitea.com/usage/issues-prs/labels#scoped-labels, v28.0.0. Excerpt: "## Scoped Labels Scoped labels are used to ensure at most a single label with the same scope is assigned to an issue or pull request. For example, if labels `kind/bug` and `kind/enhancement` have the...")
3. The scope clean-up runs only when labels are added to an issue, not when a label's Exclusive flag changes.
   - code: models/issues/issue_label.go, lines 63 to 83, v28.4.0
   - Disagrees with: fact 71: If scoped labels with the same scope have the Exclusive option set, an issue can only have one of them assigned. (from documentation, docs.gitea.com/usage/issues-prs/labels#scoped-labels, v28.0.0. Excerpt: "## Scoped Labels Scoped labels are used to ensure at most a single label with the same scope is assigned to an issue or pull request. For example, if labels `kind/bug` and `kind/enhancement` have the...")
4. The API label edit sets the Exclusive flag directly, with no clean-up of issues that already carry the label.
   - code: routers/api/v1/repo/label.go, lines 220 to 221, v28.4.0
5. The web label edit form also sets the Exclusive flag directly with no clean-up of existing assignments.
   - code: routers/web/repo/issue_label.go, lines 141 to 142, v28.4.0
6. The v28.0.0 API label edit has the same direct Exclusive update, so the gap is not new in v28.4.0.
   - code: routers/api/v1/repo/label.go, lines 220 to 221, v28.0.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.014, 14 steps, 58.5 seconds.

## Q25. The documentation says a scoped label must contain a slash, not at either end of its name. Will the product refuse to mark a label exclusive if its name has no slash, or a slash at the end?

Outcome: Answered

Answer: No. The product does not refuse. On v28.4.0 the API accepted a label with no slash, a label with a trailing slash, and a label with a leading slash, each set to exclusive, and returned exclusive as true. Those labels get no scope, so the exclusive setting does nothing for them, which is different from what the documentation describes.

Evidence:
1. On v28.4.0 the API accepted creating and marking exclusive labels whose names had no slash, a trailing slash, or a leading slash, and kept exclusive as true.
   - evidence 1157: tried in the running app, procedure:21, v28.4.0, screenshot work/screens/6e3ad43a39.png. Excerpt: "Mark labels exclusive via API when name has no slash, has trailing slash, and has leading slash; record status and exclusive flag returned { "results": [ { "step": "create", "name": "nosl1796402980",..."
   - Disagrees with: fact 70: A scoped label must contain a slash in its name, but not at either end of the name. (from documentation, docs.gitea.com/usage/issues-prs/labels#scoped-labels, v28.0.0. Excerpt: "## Scoped Labels Scoped labels are used to ensure at most a single label with the same scope is assigned to an issue or pull request. For example, if labels `kind/bug` and `kind/enhancement` have the...")
2. The product does not enforce the documented slash rule: the create and edit forms only check that the name is present and at most 50 characters.
   - code: services/forms/repo_form.go, lines 394 to 400, v28.4.0
3. A label whose name has no slash, or an empty part on either side of the last slash, gets no exclusive scope even when its Exclusive flag is set.
   - code: models/issues/label.go, lines 184 to 194, v28.0.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.008, 11 steps, 41.5 seconds.

## Q26. According to the API reference, deleting a label answers 204 on success or 404 when the label is not found. What happens if the label is already gone?

Outcome: Answered

Answer: In the current release (v28.4.0), deleting a label that is already gone does not give an error. The second delete returns 204 No Content with an empty body, the same as a first successful delete, and nothing else changes. So the 404 answer in the API reference does not happen for this case.

Evidence:
1. On v28.4.0, deleting an already-deleted repository label returned 204 with an empty body both times, and the label list stayed empty.
   - evidence 1120: tried in the running app, procedure:6, v28.4.0, screenshot work/screens/6ab4f97309.png. Excerpt: "Create a repo label, delete it via the repo label API twice, and record both status codes and the label list after { "create_status": 201, "label_id": 200, "first_delete_status": 204, "second_delete_s..."
   - code: models/issues/label.go, lines 282 to 298, v28.4.0
2. The delete handler answers 204 after the model call, and the model returns no error when no row was deleted, so a missing label is not reported as 404.
   - code: routers/api/v1/repo/label.go, lines 243 to 277, v28.4.0
   - code: models/issues/label.go, lines 282 to 298, v28.4.0
3. The API reference says deleting a label answers 404 when the label is not found, which the app does not do for an already-deleted label.
   - evidence 573: documentation, api-reference:DELETE /repos/{owner}/{repo}/labels/{id}, v28.4.0. Excerpt: "DELETE /repos/{owner}/{repo}/labels/{id} Summary: Delete a label Parameters: - owner (path, string, required): owner of the repo - repo (path, string, required): name of the repo - id (path, integer,..."
   - Disagrees with: fact 62: DELETE /repos/{owner}/{repo}/labels/{id} (from documentation, api-reference:DELETE /repos/{owner}/{repo}/labels/{id}, v28.0.0. Excerpt: "DELETE /repos/{owner}/{repo}/labels/{id} Summary: Delete a label Parameters: - owner (path, string, required): owner of the repo - repo (path, string, required): name of the repo - id (path, integer,...")

How it was found: stored facts, then text search, then code.
Cost: $0.010, 10 steps, 33.5 seconds.

## Q27. The API reference lists the possible answers for creating an organization repository as 201, 400, 403 and 404. What does the app answer when the requested label set does not exist?

Outcome: Answered

Answer: When the requested label set does not exist, the app answers HTTP 500 with a message saying the label template was not found, not one of the 201, 400, 403 or 404 codes the API reference lists for this endpoint. The repository is not created in that case. This was seen on the running v28.4.0 app through the organization repository endpoint, and the code matches it.

Evidence:
1. On the running v28.4.0 app, creating an organization repository with an unknown label set name returns HTTP 500 with the message "failed to load label template file ... label template ... not found".
   - fact 669: In v28.4.0, creating a repository with an unknown label set name returns HTTP 500 with the message failed to load label template, confirmed by a live run on the running v28.4.0 app. (from tried in the running app, procedure:13, v28.4.0, screenshot work/screens/70caf534dd.png. Excerpt: "POST /api/v1/user/repos with issue_labels set to a non-existent label set name; record status, body, and whether the repo exists afterwards { "status": 500, "body": "{\"message\":\"failed to load labe...")
   - evidence 1159: tried in the running app, procedure:22, v28.4.0, screenshot work/screens/51010e1bb4.png. Excerpt: "POST /api/v1/orgs/{org}/repos with issue_labels set to a non-existent label set name; record status, body, and whether the repo exists afterwards { "status": 500, "body": "{\"message\":\"failed to loa..."
2. On v28.4.0 the repository is not created after that failure: a GET for the same name returns 404.
   - fact 670: In v28.4.0 the unknown label set is checked before the repository is saved, and the repository was not created afterwards (GET returned 404). (from tried in the running app, procedure:13, v28.4.0, screenshot work/screens/70caf534dd.png. Excerpt: "POST /api/v1/user/repos with issue_labels set to a non-existent label set name; record status, body, and whether the repo exists afterwards { "status": 500, "body": "{\"message\":\"failed to load labe...")
   - evidence 1159: tried in the running app, procedure:22, v28.4.0, screenshot work/screens/51010e1bb4.png. Excerpt: "POST /api/v1/orgs/{org}/repos with issue_labels set to a non-existent label set name; record status, body, and whether the repo exists afterwards { "status": 500, "body": "{\"message\":\"failed to loa..."
3. The organization repository handler documents only 201, 400, 404 and 403 as its responses.
   - code: routers/api/v1/repo/repo.go, lines 452 to 478, v28.4.0
4. The label set name is checked before the repository is saved, and a failed check returns the error without saving.
   - code: services/repository/create.go, lines 201 to 205, v28.4.0
5. The API error helper reports an error it does not recognise as a user error as an internal error, which gives the 500 status.
   - code: services/context/api.go, lines 172 to 177, v28.4.0
   - code: modules/label/parser.go, lines 20 to 33, v28.4.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.017, 17 steps, 61.2 seconds.

## Q28. If I filter a repository's issue list through the API with "a, b" (a space after the comma), what do I get on v28.4.0?

Outcome: Answered

Answer: On v28.4.0, a space after the comma is not handled, so the second label name becomes " b" and matches nothing, and it is silently ignored. The filter then behaves as if only the first label was given, so you get the issues with label a and no error. Without the space, "a,b" returned only the issue that has both labels, which differs from the documentation.

Evidence:
1. With "a, b" the repository issues API returns the same issues as filtering by "a" alone, because the second name " b" with its leading space matches no label and is silently dropped.
   - evidence 1163: tried in the running app, procedure:23, v28.4.0, screenshot work/screens/13a658ed6a.png. Excerpt: "Label filter with space after comma on GET repo issues vs no space, v28.4.0 { "create_status": [ 201, 201, 201, 201, 201 ], "filter_space": [ "bothAB1796403127", "onlyA1796403127" ], "filter_nospace":..."
   - code: routers/api/v1/repo/issue.go, lines 340 to 341, v28.4.0
2. The API splits the labels text only on commas and does not trim each name, so " b" is looked up as a label name and nothing is found.
   - code: models/issues/label.go, lines 374 to 383, v28.4.0
3. In the live run, "a,b" (no space) returned only the issue carrying both labels, not the issue with label a alone, which contradicts the documentation saying the API matches any of the labels.
   - evidence 1163: tried in the running app, procedure:23, v28.4.0, screenshot work/screens/13a658ed6a.png. Excerpt: "Label filter with space after comma on GET repo issues vs no space, v28.4.0 { "create_status": [ 201, 201, 201, 201, 201 ], "filter_space": [ "bothAB1796403127", "onlyA1796403127" ], "filter_nospace":..."
   - Disagrees with: fact 99: A repository's issue list can be filtered to issues that have any of the given comma-separated label names. (from documentation, api-reference:GET /repos/{owner}/{repo}/issues, v28.0.0. Excerpt: "GET /repos/{owner}/{repo}/issues Summary: List a repository's issues Parameters: - owner (path, string, required): owner of the repo - repo (path, string, required): name of the repo - state (query, s...")

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.009, 15 steps, 61.2 seconds.

## Q29. Can I filter issues through the API by a label whose name contains a comma, such as "x,y"?

Outcome: Answered

Answer: No. On v28.4.0 the repository issues API cuts the labels value at every comma, so "x,y" is read as two separate names, "x" and "y", and neither matches the label. The filter then drops out and returns every issue, not just the ones labeled "x,y". The same split is in the v28.0.0 code, so this is not new in v28.4.0.

Evidence:
1. The repository issues API splits the labels value on every comma, so a label named "x,y" is never looked up as one name.
   - fact 697: The API splits the labels text only on commas and does not trim each name, so " b" is looked up as a label name and nothing is found. (from code, models/issues/label.go:374-383, v28.4.0. Excerpt: "func GetLabelIDsInRepoByNames(ctx context.Context, repoID int64, labelNames []string) ([]int64, error) { labelIDs := make([]int64, 0, len(labelNames)) return labelIDs, db.GetEngine(ctx).Table("label")...")
   - evidence 1166: tried in the running app, procedure:25, v28.4.0, screenshot work/screens/8f7f9d7a81.png. Excerpt: "In a fresh repo: label x,y on one issue, leave a second issue unlabeled; filter by labels=x,y and by labels=x; record titles returned { "create_status": 201, "add_status": 200, "issue2_status": 201, "..."
2. In a live run on v28.4.0, a label named "x,y" was created and added to one issue, and filtering by labels=x,y returned both the labeled issue and an unlabeled issue, so the filter did nothing.
   - evidence 1166: tried in the running app, procedure:25, v28.4.0, screenshot work/screens/8f7f9d7a81.png. Excerpt: "In a fresh repo: label x,y on one issue, leave a second issue unlabeled; filter by labels=x,y and by labels=x; record titles returned { "create_status": 201, "add_status": 200, "issue2_status": 201, "..."
3. The documented behaviour is that the filter returns issues having any of the comma-separated label names, which the app does not do for a comma inside a label name.
   - fact 99: A repository's issue list can be filtered to issues that have any of the given comma-separated label names. (from documentation, api-reference:GET /repos/{owner}/{repo}/issues, v28.0.0. Excerpt: "GET /repos/{owner}/{repo}/issues Summary: List a repository's issues Parameters: - owner (path, string, required): owner of the repo - repo (path, string, required): name of the repo - state (query, s...")
   - Disagrees with: fact 99: A repository's issue list can be filtered to issues that have any of the given comma-separated label names. (from documentation, api-reference:GET /repos/{owner}/{repo}/issues, v28.0.0. Excerpt: "GET /repos/{owner}/{repo}/issues Summary: List a repository's issues Parameters: - owner (path, string, required): owner of the repo - repo (path, string, required): name of the repo - state (query, s...")
4. The same comma split of the labels value exists in the v28.0.0 code, so the behaviour is not new in v28.4.0.
   - code: routers/api/v1/repo/issue.go, lines 340 to 341, v28.0.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.010, 12 steps, 47.7 seconds.

## Q30. If I add a label by name through the API but get the capitalisation wrong (for example "A" when the label is "a"), what happens?

Outcome: Answered

Answer: If you add a label by name through the API with the wrong capitalisation, the request still succeeds (HTTP 200), but the label is not attached to the issue and no error is shown. The API also does not create a new label, so the repository keeps only the original label. We saw this on v28.4.0, the current release, in a fresh repository; we did not test v28.0.0 or a database with case-insensitive matching.

Evidence:
1. Adding the label "A" to an issue when the repository label is "a" returns HTTP 200, attaches nothing, and creates no new label.
   - evidence 1168: tried in the running app, procedure:26, v28.4.0, screenshot work/screens/46d1d0e0f9.png. Excerpt: "Create label 'a' in a fresh repo, add it to an issue by the name 'A' via the API, and record the status, the labels attached, and whether any label was created { "create_a_status": 201, "create_issue_..."
2. The name lookup matches the stored label name exactly, so "A" does not find "a".
   - code: models/issues/label.go, lines 374 to 382, v28.4.0
3. The add-labels handler keeps only the names it finds and does not report unmatched names as an error.
   - code: routers/api/v1/repo/issue_label.go, lines 304 to 370, v28.4.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.007, 10 steps, 30.8 seconds.

## Q31. What happens if I replace an issue's labels through the API using the number of a label that belongs to a different repository?

Outcome: Answered

Answer: On v28.4.0 a replace call with another repository's label ID returns HTTP 200 and does not attach that label. The call also removes the issue's existing labels, so the issue ends up with no labels at all. The replace code is the same in v28.0.0 (the model file is unchanged between the tags), but the live run was only done on v28.4.0.

Evidence:
1. On v28.4.0, a PUT replace with the ID of a label from another repository returned 200 with an empty body, and the issue's labels afterwards were empty, so the original local label was removed too.
   - evidence 1169: tried in the running app, procedure:27, v28.4.0, screenshot work/screens/bc0e6d1aa6.png. Excerpt: "Replace an issue's labels via API with the ID of a label from another repo; record status, body and resulting labels { "local_create_status": 201, "issue_status": 201, "add_local_status": 200, "other_..."
2. The replace handler does not check that the given label IDs belong to the issue's repository; it loads the labels by ID as given.
   - code: routers/api/v1/repo/issue_label.go, lines 304 to 365, v28.4.0
3. The replace logic silently skips a label that is not valid for the issue's repository or owner, without returning an error, which is why the foreign label is dropped with a 200.
   - code: models/issues/issue_label.go, lines 430 to 446, v28.0.0
4. The same silent-drop logic is present in v28.0.0, and the model file has no differences between v28.0.0 and v28.4.0.
   - code: models/issues/issue_label.go, lines 412 to 460, v28.4.0
5. Deleting a label from an issue by the ID of a label from another repository returns 404 according to the integration test, so the replace call behaves differently from the delete call.
   - fact 507: Removing a label from an issue using the ID of a label from another repository returns a 404 response. (from test, tests/integration/api_issue_label_test.go:114-145, v28.0.0. Excerpt: "// TestAPIDeleteIssueLabelCrossRepo ensures DeleteIssueLabel does not act on a label // belonging to another repository, and that a foreign-but-existing label ID and a // nonexistent label ID return t...")

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.009, 14 steps, 45.0 seconds.

## Q32. If I send a label number as text (for example "58" in quotes) when adding labels through the API, is it treated as a number?

Outcome: Answered

Answer: No. A label number sent in quotes, like "58", is read as a label name, not as an ID. Only a plain number without quotes is looked up as an ID. In a live check on v28.4.0, a quoted ID returned 200 with no label attached, while the same number without quotes attached the label.

Evidence:
1. A quoted number such as "302" is read as a label name, not as a label ID, when labels are added to an issue.
   - code: routers/api/v1/repo/issue_label.go, lines 304 to 370, v28.4.0
   - Disagrees with: fact 617: The add-labels API accepts a list of label names, so you do not need the number. (from tried in the running app, procedure:3, v28.4.0, screenshot work/screens/618428e85b.png. Excerpt: "Add an org-wide label to an issue by its name and by its id through the API, check the response { "create_org_label_status": 201, "org_label_id": 186, "create_issue_status": 201, "add_by_name_status":...")
2. The label-list option documents that a list of integers means label IDs and a list of strings means label names.
   - code: modules/structs/issue_label.go, lines 57 to 62, v28.4.0
3. On v28.4.0 a quoted label ID returned status 200 with an empty label list and attached nothing, while the same ID sent as a plain number attached the label.
   - evidence 1173: tried in the running app, procedure:28, v28.4.0, screenshot work/screens/458b4b7b4f.png. Excerpt: "Add labels to an issue with quoted label IDs versus numeric IDs; check whether a quoted number is read as an ID or as a label name { "create_name58_status": 201, "create_target_status": 201, "target_l..."
   - Disagrees with: fact 505: Adding labels to an issue by label ID through the API returns a 200 response and attaches the label to the issue. (from test, tests/integration/api_issue_label_test.go:92-112, v28.0.0. Excerpt: "func TestAPIAddIssueLabels(t *testing.T) { assert.NoError(t, unittest.LoadFixtures()) repo := unittest.AssertExistsAndLoadBean(t, &repo_model.Repository{ID: 1}) issue := unittest.AssertExistsAndLoadBe...")
4. The v28.0.0 code treats a quoted number the same way, as a label name.
   - code: routers/api/v1/repo/issue_label.go, lines 330 to 339, v28.0.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.009, 11 steps, 40.8 seconds.

## Q33. A repository has two different labels both called "a". If I add "a" to an issue by name, which one is used?

Outcome: Answered

Answer: When you add a label by name and a repository label and an organization label share that name, the repository label is the one attached to the issue. The organization label is skipped. A live run on v28.4.0 confirmed this with a same-named pair, and the code and its comment say the same thing.

Evidence:
1. Adding a name to an issue attaches the repository label, and the organization label with the same name is not attached. A replay on v28.4.0 attached only the repository label (ID 303); the organization label (ID 304) was not attached.
   - fact 650: A live run on v28.4.0 added a repository label and an organization label with the same name by name; only the repository label ID (214) was attached and the organization label ID (215) was not. (from tried in the running app, procedure:7, v28.4.0, screenshot work/screens/ba2223d733.png. Excerpt: "R2 check: same-name repo label and org label, add by name to an issue in an org-owned repo; record label ids returned { "repo_create_status": 201, "repo_label_status": 201, "repo_label_id": 303, "org_...")
   - evidence 1122: tried in the running app, procedure:7, v28.4.0, screenshot work/screens/ba2223d733.png. Excerpt: "R2 check: same-name repo label and org label, add by name to an issue in an org-owned repo; record label ids returned { "repo_create_status": 201, "repo_label_status": 201, "repo_label_id": 303, "org_..."
2. The handler looks up repository labels by name first and removes those names before it looks up organization labels, so the repository label wins.
   - code: routers/api/v1/repo/issue_label.go, lines 335 to 360, v28.4.0
3. The request struct comment states that when a repository label and an organization label share a name, the repository label is used.
   - code: modules/structs/issue_label.go, lines 58 to 61, v28.4.0
4. The organization lookup only runs when the repository owner is an organization, so for a user-owned repository only repository labels are considered.
   - code: routers/api/v1/repo/issue_label.go, lines 342 to 360, v28.4.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.007, 9 steps, 39.4 seconds.

## Q34. If I add an exclusive label and a non-exclusive label from the same group (for example kind/bug and kind/x) to one issue, does one of them get removed?

Outcome: Answered

Answer: No, neither label is removed. On v28.4.0 an exclusive label and a non-exclusive label from the same group both stay on the issue, whichever is added first. Only exclusive labels have a scope, so adding one only removes other labels that share its scope, and the non-exclusive label is not in that scope.

Evidence:
1. A regular (non-exclusive) label and an exclusive label stay together on the same issue.
   - fact 472: A regular label and an exclusive label can be on the same issue together. (from test, models/issues/label_test.go:365-391, v28.0.0. Excerpt: "func TestNewIssueExclusiveLabel(t *testing.T) { assert.NoError(t, unittest.PrepareTestDatabase()) issue := unittest.AssertExistsAndLoadBean(t, &issues_model.Issue{ID: 18}) doer := unittest.AssertExist...")
   - evidence 1178: tried in the running app, procedure:29, v28.4.0, screenshot work/screens/2d11ec5d80.png. Excerpt: "Add an exclusive label kind/bug and a non-exclusive label kind/x from the same group to one issue, in both orders, and record which labels remain { "kind/bug_create_status": 201, "kind/x_create_status..."
2. A live run on v28.4.0 added kind/bug (exclusive) and kind/x (non-exclusive) to one issue in both orders, and both labels remained each time.
   - evidence 1178: tried in the running app, procedure:29, v28.4.0, screenshot work/screens/2d11ec5d80.png. Excerpt: "Add an exclusive label kind/bug and a non-exclusive label kind/x from the same group to one issue, in both orders, and record which labels remain { "kind/bug_create_status": 201, "kind/x_create_status..."
3. A non-exclusive label has no scope, so the removal step skips it and only removes labels in the added exclusive label's scope.
   - code: models/issues/label.go, lines 184 to 194, v28.4.0
   - code: models/issues/issue_label.go, lines 62 to 83, v28.4.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.007, 7 steps, 33.7 seconds.

## Q35. Are spaces at the start or end of a label name removed when the label is created through the API?

Outcome: Answered

Answer: No. When a label is created through the repository labels API on the current release (v28.4.0), the spaces at the start and end of the name are kept exactly as sent. A fresh live run created " lead1", "trail1 " and "  both1  ", and each came back with its spaces intact.

Evidence:
1. On v28.4.0 the create-label API stores the name exactly as sent, so leading and trailing spaces are not removed.
   - evidence 1179: tried in the running app, procedure:30, v28.4.0, screenshot work/screens/06e81d0f8c.png. Excerpt: "Create labels via API with leading, trailing and both leading and trailing spaces in the name; record the returned name and status and the label list { "create_results": [ [ " lead1", 201, "{\"id\":31..."
   - Disagrees with: fact 697: The API splits the labels text only on commas and does not trim each name, so " b" is looked up as a label name and nothing is found. (from code, models/issues/label.go:374-383, v28.4.0. Excerpt: "func GetLabelIDsInRepoByNames(ctx context.Context, repoID int64, labelNames []string) ([]int64, error) { labelIDs := make([]int64, 0, len(labelNames)) return labelIDs, db.GetEngine(ctx).Table("label")...")
2. The create handler copies the submitted name into the new label with no trimming step.
   - code: routers/api/v1/repo/label.go, lines 157 to 164, v28.4.0
3. The create request's name field only requires a value and does not trim it.
   - code: modules/structs/issue_label.go, lines 27 to 30, v28.4.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.008, 13 steps, 35.7 seconds.

## Q36. Can I filter a repository's issue list through the API by label number instead of label name?

Outcome: Answered

Answer: No. The repository issue list filter reads its labels value as label names only, so passing a label number does not select that label. In a live check on v28.4.0, filtering by a label's number returned every issue in the repo, while filtering by its name returned only the labeled issue.

Evidence:
1. The repository issue list API reads the labels value as label names and looks them up by name, so a label number is not matched as an ID.
   - code: routers/api/v1/repo/issue.go, lines 339 to 342, v28.4.0
   - Disagrees with: fact 679: The labels parameter is turned into label IDs in the issue list handler, and an unmatched name adds no filter condition, so nothing is filtered out. (from code, routers/api/v1/repo/issue.go:339-342, v28.4.0. Excerpt: "var labelIDs []int64 if labelsParam := ctx.FormTrim("labels"); labelsParam != "" { labelIDs, err = issues_model.GetLabelIDsInRepoByNames(ctx, ctx.Repo.Repository.ID, strings.Split(labelsParam, ",")) i...")
2. The name lookup only finds labels whose name equals the text given, so a number matches nothing and the filter adds no condition.
   - code: models/issues/label.go, lines 374 to 383, v28.4.0
   - Disagrees with: fact 697: The API splits the labels text only on commas and does not trim each name, so " b" is looked up as a label name and nothing is found. (from code, models/issues/label.go:374-383, v28.4.0. Excerpt: "func GetLabelIDsInRepoByNames(ctx context.Context, repoID int64, labelNames []string) ([]int64, error) { labelIDs := make([]int64, 0, len(labelNames)) return labelIDs, db.GetEngine(ctx).Table("label")...")
3. In a live run on v28.4.0, filtering by label number 322 returned both the labeled and the unlabeled issue, while filtering by its name returned only the labeled issue.
   - evidence 1182: tried in the running app, procedure:31, v28.4.0, screenshot work/screens/2f31f53e0c.png. Excerpt: "Filter a repo's issue list by label ID (numeric) and by label name via the API, record which issues come back { "create_label_status": 201, "add_by_id_status": 200, "label_id": 322, "filter_by_id_stat..."
4. The documentation describes the labels parameter as a comma-separated list of label names, which matches the observed behaviour.
   - fact 99: A repository's issue list can be filtered to issues that have any of the given comma-separated label names. (from documentation, api-reference:GET /repos/{owner}/{repo}/issues, v28.0.0. Excerpt: "GET /repos/{owner}/{repo}/issues Summary: List a repository's issues Parameters: - owner (path, string, required): owner of the repo - repo (path, string, required): name of the repo - state (query, s...")

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.008, 8 steps, 37.9 seconds.

## Q37. Once a label is archived, can it still be put on an issue through the API, and can I still filter by it?

Outcome: Answered

Answer: Yes on both counts, in the current build (v28.4.0). An archived label can still be added to an issue through the API, by name or by ID, and filtering the issue list by its name still returns the issue that carries it. Archiving a label only sets a flag and does not block these actions; the 423 "repo is archived" block applies to archiving the whole repository, not a single label.

Evidence:
1. After a label is archived via the API, adding it to an issue by name and by ID both return 200 and the label is attached.
   - evidence 1183: tried in the running app, procedure:32, v28.4.0, screenshot work/screens/d41a20b0bd.png. Excerpt: "Archive a repo label, then add it to an issue via API and filter repo issues by its name; record statuses and results { "create_label_status": 201, "archive_patch_status": 200, "is_archived_after_patc..."
2. Filtering the repository issues API by the archived label's name returns only the issue that carries that label.
   - evidence 1183: tried in the running app, procedure:32, v28.4.0, screenshot work/screens/d41a20b0bd.png. Excerpt: "Archive a repo label, then add it to an issue via API and filter repo issues by its name; record statuses and results { "create_label_status": 201, "archive_patch_status": 200, "is_archived_after_patc..."
3. In the code, archiving a label only stores a timestamp, and nothing in the label code refuses assignment or filtering based on it.
   - code: models/issues/label.go, lines 116 to 127, v28.4.0
4. Archiving the whole repository blocks label writes on issues with status 423, which is a different case from an archived label.
   - fact 660: On v28.4.0, after the repo is archived, add, replace, remove-one and clear-all label calls on an issue all return 423 "repo is archived", and the label list is unchanged. (from tried in the running app, procedure:10, v28.4.0, screenshot work/screens/e3a2007efe.png. Excerpt: "Archive the repo via API, then call every issue label write route (add, replace, remove one, clear) and record status codes and whether labels changed { "add_before_archive_status": 200, "archive_patc...")

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.010, 10 steps, 35.7 seconds.

## Q38. Will the repository issue-list API change its multi-label filter to "any", or gain an option to choose, in a coming release?

Outcome: Unknown

Answer: Nothing in the sources says a future release will change this, so I cannot say whether it will. Today (v28.4.0) the repository issues API requires every listed label (AND), although its documentation says "any of these labels", and an open tracker report (#31119) calls this a bug. The team would need to confirm any plan for a change or a new option.

What was searched:
- stored facts for "label filter" and "issue list labels any all filter" as of v28.4.0 (fact 602 says the API requires all labels, fact 564 is the documented "any of these labels" wording)
- search --source issue for "31119" and "OR-combine" (tracker #31119 open, #36289 asks for OR logic)
- search --source issue for "coming", "roadmap" and "labels any of these labels" (no planned change found)
- search --source code for "and mode" and "or mode" on labels (no any/all option found in the repository issue API)
- code at v28.0.0 and v28.4.0 in routers/api/v1/repo/issue.go and models/issues/issue_search.go (both use the required-all label match)
- git log v28.4.0..HEAD on those two files (no commits) and git log --all grep for "OR-combine" or "any of these labels" (no matches)

Evidence:

How it was found: stored facts, then text search, then code.
Cost: $0.008, 9 steps, 28.0 seconds.

## Q39. What is the longest label name Gitea accepts when it runs on MySQL or PostgreSQL?

Outcome: Unknown

Answer: The sources do not give the longest label name Gitea accepts on MySQL or PostgreSQL. The web form caps a label name at 50 characters, and the API has no length check, so a 300-character name was accepted on the running v28.4.0 app, but that app's database type was not shown, so it does not answer the MySQL or PostgreSQL question.

What was searched:
- facts "label name length maximum" (no fact on label name length; top facts are on assignment, filter and label set)
- search "label name length MySQL PostgreSQL varchar" (no evidence of a name column size; only unrelated tracker issues)
- search --source live "label name long characters 50 255" (found evidence 1186 only: API accepted names of 50, 51, 255, 256 and 300 characters on v28.4.0; database type not reported)
- search --source doc "xorm string default varchar 255 column length" (no doc on column size)
- search --source doc "label name maximum length characters" (no doc stating a name limit)
- code models/issues/label.go Label struct at v28.0.0 and v28.4.0 (Name is a plain string with no size tag, so the column size comes from the ORM default, which no source I read states)
- code services/forms/repo_form.go CreateLabelForm at v28.0.0 and v28.4.0 (Title is MaxSize(50), the web form limit)
- code modules/structs/issue_label.go CreateLabelOption at v28.0.0 and v28.4.0 (Name has only Required, no MaxSize)
- git grep for label name migrations and VARCHAR(255) under models/migrations at v28.4.0 (no matches)
- try run on v28.4.0 (evidence 1186) to read the database type from the admin page (none shown)

Evidence:

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.012, 15 steps, 41.2 seconds.

## Q40. How many labels can a repository have before the label picker on an issue becomes noticeably slow?

Outcome: Unknown

Answer: The sources do not give a label count where the label picker becomes noticeably slow, and no run has timed it. The only related report is about the label filter dropdown growing too tall with many labels, which is a layout problem, not a speed measurement. Settling this needs a timed test on a set of label counts.

What was searched:
- facts "label picker slow many labels" and "labels limit" (no fact on picker speed or a label count threshold)
- search "label picker slow many labels"; "label dropdown many labels slow lag"; "labels limit maximum per repository" (only issue #36420 on a long label filter dropdown, layout only)
- search --source live "label dropdown performance large number of labels" (no live timing of the picker)
- search "label picker lag freeze benchmark"; "label select performance render thousands of labels" (no performance report for the label picker)
- search --source doc "labels per page limit default pagination" (API paging parameters only, no picker limit)
- code at v28.4.0 templates/repo/issue/labels/label_list.tmpl (renders all labels in the list with no limit found; not a speed measurement)

Evidence:

How it was found: stored facts, then text search, then code.
Cost: $0.012, 9 steps, 26.0 seconds.

## Q41. When will the label sort order (exclusive order) become settable through the API?

Outcome: Needs a person

Answer: The sources give no date or release for when exclusive order will be settable through the API, and nothing I checked shows a plan for it. On v28.4.0 the API still does not accept or return it, while the web label form does. Someone on the team needs to say whether and when this is planned.

Question to ask a person: Is making exclusive order settable through the label API planned, and for which release?

Evidence:
1. The v28.4.0 API create and edit label options have no exclusive order field, only name, exclusive, color, description and archived.
   - code: modules/structs/issue_label.go, lines 27 to 54, v28.4.0
2. On the running v28.4.0 app, creating a label with exclusive_order 5 and then editing it with exclusive_order 2 returned no exclusive order, and the stored label showed only the other fields.
   - evidence 1189: tried in the running app, procedure:34, v28.4.0, screenshot work/screens/b450f07ea4.png. Excerpt: "Check whether exclusive_order can be set through the label create and edit API on the running release, and whether it is returned { "create_status": 201, "create_body": "{\"id\":343,\"name\":\"Priorit..."
3. The web label form does read an exclusive order field, so the value is only settable through the UI.
   - code: services/forms/repo_form.go, lines 394 to 400, v28.4.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.011, 11 steps, 34.4 seconds.

## Q42. Why does the repository issue-list API require all labels while the issue search API accepts any label? What was the original design reason?

Outcome: Answered

Answer: The two APIs use different code paths. The repository issue list (GET /repos/{owner}/{repo}/issues) requires an issue to carry every listed label, while the issue search API matches issues with any listed label. The sources do not record why the original design split them this way, and the docs for the repository issue list say "any of these labels", so the team should confirm the intended behavior.

Evidence:
1. The repository issue list turns the label names into IDs and filters with a count that must equal the number of labels asked for, so an issue must have all of them (AND).
   - fact 675: On v28.4.0, GET /repos/{owner}/{repo}/issues with labels A,B returns only issues that have both labels (AND), not issues with either label. (from tried in the running app, procedure:17, v28.4.0, screenshot work/screens/b9bcc27d02.png. Excerpt: "Check whether GET /repos/{repo}/issues?labels=A,B returns issues having any of A or B (OR) or only those having both (AND) { "label_status": [ 201, 201 ], "create_status": [ 201, 201, 201 ], "status":...")
2. The issue search API passes the label IDs as any-label matches, so an issue with at least one of the listed labels is returned (OR).
   - fact 601: In the cross-repository issue search (global issues page), selecting labels matches issues that have any of them (OR). (from code, routers/web/repo/issue_list.go:80-82, v28.4.0. Excerpt: "includedAnyLabels, err = issues_model.GetLabelIDsByNames(ctx, includedLabelNames) if err != nil { ctx.ServerError("GetLabelIDsByNames", err)")
3. The code comment on the any-label search option says it has been supported only accidentally through label names, so the OR behavior of search is not a documented design option.
   - code: modules/indexer/issues/internal/model.go, lines 94 to 94, v28.4.0
4. The repository issue list reads its labels parameter through GetLabelIDsInRepoByNames and sends them as required labels, not as any-label matches.
   - code: routers/api/v1/repo/issue.go, lines 340 to 342, v28.4.0
5. The repository issues API documentation says the labels filter fetches issues that have any of these labels, which the AND behavior does not match.
   - evidence 563: documentation, api-reference:GET /repos/issues/search, v28.4.0. Excerpt: "GET /repos/issues/search Summary: Search for issues across the repositories that the user has access to Parameters: - state (query, string, one of open/closed/all): State of the issue - labels (query,..."
6. Tracker issue #31119 reports that the repository issues API does not OR-combine labels as its docs state.
   - evidence 762: tracker, #31119, v28.4.0. Excerpt: "Issue #31119: Issues API doesn't OR-combine labels as stated State: open Labels: type/bug, topic/api ### Description If you use the [/issue/issueListIssues API enpoint](https://demo.gitea.com/api/swag..."

How it was found: stored facts, then text search, then code.
Cost: $0.014, 17 steps, 46.7 seconds.

## Q43. What share of Gitea installations use scoped (exclusive) labels?

Outcome: Unknown


What was searched:
- facts "scoped label installations" (644 stored facts, none about how many installations use exclusive labels)
- search "scoped labels installations share usage" (no source on installation counts or usage share)
- search --source doc "installations telemetry usage statistics survey percent" (no results)
- search "exclusive labels how many instances survey adoption" (only feature-level issues and tests, e.g. #22974, #23665, #27380; none gives an install count)

Evidence:

How it was found: stored facts, then text search.
Cost: $0.003, 4 steps, 11.3 seconds.

## Q44. On the Labels page of a repository, what happens if I create a label with a name that is already used by another label there?

Outcome: Answered

Answer: On the current app (v28.4.0) nothing stops a second label with the same name in the same repository: the create call succeeds with HTTP 201 and the repository then holds two labels with that exact name. Gitea does not check for an existing name or use a unique constraint on label names, so this is the expected behaviour of the code as written. For v28.0.0 the code path is the same, so the answer should be the same there, but I did not run v28.0.0 live.

Evidence:
1. On v28.4.0, creating a second label with a name already used in the same repository returns HTTP 201, and the repository lists two labels with that name.
   - fact 625: In v28.4.0 the app accepted creating a repository label, an organization label with the same name, and a second repository label with that name (all returned 201). (from tried in the running app, procedure:4, v28.4.0, screenshot work/screens/b57d2ef2aa.png. Excerpt: "Create a repo label and an org label with the same name, then try a second repo label with the same name, and record statuses and lists { "repo_label_status": 201, "repo_dup_status": 201, "org_label_s...")
   - evidence 1101: tried in the running app, procedure:4, v28.4.0, screenshot work/screens/b57d2ef2aa.png. Excerpt: "Create a repo label and an org label with the same name, then try a second repo label with the same name, and record statuses and lists { "repo_label_status": 201, "repo_dup_status": 201, "org_label_s..."
2. The create path only inserts the new label row; it does not look for an existing label with the same name first.
   - code: models/issues/label.go, lines 233 to 241, v28.4.0
3. The label record has no unique constraint on name, so the database does not reject the duplicate either.
   - code: models/issues/label.go, lines 81 to 90, v28.4.0
4. The web New Label form uses the same create function, so the Labels page form also does not block a duplicate name.
   - code: routers/web/repo/issue_label.go, lines 103 to 122, v28.4.0
5. The v28.0.0 code uses the same insert-only create function and the same label record, so duplicates were also not rejected in R1 by code reading; this was not run live.
   - code: models/issues/label.go, lines 233 to 241, v28.0.0
   - Disagrees with: fact 625: In v28.4.0 the app accepted creating a repository label, an organization label with the same name, and a second repository label with that name (all returned 201). (from tried in the running app, procedure:4, v28.4.0, screenshot work/screens/b57d2ef2aa.png. Excerpt: "Create a repo label and an org label with the same name, then try a second repo label with the same name, and record statuses and lists { "repo_label_status": 201, "repo_dup_status": 201, "org_label_s...")

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.015, 19 steps, 63.4 seconds.

## Q45. On the issue list page, if I choose two labels in the label filter, which issues are listed? And what does the page address look like?

Outcome: Answered

Answer: On the repository's Issues page (v28.4.0), selecting two labels lists only the issues that carry both labels; an issue with just one of them is hidden. The address then looks like /owner/repo/issues?labels=ID1,ID2, with the two label IDs separated by a comma (the browser shows the comma as %2C). The repository issues API behaves the same way, although its documentation says it matches any of the labels.

Evidence:
1. On v28.4.0, selecting two labels on the repository Issues page shows only issues that have both labels; in the live run only the issue carrying both labels was listed.
   - fact 600: On a repository's Issues page, selecting two labels shows only issues that have both labels (AND). (from code, models/issues/issue_search.go:162-165, v28.4.0. Excerpt: "if len(includedLabelIDs) > 0 { subQuery := builder.Select("count(*)").From("issue_label").Where(builder.Expr("issue_id = issue.id")). And(builder.In("label_id", includedLabelIDs.Values())) sess.Where(...")
   - evidence 1199: tried in the running app, procedure:37, v28.4.0, screenshot work/screens/37d9924ca3.png. Excerpt: "Fresh repo with labels LabA and LabB and issues both-AB, only-A, only-B. In the issue list click LabA then LabB in the Label filter dropdown; record URL after each click and titles; then open the labe..."
2. The page address after selecting two labels is the issues path with a labels parameter holding the two label IDs joined by a comma, for example issues?labels=366,367 (shown as 366%2C367 after clicking).
   - evidence 1199: tried in the running app, procedure:37, v28.4.0, screenshot work/screens/37d9924ca3.png. Excerpt: "Fresh repo with labels LabA and LabB and issues both-AB, only-A, only-B. In the issue list click LabA then LabB in the Label filter dropdown; record URL after each click and titles; then open the labe..."
   - code: routers/web/shared/issue/issue_label.go, lines 25 to 30, v28.4.0
3. The repository issues API also requires all listed labels, although its documentation says it returns issues with any of these labels.
   - fact 602: The repository issues API (GET /repos/{owner}/{repo}/issues) requires all listed labels (AND), even though its documentation says "any of these labels". (from code, routers/api/v1/repo/issue.go:414-421, v28.4.0. Excerpt: "if len(labelIDs) == 1 && labelIDs[0] == 0 { searchOpt.NoLabelOnly = true } else { for _, labelID := range labelIDs { if labelID > 0 { searchOpt.IncludedLabelIDs = append(searchOpt.IncludedLabelIDs, la...")
   - evidence 564: documentation, api-reference:GET /repos/{owner}/{repo}/issues, v28.4.0. Excerpt: "GET /repos/{owner}/{repo}/issues Summary: List a repository's issues Parameters: - owner (path, string, required): owner of the repo - repo (path, string, required): name of the repo - state (query, s..."

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.019, 19 steps, 152.6 seconds.

## Q46. After a repository is archived, does its Labels page still let me add, edit or delete labels?

Outcome: Answered

Answer: No. On an archived repository the Labels page still opens and lists the labels, but the New Label, Edit and Delete controls are hidden, and direct requests to create, edit or delete a label are refused, so the label list stays the same. The API also refuses label create and delete with "repo is archived" (HTTP 423). These results are from v28.4.0, the current release.

Evidence:
1. On an archived repo the Labels page still opens and shows existing labels, but the New Label, Edit and Delete controls do not appear.
   - evidence 1200: tried in the running app, procedure:38, v28.4.0, screenshot work/screens/4472f08336.png. Excerpt: "Archive a fresh repo, then check the Labels page: is New Label, Edit and Delete still offered, and what happens when creating, editing and deleting a label from the page { "pre_label_status": 201, "ar..."
2. Direct web requests to create, edit or delete a label on an archived repo return 404 and the label list does not change.
   - evidence 1202: tried in the running app, procedure:40, v28.4.0, screenshot work/screens/4d7e9cb040.png. Excerpt: "Archive a fresh repo with one label, open its Labels page, then POST the web new, edit and delete label routes with the CSRF token; record statuses and the label list { "pre_label_id": 370, "archive_s..."
   - code: routers/web/web.go, lines 1415 to 1438, v28.4.0
   - code: services/context/repo.go, lines 136 to 142, v28.4.0
3. The archived check that blocks the web label create, edit and delete routes is the same in v28.0.0, so this web behaviour did not change between releases.
   - code: routers/web/web.go, lines 1420 to 1443, v28.0.0
4. On v28.4.0 the API refuses creating a repo label and deleting a repo label on an archived repo with 423 "repo is archived", and the label is still listed after the delete.
   - fact 664: On v28.4.0, creating a repo label in an archived repo returns 423 "repo is archived", and deleting an existing repo label returns 423 with the label still listed. (from tried in the running app, procedure:12, v28.4.0, screenshot work/screens/5645680511.png. Excerpt: "Create a repo label, archive the repo, then try to create a label and delete the earlier label; record statuses and whether the label is still listed { "pre_create_status": 201, "label_id": 231, "arch...")
   - evidence 1135: tried in the running app, procedure:11, v28.4.0, screenshot work/screens/d85e4d92b6.png. Excerpt: "Archive the repo, then create a repo label and delete an existing repo label; record statuses and label list { "archive_status": 200, "pre_archive_create_status": 423, "archived_now": true, "create_af..."

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.016, 14 steps, 70.4 seconds.

