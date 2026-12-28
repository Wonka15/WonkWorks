-- 🟢 HOW IT WORKS: the shape of the store's database. Each CREATE TABLE is one table, like one sheet in a spreadsheet.
-- The projects themselves are in projects.sql. tools/store_db.py loads both files and makes the store from them.
-- 🟣 BEGINNER TIP: this is plain, standard SQL. It runs in SQLite (used here) and in PostgreSQL, without changes.
-- 🔴 DEBUG: the CHECK rules stop bad data. If a build fails, the message names the rule that was broken.

-- The tabs of the store.
CREATE TABLE category (
  id    TEXT PRIMARY KEY,
  name  TEXT NOT NULL
);

-- One row for every game, app or news post.
CREATE TABLE project (
  slug         TEXT PRIMARY KEY CHECK (length(slug) BETWEEN 2 AND 40),
  title        TEXT NOT NULL,
  category     TEXT NOT NULL REFERENCES category (id),
  -- Only for the apps tab: app, tool, mod or plugin. Only for the journal tab: news or review.
  kind         TEXT NOT NULL DEFAULT '' CHECK (kind IN ('', 'app', 'tool', 'mod', 'plugin', 'news', 'review')),
  -- Where it stands: doing, done, next, or others for a project led by somebody else.
  stage        TEXT NOT NULL DEFAULT 'doing' CHECK (stage IN ('doing', 'done', 'next', 'others')),
  tagline      TEXT NOT NULL,             -- The small line above the title.
  status       TEXT NOT NULL,             -- A few words, such as "Playable" or "Testing".
  summary      TEXT NOT NULL,             -- One or two sentences for the card.
  about        TEXT NOT NULL,             -- The first paragraph on its page.
  progress     INTEGER CHECK (progress BETWEEN 0 AND 100),  -- Leave it out (NULL) to hide the bar.
  author       TEXT NOT NULL,
  featured     INTEGER NOT NULL DEFAULT 0 CHECK (featured IN (0, 1)),  -- The big one on the home screen.
  published_on DATE NOT NULL,
  updated_on   DATE,
  sort_order   INTEGER NOT NULL DEFAULT 100   -- Small numbers come first.
);

-- Things the Vita can download. A project can have none, one or several.
CREATE TABLE download (
  project          TEXT NOT NULL REFERENCES project (slug),
  position         INTEGER NOT NULL DEFAULT 1,
  kind             TEXT NOT NULL CHECK (kind IN ('vpk', 'file')),  -- vpk installs itself. file goes to ux0:Downloads.
  name             TEXT NOT NULL,
  version          TEXT NOT NULL,         -- For a VPK use the same number as its bubble, such as 0.31.
  url              TEXT NOT NULL CHECK (url LIKE 'https://%'),
  file_name        TEXT NOT NULL,
  size_bytes       INTEGER NOT NULL CHECK (size_bytes > 0),
  title_id         TEXT CHECK (title_id IS NULL OR length(title_id) = 9),
  needs_game_files INTEGER NOT NULL DEFAULT 0 CHECK (needs_game_files IN (0, 1)),
  help_url         TEXT NOT NULL DEFAULT '',
  PRIMARY KEY (project, position),
  CHECK (kind <> 'vpk' OR title_id IS NOT NULL)
);

-- The text of a page, in order. section is a heading, text a paragraph, bullet a list item.
CREATE TABLE page_text (
  project   TEXT NOT NULL REFERENCES project (slug),
  position  INTEGER NOT NULL,
  kind      TEXT NOT NULL CHECK (kind IN ('section', 'text', 'bullet')),
  body      TEXT NOT NULL,
  PRIMARY KEY (project, position)
);

-- The little fact box: Engine | Godot 4, Players | 2 online...
CREATE TABLE fact (
  project   TEXT NOT NULL REFERENCES project (slug),
  position  INTEGER NOT NULL,
  label     TEXT NOT NULL,
  detail    TEXT NOT NULL,
  PRIMARY KEY (project, position)
);

CREATE TABLE link (
  project   TEXT NOT NULL REFERENCES project (slug),
  position  INTEGER NOT NULL,
  label     TEXT NOT NULL,
  url       TEXT NOT NULL CHECK (url LIKE 'https://%'),
  PRIMARY KEY (project, position)
);

-- Pictures, saved in store/images. position 0 is the cover. The others are screenshots.
CREATE TABLE picture (
  project   TEXT NOT NULL REFERENCES project (slug),
  position  INTEGER NOT NULL CHECK (position BETWEEN 0 AND 16),
  file_name TEXT NOT NULL,
  PRIMARY KEY (project, position)
);

-- A ready-made question: "what can people download right now?"  Try:  SELECT * FROM ready_to_install;
CREATE VIEW ready_to_install AS
SELECT p.title, d.version, d.kind, d.size_bytes / 1000000 AS megabytes, d.url
FROM project p JOIN download d ON d.project = p.slug
ORDER BY p.sort_order, d.position;
