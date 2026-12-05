"""The fixed words the notebook uses, so facts from different sources line up.

Reads: nothing. Writes: nothing. Imported by db.py, extract.py and the capture files.
New words are added here on purpose, never invented by the model.
"""

RELEASES = ["v28.0.0", "v28.4.0"]  # oldest first: R1, then R2

# Kinds of things a fact can be about, and where each one's canonical name comes from.
NODE_KINDS = {
    "feature": "one of FEATURES below",
    "endpoint": "METHOD and full path from the API reference, e.g. 'POST /repos/{owner}/{repo}/labels'",
    "screen": "a web page, by URL pattern, e.g. '/{owner}/{repo}/labels'",
    "code": "a function or method, as 'path/file.go:Name'",
    "test": "a test function, as 'path/file_test.go:TestName'",
    "doc": "a documentation section, as 'page#section'",
    "issue": "a tracker issue, as '#12345'",
    "pull": "a pull request, as '#12345'",
}

# The label feature area, split into parts a user would name.
FEATURES = [
    "label management",        # create, edit, delete labels
    "scoped label",            # names with '/', exclusive within a scope
    "organization label",      # labels shared by every repo of an organization
    "label set",               # predefined labels offered when a repo is created
    "archived label",
    "issue label assignment",  # add, replace, remove labels on an issue or pull request
    "label filter",            # filtering issue lists by label
    "label display",           # how labels look and are ordered
]

# Relationships. "says" carries a plain statement in fact.value; the others link two nodes.
PREDICATES = {
    "says": "the evidence states this about the subject (statement in value)",
    "part_of": "endpoint, screen or code belongs to a feature",
    "handled_by": "endpoint or screen is served by this code",
    "calls": "code calls code",
    "tested_by": "code or endpoint is exercised by this test",
    "documented_in": "feature or endpoint is described in this doc section",
    "reported_in": "feature or endpoint is the subject of this issue",
    "fixed_by": "issue was fixed by this pull request",
}

# Whom to believe about what the product does: a starting confidence per source.
# When a second, different source agrees, add AGREEMENT_BONUS (capped at 0.99).
SOURCE_CONFIDENCE = {
    "human": 1.0,   # a person's correction
    "live": 0.9,    # seen by trying it in the running app
    "ui": 0.9,      # read from a captured screen of the running app
    "test": 0.8,    # asserted by the product's own tests
    "code": 0.7,    # read from the source
    "doc": 0.6,     # claimed by documentation
    "search": 0.5,  # a note that we looked and found nothing
    "issue": 0.4,   # claimed in a bug report or its discussion
}
AGREEMENT_BONUS = 0.05
