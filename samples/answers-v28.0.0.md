# Answers from the product brain, release v28.0.0

## Q01. If I filter issues by two labels, do I get issues that have both labels or issues that have either one? Does it depend on where I filter?

Outcome: Answered

Answer: It depends on where you filter. On the repository issue list and the per-repository issues API, two labels mean an issue must carry both. The global issue search API returns issues that have either label. I confirmed this on the running app (v28.0.0) with the same three issues: the issue list showed only the issue with both labels, and the global search returned all three.

Evidence:
1. On the repository issue list (web) and the per-repository issues API, selecting two labels shows only issues that have both. A live run on v28.0.0 returned only the issue carrying both labels.
   - evidence 552: tried in the running app, procedure:1, v28.0.0, screenshot work/screens/b2071ed902.png. Excerpt: "Create two labels and three issues (alpha only, beta only, both). Compare results of per-repo issue list and global search with two labels, and the web label filter with two label IDs. { "label_ids":..."
   - evidence 4: documentation, docs.gitea.com/usage/issues-prs/labels#filtering-by-label, v28.0.0. Excerpt: "## Filtering by Label Issue and pull request lists can be filtered by label. Selecting multiple labels shows issues and pull requests that have all selected labels assigned. By holding alt to click th..."
2. The documentation for filtering by label says selecting multiple labels shows issues that have all selected labels, which matches the web issue list.
   - evidence 4: documentation, docs.gitea.com/usage/issues-prs/labels#filtering-by-label, v28.0.0. Excerpt: "## Filtering by Label Issue and pull request lists can be filtered by label. Selecting multiple labels shows issues and pull requests that have all selected labels assigned. By holding alt to click th..."
3. The database query for included labels requires every selected label to be present on the issue (a count-match condition), which is the AND behaviour.
   - code: models/issues/issue_search.go, lines 145 to 165, v28.0.0
4. The global issue search API (labels given by name) returns issues having at least one of the listed labels. A live run on v28.0.0 returned all three issues for labels alpha and beta.
   - evidence 552: tried in the running app, procedure:1, v28.0.0, screenshot work/screens/b2071ed902.png. Excerpt: "Create two labels and three issues (alpha only, beta only, both). Compare results of per-repo issue list and global search with two labels, and the web label filter with two label IDs. { "label_ids":..."
   - evidence 12: documentation, api-reference:GET /repos/issues/search, v28.0.0. Excerpt: "GET /repos/issues/search Summary: Search for issues across the repositories that the user has access to Parameters: - state (query, string, one of open/closed/all): State of the issue - labels (query,..."
5. The global search API maps label names to IDs and sets them as any-of labels, not all-of labels.
   - code: routers/api/v1/repo/issue.go, lines 158 to 198, v28.0.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.016, 19 steps, 78.3 seconds.

## Q02. What turns a label into a scoped label that only allows one label of its group on an issue? Is a slash in the name enough?

Outcome: Answered

Answer: A label becomes a scoped label only when its Exclusive flag is turned on and its name has a slash with text on both sides, such as tier/alpha. A slash alone does nothing: on v28.0.0 two slash labels without the flag both stayed on one issue, while two exclusive labels in the same group left only the newer one.

Evidence:
1. A label is scoped only if its Exclusive flag is set and its name has text before and after the last slash; otherwise it has no scope.
   - code: models/issues/label.go, lines 184 to 194, v28.0.0
2. Without the Exclusive flag, a slash name is not enough: two labels scope/alpha and scope/beta both stayed on the same issue in the live run.
   - evidence 555: tried in the running app, procedure:2, v28.0.0, screenshot work/screens/9a52424fe4.png. Excerpt: "Does a slash name alone make a scoped label? Compare two slash labels without exclusive vs with exclusive on one issue { "non_exclusive_slash_labels_on_issue": [ "scope/alpha", "scope/beta" ], "exclus..."
3. Adding an exclusive label removes the other labels that share its scope from the issue, and the code skips this when the label has no scope.
   - code: models/issues/issue_label.go, lines 62 to 83, v28.0.0
   - Disagrees with: fact 150: Adding a scoped label removes other issue labels that share the same exclusive scope. (from code, models/issues/issue_label.go:62-83, v28.0.0. Excerpt: "// Remove all issue labels in the given exclusive scope func RemoveDuplicateExclusiveIssueLabels(ctx context.Context, issue *Issue, label *Label, doer *user_model.User) (err error) { scope := label.Ex...")
4. The documentation says an issue can only have one exclusive label per scope, which matches the live run where tier/beta replaced tier/alpha.
   - fact 71: If scoped labels with the same scope have the Exclusive option set, an issue can only have one of them assigned. (from documentation, docs.gitea.com/usage/issues-prs/labels#scoped-labels, v28.0.0. Excerpt: "## Scoped Labels Scoped labels are used to ensure at most a single label with the same scope is assigned to an issue or pull request. For example, if labels `kind/bug` and `kind/enhancement` have the...")

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.008, 12 steps, 42.3 seconds.

## Q03. When a label is deleted, what happens to the issues that carried it?

Outcome: Answered

Answer: When a label is deleted, it is removed from every issue that carried it, along with the comment entries that recorded it. The issues themselves stay open and keep their other labels. The code does this the same way in v28.0.0 and v28.4.0; only the internal structure changed in v28.4.0.

Evidence:
1. Deleting a label removes all issue-label links to it, so the issues lose that label but are not deleted.
   - code: models/issues/label.go, lines 272 to 302, v28.0.0
   - Disagrees with: fact 246: // DeleteLabel delete a label (from code, models/issues/label.go:272-302, v28.0.0. Excerpt: "// DeleteLabel delete a label func DeleteLabel(ctx context.Context, id, labelID int64) error { l, err := GetLabelByID(ctx, labelID) if err != nil { if IsErrLabelNotExist(err) { return nil } return err...")
2. Deleting a label also removes the comment entries that recorded the label on issues.
   - code: models/issues/label.go, lines 272 to 302, v28.0.0
3. In v28.4.0 the same behavior is kept, moved into a shared helper that removes the label, its issue links and its comments.
   - code: models/issues/label.go, lines 282 to 298, v28.4.0

How it was found: stored facts, then text search, then code.
Cost: $0.007, 10 steps, 40.0 seconds.

## Q04. When I create a repository, which ready-made label sets can I pick, and what is in them?

Outcome: Answered

Answer: You can pick one of two ready-made label sets when you create a repository, named Default and Advanced. Default is a short plain set of seven labels (bug, duplicate, enhancement, help wanted, invalid, question, wontfix) with none marked exclusive. Advanced has 18 labels grouped as Kind, Compat, Reviewed, Status and Priority, and the Reviewed, Status and Priority groups are exclusive.

Evidence:
1. The app offers two ready-made label sets, named Default and Advanced, in v28.0.0.
   - evidence 557: tried in the running app, procedure:3, v28.0.0, screenshot work/screens/e2973be6d6.png. Excerpt: "List label templates via API and read the Labels dropdown on the new-repo page { "templates_status": 200, "template_names": [ "Advanced", "Default" ], "labels_Advanced": [ { "name": "Kind/Bug", "color..."
   - code: modules/repository/init.go, lines 92 to 101, v28.0.0
2. The Default set holds seven plain labels: bug, duplicate, enhancement, help wanted, invalid, question and wontfix, none exclusive.
   - evidence 557: tried in the running app, procedure:3, v28.0.0, screenshot work/screens/e2973be6d6.png. Excerpt: "List label templates via API and read the Labels dropdown on the new-repo page { "templates_status": 200, "template_names": [ "Advanced", "Default" ], "labels_Advanced": [ { "name": "Kind/Bug", "color..."
   - code: options/label/Default, lines 1 to 7, v28.0.0
3. The Advanced set holds 18 labels in five groups: six Kind labels, Compat/Breaking, four Reviewed labels, three Status labels and four Priority labels.
   - evidence 557: tried in the running app, procedure:3, v28.0.0, screenshot work/screens/e2973be6d6.png. Excerpt: "List label templates via API and read the Labels dropdown on the new-repo page { "templates_status": 200, "template_names": [ "Advanced", "Default" ], "labels_Advanced": [ { "name": "Kind/Bug", "color..."
   - fact 308: The Advanced label template includes Kind, Compat, Reviewed, Status and Priority labels, such as Kind/Bug and Priority/Critical. (from code, options/label/Advanced.yaml:1-81, v28.0.0. Excerpt: "labels: - name: "Kind/Bug" color: ee0701 description: Something is not working - name: "Kind/Feature" color: 0288d1 description: New functionality - name: "Kind/Enhancement" color: 84b6eb description:...")
   - code: options/label/Advanced.yaml, lines 1 to 81, v28.0.0
4. In the Advanced set, the Reviewed, Status and Priority labels are exclusive, so only one label from each group can apply to an issue at a time.
   - fact 309: In the Advanced template, the Reviewed, Status and Priority labels are marked exclusive, so only one label from each of those groups can apply at a time. (from code, options/label/Advanced.yaml:1-81, v28.0.0. Excerpt: "labels: - name: "Kind/Bug" color: ee0701 description: Something is not working - name: "Kind/Feature" color: 0288d1 description: New functionality - name: "Kind/Enhancement" color: 84b6eb description:...")
   - code: options/label/Advanced.yaml, lines 23 to 80, v28.0.0

How it was found: stored facts, then text search, then a topic summary, then code, then tried it in the app.
Cost: $0.009, 10 steps, 51.0 seconds.

## Q05. Through the API, can I add an organization-wide label to an issue by typing its name, or do I need its number?

Outcome: Answered

Answer: Yes, you can type the organization label's name. On v28.0.0 the add-labels call for an issue resolves names to organization labels when the repository belongs to an organization, so you do not need the label's number. The same call also accepts numeric label IDs, but one request must use either names or numbers, not both.

Evidence:
1. Adding labels to an issue through the API accepts an organization label by its name, so a number is not required.
   - fact 511: Adding labels to an issue by name accepts both a repository label and an organization label. (from test, tests/integration/api_issue_label_test.go:147-176, v28.0.0. Excerpt: "func TestAPIAddIssueLabelsWithLabelNames(t *testing.T) { assert.NoError(t, unittest.LoadFixtures()) repo := unittest.AssertExistsAndLoadBean(t, &repo_model.Repository{ID: 3}) issue := unittest.AssertE...")
   - code: routers/api/v1/repo/issue_label.go, lines 346 to 360, v28.0.0
2. Name lookup for organization labels only happens when the repository owner is an organization.
   - fact 334: Label names given in the request are resolved to repository labels, and to organization labels when the owner is an organization. (from code, routers/api/v1/repo/issue_label.go:310-370, v28.0.0. Excerpt: "func prepareForReplaceOrAdd(ctx *context.APIContext, form api.IssueLabelsOption) (*issues_model.Issue, []*issues_model.Label, error) { issue, err := issues_model.GetIssueByIndex(ctx, ctx.Repo.Reposito...")
   - code: routers/api/v1/repo/issue_label.go, lines 353 to 354, v28.0.0
3. Numeric label IDs are also accepted, but a request that mixes names and numbers is rejected.
   - code: routers/api/v1/repo/issue_label.go, lines 333 to 345, v28.0.0

How it was found: stored facts, then text search, then code.
Cost: $0.007, 11 steps, 46.0 seconds.

## Q06. Which colour values does a label accept?

Outcome: Answered

Answer: A label color must be a hex code, either six digits or three digits, with the leading # optional and letter case ignored. Three-digit codes are expanded to six digits, and the color is stored in lowercase six-digit form. Anything else, such as a color name or a value with a wrong length or non-hex letters, is rejected with an invalid color error and the label is not saved; the same rule holds in v28.4.0.

Evidence:
1. A label color is accepted only as a 3-digit or 6-digit hex value, with an optional leading #, ignoring letter case and surrounding spaces.
   - fact 294: A 3-character shorthand color is expanded to a 6-character hex code. (from code, modules/label/label.go:28-51, v28.0.0. Excerpt: "// NormalizeColor normalizes a color string to a 6-character hex code func NormalizeColor(color string) (string, error) { // normalize case color = strings.TrimSpace(strings.ToLower(color)) // add lea...")
   - code: modules/label/label.go, lines 28 to 51, v28.0.0
2. A 3-digit color is expanded to 6 digits and the color is saved in lowercase six-digit form.
   - fact 293: A label color is normalized to a 6-character hex code. (from code, modules/label/label.go:28-51, v28.0.0. Excerpt: "// NormalizeColor normalizes a color string to a 6-character hex code func NormalizeColor(color string) (string, error) { // normalize case color = strings.TrimSpace(strings.ToLower(color)) // add lea...")
   - code: modules/label/label.go, lines 28 to 51, v28.0.0
3. Any other color value, including empty values, color names and values that are not valid hex, is rejected with an invalid color error and the label is not stored.
   - fact 426: Creating a label with an empty color, or a color that is not a valid hex value, returns an error and the label is not stored. (from test, models/issues/label_test.go:98-119, v28.0.0. Excerpt: "func TestNewLabels(t *testing.T) { assert.NoError(t, unittest.PrepareTestDatabase()) labels := []*issues_model.Label{ {RepoID: 2, Name: "labelName2", Color: "#123456"}, {RepoID: 3, Name: "labelName3",...")
   - evidence 119: code, modules/label/label.go:28-51, v28.0.0. Excerpt: "// NormalizeColor normalizes a color string to a 6-character hex code func NormalizeColor(color string) (string, error) { // normalize case color = strings.TrimSpace(strings.ToLower(color)) // add lea..."
4. Creating a label with an invalid hex color is rejected with a 422 response through the API.
   - fact 502: Creating a label with an invalid hex color is rejected with a 422 response. (from test, tests/integration/api_issue_label_test.go:22-90, v28.0.0. Excerpt: "func TestAPIModifyLabels(t *testing.T) { assert.NoError(t, unittest.LoadFixtures()) repo := unittest.AssertExistsAndLoadBean(t, &repo_model.Repository{ID: 2}) owner := unittest.AssertExistsAndLoadBean...")
5. The same color rule is present in v28.4.0, where the normalizing code is unchanged.
   - code: modules/label/label.go, lines 28 to 51, v28.4.0

How it was found: stored facts, then text search, then code.
Cost: $0.006, 9 steps, 35.8 seconds.

## Q07. Can a repository have its own label with exactly the same name as an organization-wide label, and is that considered a bug?

Outcome: Needs a person

Answer: Yes. Gitea accepts a repository label and an organization label with the exact same name, in both v28.0.0 and v28.4.0 as far as the code shows, and nothing blocks it or warns about it. The sources do not say whether this is a bug or intended, so the team needs to decide that.

Question to ask a person: Should a repository label be allowed to share its name with an organization label (current behaviour in v28.0.0 and v28.4.0), or should Gitea block or warn about it, and is the current behaviour a bug?

Evidence:
1. In the running v28.0.0 app, creating a repository label and an organization label with the same name both returned 201 Created, and the repository's label list shows the name.
   - evidence 564: tried in the running app, procedure:5, v28.0.0, screenshot work/screens/bc0f6b2bf6.png. Excerpt: "Create an org label and a repo label with the same name, then check whether both are accepted { "repo_label_status": 201, "org_label_status": 201, "org_label_body": "{\"id\":65,\"name\":\"dup-same-nam..."
2. The create code inserts the label directly with no duplicate-name check, and the label record has no unique constraint on the name, in v28.0.0.
   - code: models/issues/label.go, lines 233 to 242, v28.0.0
3. The same create code with no duplicate-name check is also in v28.4.0.
   - code: models/issues/label.go, lines 233 to 241, v28.4.0
4. When labels are added to an organization's repository issue by name, both the repository label and the organization label with that name are attached.
   - code: routers/api/v1/repo/issue_label.go, lines 346 to 360, v28.0.0
5. The name lookup code comments say it can return labels with the same name, so duplicates are expected by that code.
   - code: models/issues/label.go, lines 525 to 528, v28.0.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.014, 19 steps, 65.2 seconds.

## Q08. In Gitea v28.0.0, if a repository label and an organization label share the name "dup" and I replace an issue's labels through the API with the name "dup", which labels does the issue end up with?

Outcome: Answered

Answer: In v28.0.0, when you replace an issue's labels by name with "dup" and both a repo label and an organization label carry that name, the issue ends up with both labels, not just one. A live run on v28.0.0 confirmed two "dup" labels on the issue after the replace call. Only scoped (exclusive) labels get collapsed to one, and a plain "dup" is not scoped.

Evidence:
1. The API looks up the repo label named "dup" and the org label named "dup" and adds both IDs to the replace list, so both end up on the issue.
   - evidence 565: tried in the running app, procedure:6, v28.0.0, screenshot work/screens/c753802f62.png. Excerpt: "Check whether the throwaway repo is owned by the org, and create a repo label and org label both named dup, then replace an issue's labels with the name dup { "repo_owner": "try-42814def", "org_name":..."
   - Disagrees with: fact 11: swagger:operation PUT /repos/{owner}/{repo}/issues/{index}/labels (from code, routers/api/v1/repo/issue_label.go:198-253, v28.0.0. Excerpt: "// ReplaceIssueLabels replace labels for an issue func ReplaceIssueLabels(ctx *context.APIContext) { // swagger:operation PUT /repos/{owner}/{repo}/issues/{index}/labels issue issueReplaceLabels // --...")
2. The live run returned status 200 and listed two labels named "dup" (ids 66 and 67) on the issue after PUT labels with ["dup"].
   - evidence 565: tried in the running app, procedure:6, v28.0.0, screenshot work/screens/c753802f62.png. Excerpt: "Check whether the throwaway repo is owned by the org, and create a repo label and org label both named dup, then replace an issue's labels with the name dup { "repo_owner": "try-42814def", "org_name":..."
3. Name lookup adds the org label only when the repo is owned by an organization; the code gathers repo-label IDs and org-label IDs for the same name.
   - code: routers/api/v1/repo/issue_label.go, lines 340 to 369, v28.0.0
4. The only de-duplication in the replace path keeps one label per exclusive scope, so two unscoped labels with the same name are both kept.
   - code: models/issues/issue_label.go, lines 387 to 408, v28.0.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.008, 12 steps, 56.3 seconds.

## Q09. In Gitea v28.0.0, can I still add, replace or remove labels on issues of an archived repository through the API?

Outcome: Answered

Answer: Yes. In v28.0.0 an archived repository still accepts label changes on issues through the API: adding, replacing, removing one, and clearing all labels all succeeded in a live test. The code agrees, because the label routes do not use the archived-repository guard that other issue write routes use.

Evidence:
1. On the running v28.0.0 app, after the repository was archived, adding a label to an issue returned 200, replacing labels returned 200, deleting one label returned 204, and clearing all labels returned 204.
   - evidence 568: tried in the running app, procedure:7, v28.0.0, screenshot work/screens/e80eb08698.png. Excerpt: "On a throwaway repo, create labels and an issue, archive the repo via API, then try add, replace, delete-one and clear issue labels and record the status codes { "create_label_statuses": [ 201, 201 ],..."
2. The archived-repository guard (mustNotBeArchived) is defined in the v28.0.0 API router, and the issue label routes (GET, POST, PUT, DELETE on /repos/{owner}/{repo}/issues/{index}/labels) are registered there without it.
   - code: routers/api/v1/api.go, lines 877 to 882, v28.0.0
   - code: routers/api/v1/api.go, lines 1688 to 1692, v28.0.0

How it was found: stored facts, then text search, then a topic summary, then code, then tried it in the app.
Cost: $0.014, 11 steps, 52.9 seconds.

## Q10. In Gitea v28.0.0, what does the API answer if I create a repository and ask for a label set that does not exist, for example "Nope"?

Outcome: Answered

Answer: In v28.0.0, creating a repository with a label set name that does not exist, such as "Nope", is rejected with HTTP 422 (Unprocessable Entity) and the error text says the label template was not found. The check runs before the repository is created, so no repository is left behind. I did not run this live; the answer comes from the v28.0.0 source code.

Evidence:
1. The API rejects an unknown label set name with HTTP 422 before the repository is created.
   - code: services/repository/create.go, lines 217 to 222, v28.0.0
   - code: routers/api/v1/repo/repo.go, lines 258 to 270, v28.0.0
2. The error message is: failed to load label template file "Nope": label template "Nope" not found.
   - code: modules/repository/init.go, lines 151 to 155, v28.0.0
   - code: modules/label/parser.go, lines 32 to 34, v28.0.0
3. The label set name is matched against the display names of the built-in label templates, so an unknown name fails the lookup.
   - code: modules/repository/init.go, lines 151 to 155, v28.0.0
   - fact 68: When creating a repository, the Issue Labels option can create a set of predefined labels configured on the instance. (from documentation, docs.gitea.com/usage/issues-prs/labels#creating-labels, v28.0.0. Excerpt: "## Creating Labels For repositories, labels can be created by going to `Issues` and clicking on `Labels`. For organizations, you can define organization-wide labels that are shared with all organizati...")

How it was found: stored facts, then text search, then code.
Cost: $0.009, 13 steps, 55.3 seconds.

## Q11. In Gitea v28.0.0, what happens if I delete an organization label by calling a repository's label-delete address with that label's number?

Outcome: Answered

Answer: In v28.0.0, calling the repository label-delete address with an organization label's number returns success (204) but does not delete the label. A live run confirmed the organization label was still listed afterwards. To delete an organization label, use the organization's own label-delete address instead.

Evidence:
1. The repository label-delete address returns 204 for an organization label, yet the label is still listed on the organization's labels afterwards.
   - evidence 572: tried in the running app, procedure:8, v28.0.0, screenshot work/screens/01d5aec4c3.png. Excerpt: "Create an organization label, then delete it through the repository label-delete address using its id; check the status and whether the org label still exists { "create_org_label_status": 201, "org_la..."
2. The shared delete function only removes a label whose owner ID matches the repository ID, so an organization label is skipped without error.
   - code: models/issues/label.go, lines 272 to 302, v28.0.0
3. The repository label-delete handler reports 204 regardless of whether anything was deleted.
   - code: routers/api/v1/repo/label.go, lines 243 to 277, v28.0.0
4. The documented way to delete an organization label is the organization route DELETE /orgs/{org}/labels/{id}, which takes the label's id and returns 204.
   - evidence 10: documentation, api-reference:DELETE /orgs/{org}/labels/{id}, v28.0.0. Excerpt: "DELETE /orgs/{org}/labels/{id} Summary: Delete a label Parameters: - org (path, string, required): name of the organization - id (path, integer, required): id of the label to delete Responses: - 204:..."
5. From reading the code only (not tested): if the repository's ID happens to equal the organization label's owner ID, the check passes and the organization label would be deleted.
   - code: models/issues/label.go, lines 272 to 302, v28.0.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.008, 8 steps, 52.3 seconds.

## Q12. As of v28.0.0, which labels in the built-in "Advanced" label set are exclusive?

Outcome: Answered

Answer: In v28.0.0 the built-in Advanced label set has three groups of exclusive labels: Reviewed (four labels), Status (three labels) and Priority (four labels), so only one label from each group can be on an issue at a time. The Kind labels and Compat/Breaking are not exclusive. A live run also showed Kind/Bug as non-exclusive.

Evidence:
1. The Reviewed, Status and Priority labels in the Advanced set are exclusive.
   - fact 545: In the Advanced set, the Reviewed, Status and Priority labels are exclusive, so only one label from each group can apply to an issue at a time. (from code, options/label/Advanced.yaml:23-80, v28.0.0. Excerpt: "- name: "Reviewed/Duplicate" exclusive: true exclusive_order: 2 color: 616161 description: This issue or pull request already exists - name: "Reviewed/Invalid" exclusive: true exclusive_order: 3 color...")
   - evidence 558: code, options/label/Advanced.yaml:23-80, v28.0.0. Excerpt: "- name: "Reviewed/Duplicate" exclusive: true exclusive_order: 2 color: 616161 description: This issue or pull request already exists - name: "Reviewed/Invalid" exclusive: true exclusive_order: 3 color..."
   - code: options/label/Advanced.yaml, lines 23 to 80, v28.0.0
2. The six Kind labels and Compat/Breaking in the Advanced set are not exclusive, because their entries have no exclusive flag.
   - code: options/label/Advanced.yaml, lines 1 to 22, v28.0.0
   - evidence 557: tried in the running app, procedure:3, v28.0.0, screenshot work/screens/e2973be6d6.png. Excerpt: "List label templates via API and read the Labels dropdown on the new-repo page { "templates_status": 200, "template_names": [ "Advanced", "Default" ], "labels_Advanced": [ { "name": "Kind/Bug", "color..."

How it was found: stored facts, then text search, then code.
Cost: $0.005, 9 steps, 27.2 seconds.

## Q13. In Gitea v28.0.0, what does the API return if I delete the same repository label twice?

Outcome: Answered

Answer: In v28.0.0, deleting the same repository label a second time returns the same success response as the first delete: HTTP 204 with an empty body, and no error. The label is already gone by then, so the second call changes nothing. I confirmed this on the running v28.0.0 app and in the code.

Evidence:
1. A second DELETE of the same repository label returns HTTP 204 with an empty body, the same as the first delete.
   - evidence 574: tried in the running app, procedure:9, v28.0.0, screenshot work/screens/d0b908b690.png. Excerpt: "Create a repo label, delete it via API twice, record both status codes and whether it is still listed { "create_status": 201, "first_delete_status": 204, "second_delete_status": 204, "second_delete_bo..."
   - Disagrees with: fact 463: Deleting a label that is already deleted or does not exist completes without error. (from test, models/issues/label_test.go:320-331, v28.0.0. Excerpt: "func TestDeleteLabel(t *testing.T) { assert.NoError(t, unittest.PrepareTestDatabase()) label := unittest.AssertExistsAndLoadBean(t, &issues_model.Label{ID: 1}) assert.NoError(t, issues_model.DeleteLab...")
2. The label is gone after the first delete (a GET for it returns 404), so the repeated delete has nothing left to remove.
   - evidence 574: tried in the running app, procedure:9, v28.0.0, screenshot work/screens/d0b908b690.png. Excerpt: "Create a repo label, delete it via API twice, record both status codes and whether it is still listed { "create_status": 201, "first_delete_status": 204, "second_delete_status": 204, "second_delete_bo..."
3. The handler ignores a missing label: the model delete returns no error when the label does not exist, so the API replies 204.
   - code: models/issues/label.go, lines 273 to 296, v28.0.0
   - Disagrees with: fact 463: Deleting a label that is already deleted or does not exist completes without error. (from test, models/issues/label_test.go:320-331, v28.0.0. Excerpt: "func TestDeleteLabel(t *testing.T) { assert.NoError(t, unittest.PrepareTestDatabase()) label := unittest.AssertExistsAndLoadBean(t, &issues_model.Label{ID: 1}) assert.NoError(t, issues_model.DeleteLab...")

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.003, 6 steps, 28.9 seconds.

## Q14. In v28.0.0, which labels does the "Default" label set create in a new repository?

Outcome: Answered

Answer: In v28.0.0 the "Default" label set creates seven plain labels in a new repository: bug, duplicate, enhancement, help wanted, invalid, question and wontfix. I confirmed this by creating a fresh repository with the Default set on the running v28.0.0 app, which returned exactly those seven labels. The label set's source file lists the same seven.

Evidence:
1. Creating a new repository with the Default label set gives exactly seven labels: bug, duplicate, enhancement, help wanted, invalid, question and wontfix.
   - fact 543: The Default set holds seven plain labels: bug, duplicate, enhancement, help wanted, invalid, question and wontfix, none exclusive. (from tried in the running app, procedure:3, v28.0.0, screenshot work/screens/e2973be6d6.png. Excerpt: "List label templates via API and read the Labels dropdown on the new-repo page { "templates_status": 200, "template_names": [ "Advanced", "Default" ], "labels_Advanced": [ { "name": "Kind/Bug", "color...")
   - evidence 576: tried in the running app, procedure:10, v28.0.0, screenshot work/screens/e264d8cdfe.png. Excerpt: "Create a new repo with issue_labels=Default via API and list the labels it gets { "create_status": 201, "full_name": "seedadmin/default-set-check-1796399758", "labels_status": 200, "label_names": [ "b..."
2. The Default label set is defined as seven labels in its template file, with a color and description for each.
   - fact 312: The Default label template includes seven labels: bug, duplicate, enhancement, help wanted, invalid, question and wontfix. (from code, options/label/Default:1-7, v28.0.0. Excerpt: "#ee0701 bug ; Something is not working #cccccc duplicate ; This issue or pull request already exists #84b6eb enhancement ; New feature #128a0c help wanted ; Need some help #e6e6e6 invalid ; Something...")
   - code: options/label/Default, lines 1 to 7, v28.0.0
3. The app offers two ready-made label sets in v28.0.0, Default and Advanced.
   - fact 542: The app offers two ready-made label sets, named Default and Advanced, in v28.0.0. (from tried in the running app, procedure:3, v28.0.0, screenshot work/screens/e2973be6d6.png. Excerpt: "List label templates via API and read the Labels dropdown on the new-repo page { "templates_status": 200, "template_names": [ "Advanced", "Default" ], "labels_Advanced": [ { "name": "Kind/Bug", "color...")
   - evidence 557: tried in the running app, procedure:3, v28.0.0, screenshot work/screens/e2973be6d6.png. Excerpt: "List label templates via API and read the Labels dropdown on the new-repo page { "templates_status": 200, "template_names": [ "Advanced", "Default" ], "labels_Advanced": [ { "name": "Kind/Bug", "color..."

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.005, 6 steps, 31.1 seconds.

## Q22. The API reference says the labels filter on a repository's issue list returns issues that have "any" of the given labels. Is that what happens?

Outcome: Answered

Answer: No. The API reference says the repository issue list returns issues with any of the given labels, but on v28.0.0 it returns only issues that carry all of the labels. The global issue search API does use "any", as the reference describes.

Evidence:
1. On v28.0.0 the repository issue list returns only issues that have every given label. A live run with two labels returned only the issue carrying both.
   - fact 532: On the repository issue list (web) and the per-repository issues API, selecting two labels shows only issues that have both. A live run on v28.0.0 returned only the issue carrying both labels. (from tried in the running app, procedure:1, v28.0.0, screenshot work/screens/b2071ed902.png. Excerpt: "Create two labels and three issues (alpha only, beta only, both). Compare results of per-repo issue list and global search with two labels, and the web label filter with two label IDs. { "label_ids":...")
   - evidence 552: tried in the running app, procedure:1, v28.0.0, screenshot work/screens/b2071ed902.png. Excerpt: "Create two labels and three issues (alpha only, beta only, both). Compare results of per-repo issue list and global search with two labels, and the web label filter with two label IDs. { "label_ids":..."
   - code: models/issues/issue_search.go, lines 150 to 166, v28.0.0
2. The repository issue list passes the selected label IDs as required labels, so the query demands all of them.
   - code: routers/api/v1/repo/issue.go, lines 339 to 341, v28.0.0
   - Disagrees with: fact 99: A repository's issue list can be filtered to issues that have any of the given comma-separated label names. (from documentation, api-reference:GET /repos/{owner}/{repo}/issues, v28.0.0. Excerpt: "GET /repos/{owner}/{repo}/issues Summary: List a repository's issues Parameters: - owner (path, string, required): owner of the repo - repo (path, string, required): name of the repo - state (query, s...")
3. The API reference says the repository issue list returns issues with any of the given labels. This does not match the v28.0.0 behavior.
   - evidence 13: documentation, api-reference:GET /repos/{owner}/{repo}/issues, v28.0.0. Excerpt: "GET /repos/{owner}/{repo}/issues Summary: List a repository's issues Parameters: - owner (path, string, required): owner of the repo - repo (path, string, required): name of the repo - state (query, s..."
   - Disagrees with: fact 99: A repository's issue list can be filtered to issues that have any of the given comma-separated label names. (from documentation, api-reference:GET /repos/{owner}/{repo}/issues, v28.0.0. Excerpt: "GET /repos/{owner}/{repo}/issues Summary: List a repository's issues Parameters: - owner (path, string, required): owner of the repo - repo (path, string, required): name of the repo - state (query, s...")
4. The global issue search API returns issues with at least one of the listed labels, which matches its documentation. A live run returned all three issues for two labels.
   - fact 534: The global issue search API (labels given by name) returns issues having at least one of the listed labels. A live run on v28.0.0 returned all three issues for labels alpha and beta. (from tried in the running app, procedure:1, v28.0.0, screenshot work/screens/b2071ed902.png. Excerpt: "Create two labels and three issues (alpha only, beta only, both). Compare results of per-repo issue list and global search with two labels, and the web label filter with two label IDs. { "label_ids":...")
   - evidence 552: tried in the running app, procedure:1, v28.0.0, screenshot work/screens/b2071ed902.png. Excerpt: "Create two labels and three issues (alpha only, beta only, both). Compare results of per-repo issue list and global search with two labels, and the web label filter with two label IDs. { "label_ids":..."
   - code: routers/api/v1/repo/issue.go, lines 158 to 198, v28.0.0

How it was found: stored facts, then text search, then code.
Cost: $0.008, 13 steps, 41.1 seconds.

## Q23. The documentation says organization labels are shared with every repository of the organization. Can I filter a repository's issue list by an organization label through the API?

Outcome: Answered

Answer: No, not in a way that works. On v28.0.0 the per-repository issue list only matches label names against labels that belong to that repository, so an organization label name is silently dropped and the filter does nothing. A live test returned both issues, the one carrying the organization label and the one without it.

Evidence:
1. The per-repository issue list API looks up label names only among labels that belong to that repository, so an organization label name matches nothing.
   - code: routers/api/v1/repo/issue.go, lines 339 to 341, v28.0.0
   - code: models/issues/label.go, lines 378 to 386, v28.0.0
   - fact 286: Looking up label IDs by name does not filter by repository or organization, so it can return labels from different repositories or organizations. (from code, models/issues/label.go:525-535, v28.0.0. Excerpt: "// GetLabelIDsByNames returns a list of labelIDs by names. // It doesn't filter them by repo or org, so it could return labels belonging to different repos/orgs. // It's used for filtering issues via...")
2. In the live run, the list filtered by an organization label name returned the same two issues as the unfiltered list, "has org label" and "no label".
   - evidence 578: tried in the running app, procedure:11, v28.0.0, screenshot work/screens/6a123e0e9c.png. Excerpt: "Filter a repository's issue list by an organization label name via the per-repo issues API; compare with a no-filter list { "org_label_create_status": 201, "org_label_id": 79, "org_repo_status": 201,..."
3. The docs and labels page say organization labels can be used across all repositories, but the repository issue list's label filter does not recognize them.
   - fact 130: The labels page shows an organization-level label section stating that these labels can be used with all repositories under the organization. (from screen, /labs-org/shop/labels#repo-labels, v28.0.0, screenshot evidence/screens/v28.0.0/repo-labels.png. Excerpt: "labs-org / shop Watching 1 Star 0 Code Issues 3 Packages Projects Wiki Settings Labels Milestones New Label 6 labels Sort A 2 open issues/pull requests Edit Delete B 2 open issues/pull requests Edit D...")
   - evidence 578: tried in the running app, procedure:11, v28.0.0, screenshot work/screens/6a123e0e9c.png. Excerpt: "Filter a repository's issue list by an organization label name via the per-repo issues API; compare with a no-filter list { "org_label_create_status": 201, "org_label_id": 79, "org_repo_status": 201,..."
   - Disagrees with: fact 130: The labels page shows an organization-level label section stating that these labels can be used with all repositories under the organization. (from screen, /labs-org/shop/labels#repo-labels, v28.0.0, screenshot evidence/screens/v28.0.0/repo-labels.png. Excerpt: "labs-org / shop Watching 1 Star 0 Code Issues 3 Packages Projects Wiki Settings Labels Milestones New Label 6 labels Sort A 2 open issues/pull requests Edit Delete B 2 open issues/pull requests Edit D...")

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.011, 13 steps, 73.7 seconds.

## Q24. The documentation says scoped labels make sure at most one label of the same scope is on an issue. Can an issue end up with two exclusive labels of the same scope anyway?

Outcome: Answered

Answer: Yes. The docs say an issue can hold only one exclusive label per scope, but the app only enforces this when a label is added to an issue. If two labels with the same scope were already on an issue and both are then switched to exclusive by editing them, the issue keeps both, and the live check showed this at v28.0.0. The app also treats scopes with different capitals (Kind and kind) as different scopes, so both labels stay.

Evidence:
1. Adding an exclusive label removes other exclusive labels of the same scope only at add time; the removal runs when a label is added, not when a label is edited.
   - code: models/issues/issue_label.go, lines 63 to 83, v28.0.0
   - Disagrees with: fact 71: If scoped labels with the same scope have the Exclusive option set, an issue can only have one of them assigned. (from documentation, docs.gitea.com/usage/issues-prs/labels#scoped-labels, v28.0.0. Excerpt: "## Scoped Labels Scoped labels are used to ensure at most a single label with the same scope is assigned to an issue or pull request. For example, if labels `kind/bug` and `kind/enhancement` have the...")
2. Editing a label's exclusive flag updates only the label row, so issues that already carry two now-exclusive labels of one scope are not changed.
   - code: models/issues/label.go, lines 262 to 269, v28.0.0
3. In a live check on v28.0.0, two labels named scope/alpha and scope/beta stayed on one issue after both were set to exclusive.
   - evidence 579: tried in the running app, procedure:12, v28.0.0, screenshot work/screens/095a5a4510.png. Excerpt: "Can an issue hold two exclusive labels of the same scope? Add two non-exclusive scope labels to one issue, then make both exclusive via edit and check the issue labels; also check case-differing scope..."
   - Disagrees with: fact 71: If scoped labels with the same scope have the Exclusive option set, an issue can only have one of them assigned. (from documentation, docs.gitea.com/usage/issues-prs/labels#scoped-labels, v28.0.0. Excerpt: "## Scoped Labels Scoped labels are used to ensure at most a single label with the same scope is assigned to an issue or pull request. For example, if labels `kind/bug` and `kind/enhancement` have the...")
4. The documented rule that an issue can only have one label per exclusive scope does not hold for labels that became exclusive after being added.
   - evidence 579: tried in the running app, procedure:12, v28.0.0, screenshot work/screens/095a5a4510.png. Excerpt: "Can an issue hold two exclusive labels of the same scope? Add two non-exclusive scope labels to one issue, then make both exclusive via edit and check the issue labels; also check case-differing scope..."
   - Disagrees with: fact 71: If scoped labels with the same scope have the Exclusive option set, an issue can only have one of them assigned. (from documentation, docs.gitea.com/usage/issues-prs/labels#scoped-labels, v28.0.0. Excerpt: "## Scoped Labels Scoped labels are used to ensure at most a single label with the same scope is assigned to an issue or pull request. For example, if labels `kind/bug` and `kind/enhancement` have the...")
5. Labels Kind/Bug and kind/Feature, both exclusive, were both kept on one issue, so scope names are compared case-sensitively.
   - evidence 579: tried in the running app, procedure:12, v28.0.0, screenshot work/screens/095a5a4510.png. Excerpt: "Can an issue hold two exclusive labels of the same scope? Add two non-exclusive scope labels to one issue, then make both exclusive via edit and check the issue labels; also check case-differing scope..."

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.011, 12 steps, 49.3 seconds.

## Q25. The documentation says a scoped label must contain a slash, not at either end of its name. Will the product refuse to mark a label exclusive if its name has no slash, or a slash at the end?

Outcome: Answered

Answer: No, the product does not refuse. In v28.0.0 a label with no slash, or with a slash at the start or end, is saved as exclusive when created or edited through the API. Such a label simply has no scope, so it does not push out other labels the way a properly named scoped label does.

Evidence:
1. The product accepts exclusive on a label whose name has no slash or a slash at either end, on create and on edit (201 and 200). This contradicts the documented naming rule.
   - evidence 582: tried in the running app, procedure:13, v28.0.0, screenshot work/screens/2da0234ca5.png. Excerpt: "Does Gitea refuse to mark a label exclusive when its name has no slash, or has a slash at the end? Create and edit labels via API and record status and stored exclusive flag { "create_exclusive_result..."
   - code: services/forms/repo_form.go, lines 398 to 403, v28.0.0
   - Disagrees with: fact 70: A scoped label must contain a slash in its name, but not at either end of the name. (from documentation, docs.gitea.com/usage/issues-prs/labels#scoped-labels, v28.0.0. Excerpt: "## Scoped Labels Scoped labels are used to ensure at most a single label with the same scope is assigned to an issue or pull request. For example, if labels `kind/bug` and `kind/enhancement` have the...")
2. Those labels are stored with exclusive set to true, even though their scope is empty because the name is not split on a slash inside it.
   - evidence 582: tried in the running app, procedure:13, v28.0.0, screenshot work/screens/2da0234ca5.png. Excerpt: "Does Gitea refuse to mark a label exclusive when its name has no slash, or has a slash at the end? Create and edit labels via API and record status and stored exclusive flag { "create_exclusive_result..."
   - code: models/issues/label.go, lines 184 to 194, v28.0.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.007, 11 steps, 39.3 seconds.

## Q26. According to the API reference, deleting a label answers 204 on success or 404 when the label is not found. What happens if the label is already gone?

Outcome: Answered

Answer: In v28.0.0, deleting a label that is already gone does not return 404. The API answers 204 with an empty body, the same as a successful first delete, because the delete code treats a missing label as success. The API reference lists 404 for this case, so the docs and the app disagree.

Evidence:
1. A second DELETE of an already-deleted repository label returns 204 with an empty body in v28.0.0, not 404.
   - fact 568: A second DELETE of the same repository label returns HTTP 204 with an empty body, the same as the first delete. (from tried in the running app, procedure:9, v28.0.0, screenshot work/screens/d0b908b690.png. Excerpt: "Create a repo label, delete it via API twice, record both status codes and whether it is still listed { "create_status": 201, "first_delete_status": 204, "second_delete_status": 204, "second_delete_bo...")
   - evidence 574: tried in the running app, procedure:9, v28.0.0, screenshot work/screens/d0b908b690.png. Excerpt: "Create a repo label, delete it via API twice, record both status codes and whether it is still listed { "create_status": 201, "first_delete_status": 204, "second_delete_status": 204, "second_delete_bo..."
   - code: models/issues/label.go, lines 272 to 302, v28.0.0
2. The repository label delete handler always answers 204 after the model delete, so a missing label gets 204 too.
   - code: routers/api/v1/repo/label.go, lines 243 to 277, v28.0.0
   - evidence 145: code, routers/api/v1/repo/label.go:243-277, v28.0.0. Excerpt: "// DeleteLabel delete a label for a repository func DeleteLabel(ctx *context.APIContext) { // swagger:operation DELETE /repos/{owner}/{repo}/labels/{id} issue issueDeleteLabel // --- // summary: Delet..."
3. The organization label delete handler also answers 204 for a label that is not found, although the API reference lists 404 for organization label deletion.
   - code: routers/api/v1/org/label.go, lines 229 to 258, v28.0.0
   - evidence 10: documentation, api-reference:DELETE /orgs/{org}/labels/{id}, v28.0.0. Excerpt: "DELETE /orgs/{org}/labels/{id} Summary: Delete a label Parameters: - org (path, string, required): name of the organization - id (path, integer, required): id of the label to delete Responses: - 204:..."
   - Disagrees with: fact 91: Deleting a label that does not exist returns a not found response. (from documentation, api-reference:DELETE /orgs/{org}/labels/{id}, v28.0.0. Excerpt: "DELETE /orgs/{org}/labels/{id} Summary: Delete a label Parameters: - org (path, string, required): name of the organization - id (path, integer, required): id of the label to delete Responses: - 204:...")
4. The model unit test confirms that deleting an already-deleted label completes without error.
   - evidence 184: test, models/issues/label_test.go:320-331, v28.0.0. Excerpt: "func TestDeleteLabel(t *testing.T) { assert.NoError(t, unittest.PrepareTestDatabase()) label := unittest.AssertExistsAndLoadBean(t, &issues_model.Label{ID: 1}) assert.NoError(t, issues_model.DeleteLab..."
   - fact 463: Deleting a label that is already deleted or does not exist completes without error. (from test, models/issues/label_test.go:320-331, v28.0.0. Excerpt: "func TestDeleteLabel(t *testing.T) { assert.NoError(t, unittest.PrepareTestDatabase()) label := unittest.AssertExistsAndLoadBean(t, &issues_model.Label{ID: 1}) assert.NoError(t, issues_model.DeleteLab...")

How it was found: stored facts, then text search, then code.
Cost: $0.005, 6 steps, 31.8 seconds.

## Q27. The API reference lists the possible answers for creating an organization repository as 201, 400, 403 and 404. What does the app answer when the requested label set does not exist?

Outcome: Answered

Answer: In the current app (v28.0.0), asking for an organization repository with a label set that does not exist gets HTTP 422 with a message that the label template was not found, and no repository is created. The API reference for this endpoint lists only 201, 400, 403 and 404, so the 422 is not documented. Code reading suggests v28.4.0 would return 500 instead, but that release was not run.

Evidence:
1. On v28.0.0, creating an organization repository with an unknown label set returns HTTP 422 with the message that the label template was not found.
   - evidence 584: tried in the running app, procedure:15, v28.0.0, screenshot work/screens/ae1ec73abb.png. Excerpt: "Create an organization repository with a label set name that does not exist; record the HTTP status, body, and whether the repo exists afterwards { "status": 422, "body": "{\"message\":\"failed to loa..."
2. On v28.0.0 the repository is not created in that case, because a lookup of it afterwards returns 404.
   - evidence 584: tried in the running app, procedure:15, v28.0.0, screenshot work/screens/ae1ec73abb.png. Excerpt: "Create an organization repository with a label set name that does not exist; record the HTTP status, body, and whether the repo exists afterwards { "status": 422, "body": "{\"message\":\"failed to loa..."
3. The check for the label set runs before the repository is created, and an unknown name is returned as a template-load error.
   - code: services/repository/create.go, lines 217 to 222, v28.0.0
4. The organization create handler passes the request to the shared create function, which turns the template-load error into HTTP 422.
   - code: routers/api/v1/repo/repo.go, lines 463 to 496, v28.0.0
5. The shared create function maps the template-load error to HTTP 422 at v28.0.0.
   - code: routers/api/v1/repo/repo.go, lines 257 to 263, v28.0.0
6. The API reference for creating an organization repository lists 201, 400, 403 and 404 and does not list 422.
   - code: templates/swagger/v1-openapi3.generated.json, lines 15792 to 15805, v28.0.0
7. At v28.4.0 the shared create function no longer maps this error to 422; it passes it to a generic error handler.
   - code: routers/api/v1/repo/repo.go, lines 256 to 258, v28.4.0
8. At v28.4.0 the generic error handler only uses a user-facing status for errors of a known kind, and the missing label template error is not one, so the answer falls back to an internal error.
   - code: services/context/api.go, lines 172 to 178, v28.4.0
   - code: modules/util/error.go, lines 43 to 48, v28.4.0
9. The internal error path answers with HTTP 500 at v28.4.0, so code reading suggests 500 there; this was not run.
   - code: services/context/api.go, lines 131 to 141, v28.4.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.020, 33 steps, 105.7 seconds.

## Q29. Can I filter issues through the API by a label whose name contains a comma, such as "x,y"?

Outcome: Answered

Answer: No. The API splits the labels filter at every comma, so "x,y" is searched as two separate names, "x" and "y", and a label whose name really is "x,y" is never matched. In a live check on v28.0.0 the label "x,y" was created fine, but filtering by labels=x,y returned none of the issues that carried it.

Evidence:
1. The issue list API splits the labels filter on commas before looking up label names, so a comma inside a label name cannot be matched as one name.
   - code: routers/api/v1/repo/issue.go, lines 340 to 341, v28.0.0
   - Disagrees with: fact 392: The labels query parameter holds label IDs, separated by commas, used to filter issues. (from code, routers/web/shared/issue/issue_label.go:16-78, v28.0.0. Excerpt: "// PrepareFilterIssueLabels reads the "labels" query parameter, sets `ctx.Data["Labels"]` and `ctx.Data["SelectLabels"]` func PrepareFilterIssueLabels(ctx *context.Context, repoID int64, owner *user_m...")
2. The global issue search API splits the labels filter on commas and matches issues with any of the resulting names.
   - code: routers/api/v1/repo/issue.go, lines 158 to 165, v28.0.0
3. In a live run on v28.0.0, a label named "x,y" could be created, but filtering by labels=x,y returned no issue, not even the issue carrying "x,y"; the global search returned the issues with label x and with label y instead.
   - evidence 591: tried in the running app, procedure:16, v28.0.0, screenshot work/screens/dfe1683b76.png. Excerpt: "Check whether a label named x,y can be created and whether the per-repo issue list and global issue search filter by labels=x,y to it, compared with labels x and y { "label_create": [ [ "x,y", 201 ],..."
4. On v28.0.0 the per-repository issue list with labels=x,y returns only issues that have both x and y, not the any-of match the documentation describes.
   - fact 574: On v28.0.0 the repository issue list returns only issues that have every given label. A live run with two labels returned only the issue carrying both. (from tried in the running app, procedure:1, v28.0.0, screenshot work/screens/b2071ed902.png. Excerpt: "Create two labels and three issues (alpha only, beta only, both). Compare results of per-repo issue list and global search with two labels, and the web label filter with two label IDs. { "label_ids":...")
   - Disagrees with: fact 99: A repository's issue list can be filtered to issues that have any of the given comma-separated label names. (from documentation, api-reference:GET /repos/{owner}/{repo}/issues, v28.0.0. Excerpt: "GET /repos/{owner}/{repo}/issues Summary: List a repository's issues Parameters: - owner (path, string, required): owner of the repo - repo (path, string, required): name of the repo - state (query, s...")

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.010, 12 steps, 47.0 seconds.

## Q30. If I add a label by name through the API but get the capitalisation wrong (for example "A" when the label is "a"), what happens?

Outcome: Answered

Answer: Nothing is attached and no error is shown. In a live run on v28.0.0, adding label "A" to an issue when the label is "a" returned success with an empty label list, so the issue ended up with no labels. Using the exact name "a" attached the label correctly.

Evidence:
1. Adding a label by the wrong-case name "A" returns HTTP 200 with an empty list, and the issue gets no label.
   - evidence 594: tried in the running app, procedure:17, v28.0.0, screenshot work/screens/7c294849b7.png. Excerpt: "Create label 'a', create an issue, add label by the wrong-case name 'A' via API (POST issues labels), record status, body, and resulting label names on the issue { "create_a_status": 201, "issue_statu..."
2. Adding the same label by its exact name "a" returns HTTP 200 and the issue lists the label "a", so the wrong case is the cause.
   - evidence 595: tried in the running app, procedure:18, v28.0.0, screenshot work/screens/2233285053.png. Excerpt: "Control: create label 'a', create an issue, add label by exact name 'a' via API, record status and labels on the issue { "create_a_status": 201, "add_exact_case_status": 200, "labels_on_issue_after":..."
3. The API matches the typed names against the repository's label names and silently drops any name that matches nothing, which is why the wrong-case name is ignored rather than rejected.
   - code: models/issues/label.go, lines 378 to 385, v28.0.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.008, 12 steps, 36.0 seconds.

## Q31. What happens if I replace an issue's labels through the API using the number of a label that belongs to a different repository?

Outcome: Answered

Answer: Nothing fails. The API returns 200, the issue's existing labels are removed, and the label from the other repository is silently not attached, so the issue ends up with no labels. A number that does not exist behaves the same way, so the response does not tell you which case happened. This was checked on the running v28.0.0 app and the v28.4.0 code has the same checks.

Evidence:
1. Replacing labels with a label ID from another repository returns 200 and the issue is left with no labels, so the old label is removed and the foreign one is not attached.
   - evidence 597: tried in the running app, procedure:19, v28.0.0, screenshot work/screens/d2427ed1f4.png. Excerpt: "Replace an issue's labels via PUT using a label ID from another repository (same owner), compare with a nonexistent label ID and with a control { "other_repo_full": "seedadmin/other-1796400225", "own_..."
   - Disagrees with: fact 326: A label must belong to the repository or its owning organization, otherwise the request is rejected as if the label did not exist. (from code, routers/api/v1/repo/issue_label.go:126-196, v28.0.0. Excerpt: "// DeleteIssueLabel delete a label for an issue func DeleteIssueLabel(ctx *context.APIContext) { // swagger:operation DELETE /repos/{owner}/{repo}/issues/{index}/labels/{id} issue issueRemoveLabel //...")
2. The replace code loads label IDs without checking which repository they belong to, and the add step skips labels that are not valid for the issue's repository or owner.
   - code: models/issues/label.go, lines 321 to 331, v28.0.0
   - code: models/issues/issue_label.go, lines 125 to 129, v28.0.0
3. A nonexistent label ID gets the same 200 response and the same empty result as a label from another repository.
   - evidence 597: tried in the running app, procedure:19, v28.0.0, screenshot work/screens/d2427ed1f4.png. Excerpt: "Replace an issue's labels via PUT using a label ID from another repository (same owner), compare with a nonexistent label ID and with a control { "other_repo_full": "seedadmin/other-1796400225", "own_..."
4. The v28.4.0 code keeps the same lookup and the same validity checks, so the behavior should be unchanged in the newer release (not run there).
   - code: routers/api/v1/repo/issue_label.go, lines 363 to 363, v28.4.0
   - code: models/issues/issue_label.go, lines 434 to 442, v28.4.0
5. The documented rule that a label from another repository is rejected as if it did not exist is not what the app does: the request is not rejected at all and returns 200.
   - evidence 597: tried in the running app, procedure:19, v28.0.0, screenshot work/screens/d2427ed1f4.png. Excerpt: "Replace an issue's labels via PUT using a label ID from another repository (same owner), compare with a nonexistent label ID and with a control { "other_repo_full": "seedadmin/other-1796400225", "own_..."
   - Disagrees with: fact 326: A label must belong to the repository or its owning organization, otherwise the request is rejected as if the label did not exist. (from code, routers/api/v1/repo/issue_label.go:126-196, v28.0.0. Excerpt: "// DeleteIssueLabel delete a label for an issue func DeleteIssueLabel(ctx *context.APIContext) { // swagger:operation DELETE /repos/{owner}/{repo}/issues/{index}/labels/{id} issue issueRemoveLabel //...")

How it was found: code, then stored facts, then text search, then tried it in the app.
Cost: $0.015, 17 steps, 70.1 seconds.

## Q32. If I send a label number as text (for example "58" in quotes) when adding labels through the API, is it treated as a number?

Outcome: Answered

Answer: No. On v28.0.0 a label sent as quoted text such as "58" is treated as a label name, not an ID, so the app looks for a label named "58". A live test confirmed that a quoted ID attached nothing (HTTP 200, empty result), while the same ID sent as a plain number attached the correct label.

Evidence:
1. The API reads each entry as a number or a string by its JSON type: a plain number is a label ID, and a quoted value is a label name.
   - code: routers/api/v1/repo/issue_label.go, lines 333 to 336, v28.0.0
   - Disagrees with: fact 505: Adding labels to an issue by label ID through the API returns a 200 response and attaches the label to the issue. (from test, tests/integration/api_issue_label_test.go:92-112, v28.0.0. Excerpt: "func TestAPIAddIssueLabels(t *testing.T) { assert.NoError(t, unittest.LoadFixtures()) repo := unittest.AssertExistsAndLoadBean(t, &repo_model.Repository{ID: 1}) issue := unittest.AssertExistsAndLoadBe...")
2. In the live run, adding the quoted ID of label "alpha" returned 200 and left the issue with no labels, while the plain number attached alpha.
   - evidence 600: tried in the running app, procedure:20, v28.0.0, screenshot work/screens/a5c656b65c.png. Excerpt: "Does adding a label by the quoted text of its ID (e.g. "58") attach the label with that ID, or look up a label by that name? Compare string vs number. { "alpha_status": 201, "alpha_id": 96, "issue_num..."
3. The request body field accepts a mixed list of numbers and strings, so the type of each entry decides the behaviour.
   - code: modules/structs/issue_label.go, lines 56 to 60, v28.0.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.008, 13 steps, 43.9 seconds.

## Q33. A repository has two different labels both called "a". If I add "a" to an issue by name, which one is used?

Outcome: Answered

Answer: Neither one is picked over the other: adding "a" by name attaches both the repository label and the organization label named "a" to the issue. This holds when the repository belongs to an organization, because only then is the organization label looked up. The live check I could find used the name "dup" rather than "a", and it ran on v28.0.0, the notebook's current release.

Evidence:
1. When a label name is sent, the API looks up the repository label with that name and, if the repository owner is an organization, the organization label with that name, and adds both.
   - fact 553: The API looks up the repo label named "dup" and the org label named "dup" and adds both IDs to the replace list, so both end up on the issue. (from tried in the running app, procedure:6, v28.0.0, screenshot work/screens/c753802f62.png. Excerpt: "Check whether the throwaway repo is owned by the org, and create a repo label and org label both named dup, then replace an issue's labels with the name dup { "repo_owner": "try-42814def", "org_name":...")
   - evidence 565: tried in the running app, procedure:6, v28.0.0, screenshot work/screens/c753802f62.png. Excerpt: "Check whether the throwaway repo is owned by the org, and create a repo label and org label both named dup, then replace an issue's labels with the name dup { "repo_owner": "try-42814def", "org_name":..."
2. The same-name case was observed on the running v28.0.0 app: after replacing labels with the name, the issue listed two labels with the same name (ids 66 and 67).
   - fact 554: The live run returned status 200 and listed two labels named "dup" (ids 66 and 67) on the issue after PUT labels with ["dup"]. (from tried in the running app, procedure:6, v28.0.0, screenshot work/screens/c753802f62.png. Excerpt: "Check whether the throwaway repo is owned by the org, and create a repo label and org label both named dup, then replace an issue's labels with the name dup { "repo_owner": "try-42814def", "org_name":...")
   - evidence 565: tried in the running app, procedure:6, v28.0.0, screenshot work/screens/c753802f62.png. Excerpt: "Check whether the throwaway repo is owned by the org, and create a repo label and org label both named dup, then replace an issue's labels with the name dup { "repo_owner": "try-42814def", "org_name":..."
3. The lookup code appends the repository label IDs and then the organization label IDs for the same name, so both end up in the list that is saved on the issue.
   - code: routers/api/v1/repo/issue_label.go, lines 346 to 360, v28.0.0
   - fact 546: Adding labels to an issue through the API accepts an organization label by its name, so a number is not required. (from code, routers/api/v1/repo/issue_label.go:346-360, v28.0.0. Excerpt: "if len(labelNames) > 0 { repoLabelIDs, err := issues_model.GetLabelIDsInRepoByNames(ctx, ctx.Repo.Repository.ID, labelNames) if err != nil { ctx.APIErrorInternal(err) return nil, nil, err } labelIDs =...")

How it was found: stored facts, then text search, then code.
Cost: $0.007, 7 steps, 26.1 seconds.

## Q34. If I add an exclusive label and a non-exclusive label from the same group (for example kind/bug and kind/x) to one issue, does one of them get removed?

Outcome: Answered

Answer: No, neither label is removed. Adding a label only removes other labels that are also exclusive in the same scope, and kind/x is not exclusive, so it has no scope and is never a match. The code and the existing test both show a regular label and an exclusive label staying together on one issue. I did not run this exact pair live.

Evidence:
1. Removal on add only looks at labels that have an exclusive scope, so a non-exclusive label such as kind/x is never removed when an exclusive kind/bug is added.
   - fact 150: Adding a scoped label removes other issue labels that share the same exclusive scope. (from code, models/issues/issue_label.go:62-83, v28.0.0. Excerpt: "// Remove all issue labels in the given exclusive scope func RemoveDuplicateExclusiveIssueLabels(ctx context.Context, issue *Issue, label *Label, doer *user_model.User) (err error) { scope := label.Ex...")
   - evidence 56: code, models/issues/issue_label.go:62-83, v28.0.0. Excerpt: "// Remove all issue labels in the given exclusive scope func RemoveDuplicateExclusiveIssueLabels(ctx context.Context, issue *Issue, label *Label, doer *user_model.User) (err error) { scope := label.Ex..."
   - code: models/issues/issue_label.go, lines 62 to 83, v28.0.0
2. A label that is not exclusive has no scope, so it cannot match an exclusive label's scope.
   - fact 227: A label that is not exclusive has no scope. (from code, models/issues/label.go:184-194, v28.0.0. Excerpt: "// ExclusiveScope returns scope substring of label name, or empty string if none exists func (l *Label) ExclusiveScope() string { if !l.Exclusive { return "" } scope, name, found := strings.CutLast(l....")
   - evidence 94: code, models/issues/label.go:184-194, v28.0.0. Excerpt: "// ExclusiveScope returns scope substring of label name, or empty string if none exists func (l *Label) ExclusiveScope() string { if !l.Exclusive { return "" } scope, name, found := strings.CutLast(l...."
   - code: models/issues/label.go, lines 184 to 194, v28.0.0
3. A regular label and an exclusive label can stay on the same issue together.
   - fact 472: A regular label and an exclusive label can be on the same issue together. (from test, models/issues/label_test.go:365-391, v28.0.0. Excerpt: "func TestNewIssueExclusiveLabel(t *testing.T) { assert.NoError(t, unittest.PrepareTestDatabase()) issue := unittest.AssertExistsAndLoadBean(t, &issues_model.Issue{ID: 18}) doer := unittest.AssertExist...")
   - evidence 187: test, models/issues/label_test.go:365-391, v28.0.0. Excerpt: "func TestNewIssueExclusiveLabel(t *testing.T) { assert.NoError(t, unittest.PrepareTestDatabase()) issue := unittest.AssertExistsAndLoadBean(t, &issues_model.Issue{ID: 18}) doer := unittest.AssertExist..."

How it was found: stored facts, then text search, then code.
Cost: $0.004, 5 steps, 23.1 seconds.

## Q35. Are spaces at the start or end of a label name removed when the label is created through the API?

Outcome: Answered

Answer: No. In the running app (v28.0.0), a label name with spaces at the start or end is saved exactly as sent, and the API still returns 201 Created. The stored name keeps those spaces when the labels are listed again. Only the colour is trimmed on the organization route; the name is not.

Evidence:
1. In a live run on v28.0.0, POST to the repository labels API with names "  lead", "trail  " and "  both  " returned 201, and the listed names still had the leading and trailing spaces.
   - evidence 603: tried in the running app, procedure:21, v28.0.0, screenshot work/screens/85c88da6a5.png. Excerpt: "Create labels via API with leading and trailing spaces in the name; record the status and the stored name { "create_results": [ [ "' lead'", 201, "' lead'" ], [ "'trail '", 201, "'trail '" ], [ "' bot..."
   - Disagrees with: fact 15: swagger:operation POST /repos/{owner}/{repo}/labels (from code, routers/api/v1/repo/label.go:116-170, v28.0.0. Excerpt: "// CreateLabel create a label for a repository func CreateLabel(ctx *context.APIContext) { // swagger:operation POST /repos/{owner}/{repo}/labels issue issueCreateLabel // --- // summary: Create a lab...")
2. The repository label create handler passes the submitted name straight into the new label without any trimming.
   - code: routers/api/v1/repo/label.go, lines 116 to 170, v28.0.0
   - Disagrees with: fact 15: swagger:operation POST /repos/{owner}/{repo}/labels (from code, routers/api/v1/repo/label.go:116-170, v28.0.0. Excerpt: "// CreateLabel create a label for a repository func CreateLabel(ctx *context.APIContext) { // swagger:operation POST /repos/{owner}/{repo}/labels issue issueCreateLabel // --- // summary: Create a lab...")
3. The organization label create handler also passes the name without trimming; its only trim is on the colour value.
   - code: routers/api/v1/org/label.go, lines 63 to 111, v28.0.0
   - Disagrees with: fact 4: swagger:operation POST /orgs/{org}/labels (from code, routers/api/v1/org/label.go:63-111, v28.0.0. Excerpt: "// CreateLabel create a label for a repository func CreateLabel(ctx *context.APIContext) { // swagger:operation POST /orgs/{org}/labels organization orgCreateLabel // --- // summary: Create a label fo...")

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.010, 15 steps, 41.1 seconds.

## Q36. Can I filter a repository's issue list through the API by label number instead of label name?

Outcome: Answered

Answer: No. The repository issue list takes the labels filter only as label names, so a label number is read as a name, matches nothing, and the filter is silently dropped, returning every issue. This was confirmed live on v28.0.0, and the v28.4.0 code reads the same way.

Evidence:
1. The per-repo issue list filter does not accept label IDs; a numeric labels value is looked up as a name and matches no label, so the filter is dropped.
   - evidence 605: tried in the running app, procedure:23, v28.0.0, screenshot work/screens/2ac9595247.png. Excerpt: "Control: does labels=<id> filter out an issue with no label, or is it ignored? { "label_id": 103, "create_statuses": [ 201, 201 ], "unfiltered_titles": [ "no label", "with label" ], "filter_by_id_titl..."
2. In a live control run on v28.0.0, filtering by label ID returned both the labelled and the unlabelled issue, while filtering by label name returned only the labelled one.
   - evidence 605: tried in the running app, procedure:23, v28.0.0, screenshot work/screens/2ac9595247.png. Excerpt: "Control: does labels=<id> filter out an issue with no label, or is it ignored? { "label_id": 103, "create_statuses": [ 201, 201 ], "unfiltered_titles": [ "no label", "with label" ], "filter_by_id_titl..."
3. The filter code looks up only label names within the repository, and the v28.4.0 code does the same, so the behavior should carry over to the newer release.
   - code: routers/api/v1/repo/issue.go, lines 340 to 346, v28.0.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.008, 12 steps, 41.5 seconds.

## Q37. Once a label is archived, can it still be put on an issue through the API, and can I still filter by it?

Outcome: Answered

Answer: Yes on both counts, at least on v28.0.0. In a live run, an archived label could still be added to an issue through the API, both by ID and by name, and it still filtered the repository issue list and the global issue search. Only v28.0.0 was run; v28.4.0 was not checked.

Evidence:
1. Adding an archived label to an issue through the API still succeeds (200) and the label is attached, both by label ID and by name, on v28.0.0.
   - evidence 607: tried in the running app, procedure:24, v28.0.0, screenshot work/screens/e973dbfddb.png. Excerpt: "Archive a repo label via API, then add it to an issue by ID and by name, and check whether it still shows in the per-repo issue list filter and the global search filter { "create_status": 201, "archiv..."
2. Filtering the repository issue list and the global issue search by an archived label's name still returns the issues carrying it, on v28.0.0.
   - evidence 607: tried in the running app, procedure:24, v28.0.0, screenshot work/screens/e973dbfddb.png. Excerpt: "Archive a repo label via API, then add it to an issue by ID and by name, and check whether it still shows in the per-repo issue list filter and the global search filter { "create_status": 201, "archiv..."
3. Archiving a label only sets an archived timestamp on it; the code does not block the label from being used on issues.
   - code: models/issues/label.go, lines 115 to 127, v28.0.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.010, 8 steps, 39.4 seconds.

## Q38. Will the repository issue-list API change its multi-label filter to "any", or gain an option to choose, in a coming release?

Outcome: Unknown

Answer: The sources do not say whether a future release will change the repository issue-list label filter to "any" or add a choice. Today (v28.0.0 and v28.4.0) that list still requires all selected labels, while the global issue search matches any label, and the v28.4.0 API description says "any", which does not match the code.

What was searched:
- facts --as-of v28.0.0 for issue list multi-label filter any (ids 74, 99, 532, 574, 575)
- facts --as-of v28.4.0 for issue list labels filter (only 3 facts, none about the filter)
- git diff v28.0.0 v28.4.0 -- routers/api/v1/repo/issue.go (label lookup changed to trimmed value; still uses required label IDs; no any/all option added)
- git grep labels at v28.4.0 in routers/api/v1/repo/issue.go (line 49-51 and 276-278 description says any; line 340-341 and IncludedLabelIDs show all-match in repo list; line 158-198 global search uses IncludedAnyLabelIDs)
- search doc "labels" --as-of v28.4.0 (no results)
- search "coming release any all label filter option" --source issue (only unrelated issues such as #3407, #22974, #25237; none about an any/all option)
- search "match any labels option issue list filter" --as-of v28.4.0 (only code at issue_label.go:363)
- search "labels any all filter" --source issue --as-of v28.4.0 (no results)

Evidence:

How it was found: stored facts, then text search, then code.
Cost: $0.007, 12 steps, 24.5 seconds.

## Q39. What is the longest label name Gitea accepts when it runs on MySQL or PostgreSQL?

Outcome: Unknown

Answer: The sources do not give a longest label name for MySQL or PostgreSQL. The code puts no size limit on the label name, and the running app (v28.0.0) accepted names of 50, 255 and 300 characters, but the database type it ran on is not recorded, so that run cannot stand in for MySQL or PostgreSQL. The web New Label form caps the name at 50 characters, while the API has no length check.

What was searched:
- python -m brain facts label name length maximum (no fact on label name length or column size)
- python -m brain search label name length MySQL PostgreSQL
- python -m brain search label name 255 characters long --source live
- python -m brain search VARCHAR 255 label name maximum length
- git grep at v28.0.0 for MaxSize and binding tags in label forms (services/forms/repo_form.go:398 Title MaxSize(50); modules/structs/issue_label.go:30 Name binding Required only)
- models/issues/label.go:85 Label.Name is a plain string with no size tag at v28.0.0
- git grep at v28.0.0 for VARCHAR and label length checks in models/issues, models/migrations, models/db (nothing for label Name)
- go.mod xorm v1.4.1 (default string column width not in captured sources)
- try --intent create labels with 50, 255 and 300 character names on v28.0.0 (evidence 610: all returned 201, stored in full; database type not observed)

Evidence:

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.010, 19 steps, 39.1 seconds.

## Q40. How many labels can a repository have before the label picker on an issue becomes noticeably slow?

Outcome: Unknown


What was searched:
- facts "label picker slow limit" (as of v28.0.0): no fact gives a label count or a slowdown threshold.
- search "label picker slow many labels" (all sources): only unrelated hits, such as issue #33190 (cache test "slow" message).
- search "label dropdown performance lag thousands of labels" --source issue: issue #36420 says a repo with many labels makes the label filter dropdown too long and overflow the viewport; it gives no count and no timing.
- search "label picker benchmark measured" --source live: no earlier live run measured picker speed.
- search "issue label sidebar dropdown limit number of labels" --source test: only correctness tests for label add/remove/list, no performance or size limit.
- git grep for the label selector template at v28.0.0 and v28.4.0: no match for the label selector template path.
- facts "label picker" as of v28.4.0: no label-count or speed fact.

Evidence:

How it was found: stored facts, then text search, then code.
Cost: $0.006, 7 steps, 16.0 seconds.

## Q41. When will the label sort order (exclusive order) become settable through the API?

Outcome: Needs a person

Answer: Neither the v28.0.0 nor the v28.4.0 code exposes the label sort order (exclusive_order) in the API: the create and edit label options have only name, exclusive, color, description and is_archived. The sort order can only be set in the web label form, which is in the code at both tags. No source in the notebook or the tracker gives a release or date for adding it to the API.

Question to ask a person: Is there a planned release or date for adding exclusive_order to the label create and edit API options, and if so which release is it targeted for?

Evidence:

How it was found: stored facts, then text search, then code.
Cost: $0.010, 17 steps, 24.8 seconds.

## Q42. Why does the repository issue-list API require all labels while the issue search API accepts any label? What was the original design reason?

Outcome: Unknown

Answer: The sources I could reach do not say why the repository issue list was built to require all selected labels while the global issue search matches any of them. What they do show, on v28.0.0 and in the v28.4.0 code, is that the two endpoints behave differently and users have reported the mismatch. Nothing captured records the original design decision, so the reason would have to come from the maintainers.

What was searched:
- facts for label filter with all/any/search (fact 627 and related facts 74, 532, 534, 574, 576)
- tracker issues for label filter and API multi-label behaviour (#16854, #31119, #36289, #3819, #27572, #40403)
- docs for label AND/OR matching (api-reference GET /repos/{owner}/{repo}/issues and GET /repos/issues/search, docs labels filtering-by-label)
- code at v28.0.0 and v28.4.0 for the repository issue list label filter and the global issue search label filter (routers/api/v1/repo/issue.go)
- git log -S and git log -L history of the label filter lines (only one squashed import commit, no design note)
- tracker and facts for by-design or intended-behaviour wording on label filters (no match)

Evidence:

How it was found: stored facts, then text search, then code.
Cost: $0.010, 17 steps, 27.9 seconds.

## Q43. What share of Gitea installations use scoped (exclusive) labels?

Outcome: Unknown


What was searched:
- python -m brain facts scoped exclusive label (as_of v28.0.0): scoped-label facts describe behavior only, no install-base figures
- python -m brain search scoped label installations share (all sources): only unrelated issue text, no install share
- python -m brain search exclusive labels usage telemetry: no usage statistics; only metrics issue #34325 (gitea_users metric) and #33190
- python -m brain search "scoped labels" telemetry analytics statistics: only changelog and issue entries for the feature, no counts
- python -m brain search instances using / census / how many / installs: no census or adoption data
- python -m brain search usage statistics metrics instance count: no per-instance feature usage numbers

Evidence:

How it was found: stored facts, then text search.
Cost: $0.004, 5 steps, 12.8 seconds.

## Q44. On the Labels page of a repository, what happens if I create a label with a name that is already used by another label there?

Outcome: Answered

Answer: Gitea does not stop you. Creating a repository label whose name matches an existing label in the same repository succeeds, and the repository ends up with two separate labels that share a name. I ran this on v28.0.0 and the second create returned 201, with both labels listed afterwards.

Evidence:
1. Creating a second label with the same name in the same repository succeeds (HTTP 201), and both labels are kept with their own IDs and colors.
   - evidence 615: tried in the running app, procedure:26, v28.0.0, screenshot work/screens/60ce045250.png. Excerpt: "Create two repository labels with the same name 'dupname' in one repo via API; record statuses, the second body, and the labels listed afterwards { "first_status": 201, "second_status": 201, "second_b..."
2. The Labels page form uses the same create function as the API and performs no name-uniqueness check, so the web form should also accept a duplicate name; this is from reading the code, and I did not click the form.
   - code: routers/web/repo/issue_label.go, lines 103 to 122, v28.0.0
3. The shared create function saves the label without checking whether the name already exists, and the same code is present in v28.4.0.
   - code: models/issues/label.go, lines 233 to 241, v28.0.0
   - code: models/issues/label.go, lines 233 to 241, v28.4.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.012, 14 steps, 43.3 seconds.

## Q45. On the issue list page, if I choose two labels in the label filter, which issues are listed? And what does the page address look like?

Outcome: Answered

Answer: With two labels picked in the repository issue list's Label filter, only issues carrying both labels are listed; in our v28.0.0 run, an issue with only one of them was left out. The address then carries the selected label IDs as a comma-separated labels parameter, for example issues?type=all&state=open&labels=112%2C113 when picked through the dropdown (the comma is shown encoded), or issues?labels=114,115 when typed directly. The global issue search API behaves differently and matches any one label, so do not use it as the reference for this screen.

Evidence:
1. On the repository issue list, selecting two labels shows only the issues that have both labels.
   - fact 574: On v28.0.0 the repository issue list returns only issues that have every given label. A live run with two labels returned only the issue carrying both. (from tried in the running app, procedure:1, v28.0.0, screenshot work/screens/b2071ed902.png. Excerpt: "Create two labels and three issues (alpha only, beta only, both). Compare results of per-repo issue list and global search with two labels, and the web label filter with two label IDs. { "label_ids":...")
   - evidence 619: tried in the running app, procedure:28, v28.0.0, screenshot work/screens/bfb385a25e.png. Excerpt: "Create alpha and beta labels with three issues (alpha only, beta only, both); open the issue list filtered by both label IDs in the labels query, as the Label filter builds it, and observe the page ad..."
2. After picking two labels from the Label filter dropdown, the address is the issue list path with a labels parameter holding both label IDs separated by a comma (shown as %2C).
   - evidence 618: tried in the running app, procedure:27, v28.0.0, screenshot work/screens/690e53142b.png. Excerpt: "Create two labels and issues (alpha only, beta only, both) in a fresh repo; on the issue list, pick label alpha then label beta from the Label filter dropdown; observe the page address after each pick..."
   - fact 143: Filtering by label B shows issue #2, and filtering by label A shows issue #1. (from screen, /labs-org/shop/issues#issue-list-label-filter, v28.0.0, screenshot evidence/screens/v28.0.0/issue-list-label-filter.png. Excerpt: "labs-org / shop Watching 1 Star 0 Code Issues 3 Packages Projects Wiki Settings Labels Milestones New Issue 3 Open 0 Closed Label Use alt + click/enter to exclude labels All labels No label A B dup ar...")
3. The web issue list passes every selected label ID as a required label, which is why both must be present.
   - code: routers/web/repo/issue_list.go, lines 449 to 449, v28.0.0
   - fact 575: The repository issue list passes the selected label IDs as required labels, so the query demands all of them. (from code, routers/api/v1/repo/issue.go:339-341, v28.0.0. Excerpt: "var labelIDs []int64 if splitted := strings.Split(ctx.FormString("labels"), ","); len(splitted) > 0 { labelIDs, err = issues_model.GetLabelIDsInRepoByNames(ctx, ctx.Repo.Repository.ID, splitted)")
4. The global issue search API matches issues with any one of the listed labels, so it gives a different result from the repository issue list for the same two labels.
   - fact 534: The global issue search API (labels given by name) returns issues having at least one of the listed labels. A live run on v28.0.0 returned all three issues for labels alpha and beta. (from tried in the running app, procedure:1, v28.0.0, screenshot work/screens/b2071ed902.png. Excerpt: "Create two labels and three issues (alpha only, beta only, both). Compare results of per-repo issue list and global search with two labels, and the web label filter with two label IDs. { "label_ids":...")

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.023, 31 steps, 139.5 seconds.

## Q46. After a repository is archived, does its Labels page still let me add, edit or delete labels?

Outcome: Answered

Answer: No. After a repository is archived, its Labels page still opens and lists the labels, but it no longer offers New Label, Edit or Delete, and the add, edit and delete requests from that page are refused with 404 Not Found. The same requests succeed on a repository that is not archived.

Evidence:
1. On an archived v28.0.0 repository the Labels page lists the existing labels but shows no New Label button and no Edit or Delete controls.
   - evidence 621: tried in the running app, procedure:29, v28.0.0, screenshot work/screens/d0e63c4751.png. Excerpt: "After archiving a repo, does the Labels page still show New Label, Edit and Delete, and do web label form posts (new, edit, delete) succeed? { "create_repo_status": 201, "repo": "seedadmin/arch-labels..."
2. Posting new, edit and delete label requests to an archived v28.0.0 repository returns 404, while the same requests on an unarchived control repository return 200.
   - evidence 621: tried in the running app, procedure:29, v28.0.0, screenshot work/screens/d0e63c4751.png. Excerpt: "After archiving a repo, does the Labels page still show New Label, Edit and Delete, and do web label form posts (new, edit, delete) succeed? { "create_repo_status": 201, "repo": "seedadmin/arch-labels..."
   - evidence 622: tried in the running app, procedure:30, v28.0.0, screenshot work/screens/0ec1a1a855.png. Excerpt: "Control: same Labels page and web label posts on a NOT archived repo, csrf from cookie { "repo": "seedadmin/ctrl-labels-1796400853", "labels_page_has_new_label_text": true, "edit_buttons_count": 2, "d..."
3. The refusal comes from the archived-repository guard on the repository label routes, which answers not found for archived repositories.
   - code: routers/web/web.go, lines 1420 to 1424, v28.0.0
   - code: services/context/repo.go, lines 136 to 142, v28.0.0
   - code: routers/web/web.go, lines 1355 to 1443, v28.0.0
4. The label list template hides the Edit control when the repository is archived.
   - code: templates/repo/issue/labels/label_list.tmpl, lines 30 to 30, v28.0.0

How it was found: stored facts, then text search, then code, then tried it in the app.
Cost: $0.013, 11 steps, 67.4 seconds.

