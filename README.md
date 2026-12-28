# WonkasInc

A free, open source store for the PS Vita, for the ports, games and projects of [Wonka15](https://github.com/Wonka15).

> [!NOTE]
> New: this has **not been confirmed on a real Vita yet**. Made with AI help (Claude).

## Install it on a Vita

1. Get `WonkasInc.vpk` from [Releases](../../releases/latest). No release yet? Use the newest **Build the Vita app** run
   under [Actions](../../actions/workflows/vpk.yml) (you need to be signed in to GitHub).
2. Copy it to the Vita and install it with VitaShell. It asks for extended permissions, because a store installs apps.
3. Open it. Press **Triangle** to look for new things.

It has its own bubble, folder and updater, separate from Wolff's Store.

## Add a project (works from a phone)

Everything in the store is in **[store/projects.sql](store/projects.sql)**.

1. Upload a cover picture to [store/images](store/images). Wide ones work best, such as 1024 x 576.
2. Open [store/projects.sql](store/projects.sql) and press the pencil.
3. Copy a project's rows, give them a new `slug`, and change the text.
4. Commit to `main`. The **Update the store** run then updates the catalog. No new VPK is needed.

If something is wrong, that run turns red, says what to fix, and the store stays as it was.

**For something the Vita installs**, add a `download` row. The link has to start the download directly, such as a file in
a GitHub release. `size_bytes` must match the file, and `title_id` is the game's 9-character ID. **Only share files you
are allowed to share, and never a game's own data.**

## The database

[SQL](store/schema.sql) is the language most databases speak, Oracle's too. A database is a set of tables with rules, and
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
| `tools/make_art.py` | Draws the logo, bubble art, start-up letters and music |
| `public/` | Made by GitHub. Don't edit it by hand |
| `src/`, `updater/` | The Vita app, in C |

**The website** needs one setting, once: Settings > Pages > Source > **GitHub Actions**. Then run **Website** under Actions.

**A new version of the app:** raise `WS_FILE_VERSION` and `WS_SFO_VERSION` in `CMakeLists.txt`, then push a tag with the
same number, such as `v1.0.1`.

## Credits and license

Built on **[Wolff's Store](https://github.com/WolffsRoom/WolffsStore) by WolffsRoom**, who made the app this is based on.
Changed for WonkasInc in December 2026: name, art, music, colors, catalog, database, and no connection to WolffsRoom's
services.

Free software under the [GPLv3](LICENSE), like the original. Font licenses are in `assets/fonts`.
