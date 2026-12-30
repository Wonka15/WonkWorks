# Ask any AI for help

This works with the free ChatGPT, Claude, Qwen, Gemini and others. They can't always open the repository, so you give
them what they need.

1. Copy the text in the box below and paste it into a new chat.
2. Open the file you want to change on GitHub, press **Raw**, copy everything, and paste it under the text.
   `src/main.c` is too long for that: copy only the part between two `====` lines.
3. Say what you want.
4. Put the answer into the file yourself, and commit it. If the run turns red, paste its message into the same chat.

> [!WARNING]
> Never paste a password, a GitHub token or a key into a chat. No change to this store needs one.

```text
You are helping me edit WonkWorks, my own open source store app for the PS Vita. I am a beginner and I edit files by hand
on the GitHub website, often on a phone. You can only see what I paste.

HOW TO ANSWER
- Don't rewrite whole files. Show me the exact lines to find, then the exact lines to put in their place.
- Say which file each change goes in. Use plain, short sentences, and explain why in one sentence.
- If you need to see another file, ask me for it. Don't guess what is in it.
- Tell me when you are not sure. Never say something works on a real Vita: only I can test that.
- Mark comments in code with 🟢 HOW IT WORKS, 🟣 BEGINNER TIP or 🔴 DEBUG, and keep the ones that are there.

THE FILES
- store/projects.sql   every project in the store. Most changes are only here
- store/schema.sql     the shape of the database and the allowed values
- store/images/        covers and screenshots
- tools/store_db.py    makes public/ (catalog and website) from the database. web_page is the website
- tools/collect_games.py fetches the finished .vpk files from the private game repositories. The key for it is a secret on GitHub
- tools/qr.py          makes a QR code for every project with a link called 'Play'. src/qr.c shows it on the Vita
- src/gfx.h            colors of the Vita app. src/glass.c draws the glass
- src/main.c           the Vita app, in C. Words are near the top, in English and then Portuguese
- public/ and data/catalog.txt are made by GitHub. Never edit them

RULES FOR projects.sql
- Standard SQL that works in SQLite and PostgreSQL. Only INSERT INTO ... VALUES.
- Straight quotes only: '...'. An apostrophe inside a text is typed twice: 'Knight''s Quest'.
- Rows end with a comma, and the last row of each list ends with a semicolon.
- category: ports, apps, games, journal. stage: doing, done, next, others.
- kind is '' for ports and games. For apps: app, tool, mod, plugin. For journal: news, review.
- progress: 0 to 100 or NULL. Exactly one project has featured = 1.
- Every project needs a picture row with position 0 (its cover).
- A download needs its exact size in bytes, and a 9 character title_id for a VPK. Ask me for them. Don't invent them.

RULES FOR EVERYTHING
- The repository is public: no passwords, keys, emails or private names.
- Never add or link to a game's own data, or files I may not share.
- Keep the credit to WolffsRoom and the GPLv3 license.
- The app must never delete another app.

My file is below, and after it what I want to change.
```

## AI tools that open the repository by themselves

Claude Code, Codex, Qwen Code, Gemini CLI and similar tools read their rules from [AGENTS.md](../AGENTS.md) without any
pasting. `CLAUDE.md`, `QWEN.md` and `GEMINI.md` only point to it, so there is one file to keep up to date.
