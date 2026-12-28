# Working on WonkWorks

A PS Vita store app in C, fed by an SQL database. Read `docs/GUIDE.md` first. The owner edits files by hand
and is a beginner: `docs/EDIT-BY-HAND.md` is his guide.

1. **Projects live in `store/projects.sql`.** Never edit `public/` or `data/catalog.txt` by hand: run `python3 tools/store_db.py`.
2. The SQL must stay standard: it has to load in SQLite and in PostgreSQL.
3. The app's catalog uses Portuguese words from the original store. Only `tools/store_db.py` knows them.
4. Never publish game data, keys, passwords or private names. Only list files Wonka15 may share.
5. Don't connect the app to WolffsRoom's servers, IDs or folders. `tests/check_vpk.py` checks this.
6. The app must never delete another app. Its updater only replaces itself.
7. Keep the credit to WolffsRoom in the README, the app and the website, and keep the GPLv3 license.
8. Before a commit: `python3 tools/store_db.py`, then every `tests/test_*.py` must pass.
9. Every file starts with 🟢 `HOW IT WORKS`. Add 🟣 `BEGINNER TIP` where something is safe to change and 🔴 `DEBUG` where it
   breaks easily. English only, plain words, short sentences.
10. When a file, name or rule changes, update `docs/EDIT-BY-HAND.md` and the text to paste in `docs/ASK-AN-AI.md` too.
