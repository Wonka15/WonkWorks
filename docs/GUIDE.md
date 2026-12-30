# How WonkWorks works

How the parts of the store fit together. [Back to the front page](../README.md).

To add or change a project, see [Change it by hand](EDIT-BY-HAND.md). To get help from a chat, see [Ask any AI](ASK-AN-AI.md).

## The database

[SQL](../store/schema.sql) is the language most databases speak, Oracle's too. A database is a set of tables with rules, and
SQL is how you fill them and ask them questions:

```
python3 tools/store_db.py --ask "SELECT title, status FROM project WHERE stage = 'doing'"
```

| Open source database | Used here for |
| --- | --- |
| **SQLite** | The store. The whole database is a file, so there is no server to pay for or protect |
| **PostgreSQL** | The big one, in the same class as Oracle. Changes are also loaded into it, to prove the store could move there |

You would need PostgreSQL if the store gets accounts, comments or ratings, because then many people write to it at once.

## How it fits together

```
store/projects.sql  ->  SQLite  ->  public/store.json + pictures  ->  the Vita app
                                ->  public/index.html              ->  the website
```

| Where | What |
| --- | --- |
| `store/` | The database: `schema.sql` tables, `projects.sql` your projects, `images/` covers |
| `tools/store_db.py` | Turns the database into the store |
| `tools/qr.py` | Makes the QR codes. A project with a link called `Play` gets one, in the app and on the website |
| `tools/make_art.py` | Draws the logo, bubble art, start-up letters and the candy factory |
| `tools/make_music.py` | Writes the store's songs. Every note is in there |
| `public/` | Made by GitHub. Don't edit it by hand |
| `src/`, `updater/` | The Vita app, in C |

**The website** needs one setting, once: Settings > Pages > Source > **GitHub Actions**. Then run **Website** under Actions.

**A new version of the app:** raise `WS_FILE_VERSION` and `WS_SFO_VERSION` in `CMakeLists.txt`, then push a tag with the
same number, such as `v1.0.1`.

## Changing the look

The glass is a navy wallpaper with small see-through pictures stretched over it: a pane, a bright rim and a shadow. There
is no live blur, so it stays light for the Vita.

| To change | Edit |
| --- | --- |
| The light behind the glass, the logo, icons and letters | `LIGHTS` and the rest of `tools/make_art.py`, then run it |
| The app's colors | `src/gfx.h` |
| How see-through the glass is | `glass_rect` in `src/glass.c` |
| The website's colors | `web_page` in `tools/store_db.py` |
