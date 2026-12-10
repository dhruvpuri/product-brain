-- The notebook's tables. Only brain/db.py runs SQL against them.

-- evidence: one captured piece of a source, stored exactly as captured.
CREATE TABLE IF NOT EXISTS evidence (
  id          INTEGER PRIMARY KEY,
  source      TEXT NOT NULL CHECK (source IN ('doc','ui','code','test','issue','live','human','search')),
  locator     TEXT NOT NULL,   -- where a person can check it: URL, path:lines, issue number, screenshot path
  release     TEXT NOT NULL,   -- release it was captured at, e.g. 'v28.0.0'
  sha256      TEXT NOT NULL,   -- fingerprint of text, used to detect change between releases
  text        TEXT NOT NULL,   -- the captured text (for a screenshot: the page's visible text)
  file        TEXT,            -- screenshot or snapshot file, if there is one
  captured_at TEXT NOT NULL,
  UNIQUE (source, locator, release)
);

-- node: a named thing facts are about. Kinds are fixed in brain/vocab.py.
CREATE TABLE IF NOT EXISTS node (
  id   INTEGER PRIMARY KEY,
  kind TEXT NOT NULL,
  name TEXT NOT NULL,          -- canonical name, e.g. 'POST /repos/{owner}/{repo}/labels'
  UNIQUE (kind, name)
);

-- fact: subject --predicate--> object, or subject --says--> value.
-- Every fact points at the evidence it was read from and quotes it.
CREATE TABLE IF NOT EXISTS fact (
  id             INTEGER PRIMARY KEY,
  subject_id     INTEGER NOT NULL REFERENCES node(id),
  predicate      TEXT NOT NULL,                 -- fixed list in brain/vocab.py
  object_id      INTEGER REFERENCES node(id),   -- set for links between things
  value          TEXT,                          -- set for plain statements ('says')
  quote          TEXT NOT NULL,                 -- exact words found in the evidence text
  evidence_id    INTEGER NOT NULL REFERENCES evidence(id),
  confidence     REAL NOT NULL,                 -- rule in brain/vocab.py
  valid_from     TEXT NOT NULL,                 -- first release the fact holds for
  valid_to       TEXT,                          -- release at which it stopped holding (it still answers for earlier releases); NULL = still true
  last_verified  TEXT NOT NULL,                 -- newest release at which it was re-checked
  status         TEXT NOT NULL CHECK (status IN ('active','retired','not_found')),
  origin         TEXT NOT NULL CHECK (origin IN ('build','live','human')),
  conflicts_with INTEGER REFERENCES fact(id),   -- a fact from another source that disagrees
  created_at     TEXT NOT NULL
);
-- status 'not_found' is how the notebook records "looked and found nothing":
-- its evidence row (source 'search') lists what was searched. No row at all means "never looked".

-- procedure: a live investigation script that worked and can be replayed without the model.
CREATE TABLE IF NOT EXISTS procedure (
  id              INTEGER PRIMARY KEY,
  intent          TEXT NOT NULL,    -- what the script finds out, in plain words
  script          TEXT NOT NULL,    -- the script text itself
  uses            INTEGER NOT NULL DEFAULT 1,
  last_ok_release TEXT NOT NULL,
  created_at      TEXT NOT NULL
);

-- Full-text search over evidence text: the text index, and the image index (screenshots are searched by page text).
CREATE VIRTUAL TABLE IF NOT EXISTS evidence_fts USING fts5(text, content='evidence', content_rowid='id');

CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);   -- e.g. current_release
