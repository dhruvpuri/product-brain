# A person corrects the brain

Question asked both times: Is a slash in a label's name enough to make it a scoped (exclusive) label?

## What the brain held

Fact 134 came from the help text on the New Label screen and said: The Exclusive option is described as making a scope/item label mutually exclusive with other scope/ labels.

The statement quotes the screen faithfully, but it is misleading: a name like scope/item does not make a label exclusive by itself, the Exclusive option has to be ticked as well. A reader (or an agent) can take the help text to mean that the slash is enough. Context the brain gave for 'scoped label' before the correction:

```
{
  "as_of": "v28.4.0",
  "budget": 300,
  "tokens_used": 288,
  "facts": [
    {
      "id": 130,
      "predicate": "says",
      "statement": "organization label: The labels page shows an organization-level label section stating that these labels can be used with all repositories under the organization.",
      "source": "ui",
      "confidence": 0.9,
      "valid_from": "v28.0.0",
      "valid_to": null,
      "locator": "/labs-org/shop/labels#repo-labels"
    },
    {
      "id": 131,
      "predicate": "says",
      "statement": "organization label: The organization-level label dup is listed with 0 open issues or pull requests.",
      "source": "ui",
      "confidence": 0.9,
      "valid_from": "v28.0.0",
      "valid_to": null,
      "locator": "/labs-org/shop/labels#repo-labels"
    },
    {
      "id": 132,
      "predicate": "part_of",
      "statement": "/{owner}/{repo}/labels part_of organization label",
      "source": "ui",
      "confidence": 0.9,
      "valid_from": "v28.0.0",
      "valid_to": null,
      "locator": "/labs-org/shop/labels#repo-labels"
    },
    {
      "id": 133,
      "predicate": "says",
      "statement": "label management: The New Label form includes fields for Name, Exclusive, Description and Color, with Save and Cancel buttons.",
      "source": "ui",
      "confidence": 0.9,
      "valid_from": "v28.0.0",
      "valid_to": null,
      "locator": "/labs-org/shop/labels#new-label-form"
    }
  ]
}
```

## What the person corrected

A QA lead replaced fact 134 with: A slash in the name is not enough. A label is exclusive only when its Exclusive option is ticked.

The old fact is retired, not deleted. The correction is stored as a person's correction, which outranks every other source.

```
{
  "retired": 134,
  "new_fact": 600,
  "by": "QA lead"
}
```

## What it holds now

```
{
  "as_of": "v28.4.0",
  "budget": 300,
  "tokens_used": 288,
  "facts": [
    {
      "id": 600,
      "predicate": "says",
      "statement": "label management: A slash in the name is not enough. A label is exclusive only when its Exclusive option is ticked.",
      "source": "human",
      "confidence": 1.0,
      "valid_from": "v28.4.0",
      "valid_to": null,
      "locator": "correction of fact:134 by QA lead (d6a73c90)"
    },
    {
      "id": 130,
      "predicate": "says",
      "statement": "organization label: The labels page shows an organization-level label section stating that these labels can be used with all repositories under the organization.",
      "source": "ui",
      "confidence": 0.9,
      "valid_from": "v28.0.0",
      "valid_to": null,
      "locator": "/labs-org/shop/labels#repo-labels"
    },
    {
      "id": 131,
      "predicate": "says",
      "statement": "organization label: The organization-level label dup is listed with 0 open issues or pull requests.",
      "source": "ui",
      "confidence": 0.9,
      "valid_from": "v28.0.0",
      "valid_to": null,
      "locator": "/labs-org/shop/labels#repo-labels"
    },
    {
      "id": 132,
      "predicate": "part_of",
      "statement": "/{owner}/{repo}/labels part_of organization label",
      "source": "ui",
      "confidence": 0.9,
      "valid_from": "v28.0.0",
      "valid_to": null,
      "locator": "/labs-org/shop/labels#repo-labels"
    }
  ]
}
```

## The two answers

The first answer was already right. The agent did not rely on fact 134; it read the code (a label that is not exclusive has no scope) and said no. So this demonstration shows the correction being stored and cited, not a wrong answer being fixed: after it, the answer cites the person's correction (fact 600) first and the code second.

### Before the correction

Answer (answered): No. A slash in the name only gives a label a scope name; the label also needs the Exclusive option turned on before the app treats it as an exclusive scoped label. Without that option, the app ignores the slash for the one-label-per-scope rule.

Cites:
- A slash in the name is not enough; the label must also have the Exclusive flag set, because the scope is empty for any label that is not exclusive.
  - fact 227: A label that is not exclusive has no scope. (from code, models/issues/label.go:184-194, v28.0.0. Excerpt: "// ExclusiveScope returns scope substring of label name, or empty string if none exists func (l *Label) ExclusiveScope() string { if !l.Exclusive { return "" } scope, name, found := strings.CutLast(l....")
  - code: models/issues/label.go, lines 184 to 194, v28.0.0
- Without the Exclusive flag, adding one label does not remove other labels that share the same scope, because the removal code skips labels that have no exclusive scope.
  - fact 151: The code skips removal when the label has no exclusive scope. (from code, models/issues/issue_label.go:62-83, v28.0.0. Excerpt: "// Remove all issue labels in the given exclusive scope func RemoveDuplicateExclusiveIssueLabels(ctx context.Context, issue *Issue, label *Label, doer *user_model.User) (err error) { scope := label.Ex...")
  - code: models/issues/issue_label.go, lines 62 to 83, v28.0.0
- The documentation says the scope of a label is set by its last slash, but the code only derives that scope when Exclusive is on, so a slash-only label has no scope in behaviour.
  - code: models/issues/label.go, lines 184 to 194, v28.0.0

Cost: $0.005, 7 steps, 30.2 seconds.

### After the correction

Answer (answered): No. A slash in the name only sets the scope part; the label is exclusive only when its Exclusive option is ticked. Without that option the label has no scope and behaves like a regular label, so adding it does not remove other labels.

Cites:
- A slash in the name is not enough; a label is exclusive (scoped) only when its Exclusive option is ticked.
  - fact 600: A slash in the name is not enough. A label is exclusive only when its Exclusive option is ticked. (from a person's correction, correction of fact:134 by QA lead (d6a73c90), v28.4.0. Excerpt: "A slash in the name is not enough. A label is exclusive only when its Exclusive option is ticked.")
- In the current code, a label that is not exclusive has no scope, even if its name contains a slash.
  - code: models/issues/label.go, lines 184 to 194, v28.4.0
- Only exclusive labels trigger removal of other labels sharing their scope.
  - code: models/issues/issue_label.go, lines 62 to 83, v28.4.0

Cost: $0.004, 6 steps, 23.4 seconds.
