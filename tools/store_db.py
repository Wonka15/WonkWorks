#!/usr/bin/env python3
"""🟢 HOW IT WORKS: turns the database into the store.
   store/schema.sql + store/projects.sql  ->  a SQLite database  ->  public/ (what the Vita downloads)
                                                                 ->  data/catalog.txt (used when there is no internet)

  python3 tools/store_db.py                 build everything
  python3 tools/store_db.py --check         only check that public/ is up to date
  python3 tools/store_db.py --links         also check that every download exists and has the right size
  python3 tools/store_db.py --ask "SELECT title, status FROM project"     ask the database a question

🟣 BEGINNER TIP: you never edit public/ by hand. Edit store/projects.sql, and GitHub runs this for you.
🔴 DEBUG: a mistake in projects.sql is shown with its line number. sql_help.py finds the common typing mistakes."""
import argparse
import hashlib
import html
import io
import json
import os
import pathlib
import sqlite3
import sys
import urllib.request

from PIL import Image

import qr
import sql_help

ROOT = pathlib.Path(__file__).resolve().parent.parent
STORE, PUBLIC = ROOT / "store", ROOT / "public"
COVER, SHOT = (512, 288), (480, 272)

# The app was written in Portuguese, so its data uses Portuguese words. These tables translate ours.
CATEGORY = {"ports": "ports", "apps": "ferramentas", "games": "traducoes", "journal": "journal"}
KIND = {"app": "apps", "tool": "ferramentas", "mod": "modificacoes", "plugin": "plugins", "news": "news", "review": "reviews", "": ""}
STAGE = {"doing": 0, "done": 1, "next": 2, "others": 3}
TEXT = {"section": "sec", "text": "para", "bullet": "item"}


def stop(message, line=None):
    """Shows a mistake and stops. On GitHub it also marks the line in store/projects.sql in red."""
    where = f"store/projects.sql, line {line}: " if line else ""
    if os.environ.get("GITHUB_ACTIONS"):
        print(f"::error file=store/projects.sql,line={line or 1}::{message}")
    sys.exit(where + message)


def open_database(path=":memory:"):
    """Loads both SQL files into a fresh database. Any rule that is broken stops here."""
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript((STORE / "schema.sql").read_text(encoding="utf-8"))
    sql = (STORE / "projects.sql").read_text(encoding="utf-8")
    mistakes = sql_help.typing_mistakes(sql)
    if mistakes:
        stop(mistakes[0][1], mistakes[0][0])
    # One order at a time, so a mistake can be pinned to the list it is in.
    part, start = "", 1
    for number, line in enumerate(sql.splitlines(True), 1):
        if not part.strip():
            part, start = "", number
        part += line
        if sqlite3.complete_statement(part):
            try:
                db.execute(part)
            except sqlite3.Error as error:
                first = next((start + i for i, text in enumerate(part.splitlines()) if text.startswith("INSERT")), start)
                stop(f"in the list that starts here: {sql_help.rule(error)}", first)
            part = ""
    if [piece for text in part.splitlines() for piece in sql_help.pieces(text)[0]]:
        stop("the last row of the file must end with ;", number)
    db.commit()
    for table, row_id, parent, _ in db.execute("PRAGMA foreign_key_check").fetchall():
        column = "category" if parent == "category" else "project"
        name = db.execute(f"SELECT {column} FROM {table} WHERE rowid = ?", (row_id,)).fetchone()[0]
        known = ", ".join(row[0] for row in db.execute(f"SELECT {'id' if parent == 'category' else 'slug'} FROM {parent}"))
        stop(f"there is no {parent} called '{name}'. These exist: {known}", sql_help.line_of(sql, name))
    if db.execute("SELECT count(*) FROM project WHERE featured = 1").fetchone()[0] != 1:
        stop("exactly one project must have featured = 1. It is the big one on the home screen")
    for name, slug in db.execute("SELECT file_name, project FROM picture").fetchall():
        if not (STORE / "images" / name).is_file():
            stop(f"the picture '{name}' is not in store/images. Upload it there, or check the spelling (capitals count)", sql_help.line_of(sql, name))
    for (slug,) in db.execute("SELECT slug FROM project WHERE slug NOT IN (SELECT project FROM picture WHERE position = 0)").fetchall():
        stop(f"'{slug}' has no cover. Add a row to the picture list with number 0", sql_help.line_of(sql, slug))
    return db


def rows(db, table, slug):
    return db.execute(f"SELECT * FROM {table} WHERE project = ? ORDER BY position", (slug,)).fetchall()


def picture(slug, name, kind, size, files):
    """Crops a picture to the size the Vita shows, and names it after its contents so an old copy is never shown."""
    image = Image.open(STORE / "images" / name).convert("RGB")
    scale = max(size[0] / image.width, size[1] / image.height)
    image = image.resize((max(size[0], round(image.width * scale)), max(size[1], round(image.height * scale))), Image.LANCZOS)
    left, top = (image.width - size[0]) // 2, (image.height - size[1]) // 2
    image = image.crop((left, top, left + size[0], top + size[1]))
    data = io.BytesIO()
    image.save(data, "PNG")
    mark = hashlib.sha256(image.tobytes()).hexdigest()[:8]
    path = f"store/{slug}/{kind}-{mark}.png"
    files[path] = data.getvalue()
    return path


def app_project(db, p, files):
    """One project, in the words the Vita app understands."""
    slug = p["slug"]
    pictures = rows(db, "picture", slug)
    if not pictures or pictures[0]["position"] != 0:
        sys.exit(f"{slug} needs a cover: a picture row with position 0.")
    links = [[r["label"], r["url"]] for r in rows(db, "link", slug)]
    downloads = []
    for d in rows(db, "download", slug):
        downloads.append({"tipo": "vpk" if d["kind"] == "vpk" else "arquivo", "nome": d["name"], "url": d["url"], "versao": d["version"],
                          "arquivo": d["file_name"], "instrucoes": d["help_url"], "tamanho": d["size_bytes"],
                          "precisa_dados": bool(d["needs_game_files"]), "titleids": [d["title_id"]] if d["title_id"] else []})
    words = {"titulo": p["title"], "tag": p["tagline"], "status": p["status"], "resumo": p["summary"], "chamada": p["summary"],
             "sobre": p["about"], "blocos": [[TEXT[t["kind"]], t["body"]] for t in rows(db, "page_text", slug)],
             "ficha": [["Status", p["status"]]] + [[f["label"], f["detail"]] for f in rows(db, "fact", slug)], "links": links}
    out = {"slug": slug, "cat": CATEGORY[p["category"]], "subcategoria": KIND[p["kind"]], "grupo": STAGE[p["stage"]], "data": p["published_on"],
           "atualizado_em": p["updated_on"] or "", "destaque": bool(p["featured"]), "autor": p["author"], "pt": words, "en": words,
           "capa": picture(slug, pictures[0]["file_name"], "cover", COVER, files),
           "capturas": [picture(slug, r["file_name"], f"shot{r['position']}", SHOT, files) for r in pictures[1:]], "downloads": downloads}
    # A game with a 'Play' link runs in a browser, so it gets a QR code for phones.
    play = next((url for label, url in links if label == "Play"), None)
    if play:
        out["qr"], out["qr_url"] = qr.short(play), play
    if p["progress"] is not None:
        out["progresso"] = p["progress"]
    if downloads:
        out["novidade"] = "Update" if p["updated_on"] else "Release"
    return out


def offline_catalog(projects):
    """The small copy inside the VPK, for the first start without internet. One "name<tab>value" per line."""
    lines = []

    def put(key, value):
        lines.append(f"{key}\t{str(value).replace(chr(9), ' ').replace(chr(10), ' ')}")

    for p in projects:
        put("post", p["slug"]), put("cat", p["cat"]), put("subcat", p["subcategoria"]), put("group", p["grupo"]), put("date", p["data"])
        if p["destaque"]:
            put("feat", 1)
        if "progresso" in p:
            put("progress", p["progresso"])
        if "qr" in p:
            put("qr", p["qr"]), put("qr_url", p["qr_url"])
        for language in ("en", "pt"):
            w = p[language]
            for key, name in (("title", "titulo"), ("tag", "tag"), ("status", "status"), ("desc", "resumo"), ("feature_text", "chamada"), ("about", "sobre")):
                put(f"{key}.{language}", w[name])
            for kind, body in w["blocos"]:
                put(f"{kind}.{language}", body)
            for label, detail in w["ficha"]:
                put(f"info.{language}", f"{label}|{detail}")
            for label, url in w["links"]:
                put(f"link.{language}", f"{label}|{url}")
        put("shots", 0), put("end", "")
    return ("\n".join(lines) + "\n").encode("latin-1", "replace")


def web_page(db, projects):
    """A simple page with the same projects, for phones and computers."""
    e, cards = html.escape, []
    for p in projects:
        w = p["en"]
        buttons = "".join(f'<a class="get" href="{e(d["url"])}">Get {e(d["nome"])} · {d["tamanho"] / 1e6:.0f} MB</a>' for d in p["downloads"])
        buttons += "".join(f'<a href="{e(url)}">{e(label)}</a>' for label, url in w["links"])
        if "qr" in p:
            buttons += (f'<button popovertarget="qr-{e(p["slug"])}">QR code</button><div popover id="qr-{e(p["slug"])}">{qr.svg(p["qr_url"])}'
                        f'<b>{e(w["titulo"])}</b><span>Scan it with your phone to play.</span></div>')
        cards.append(f'<article><img src="{e(p["capa"])}" alt="" width="512" height="288" loading="lazy"><div><small>{e(w["tag"])} · {e(w["status"])}'
                     f'</small><h2>{e(w["titulo"])}</h2><p>{e(w["resumo"])}</p><nav>{buttons}</nav></div></article>')
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>WonkWorks: Vita ports, games and projects</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0;min-height:100vh;color:#e8f0ff;font:17px/1.55 -apple-system,Inter,system-ui,sans-serif;background:#050d26}}
body::before{{content:"";position:fixed;inset:0;z-index:-1;background:radial-gradient(60vmax 50vmax at 90% 0,#3470eb99,transparent 70%),
radial-gradient(50vmax 46vmax at 0 48%,#1c60be88,transparent 70%),radial-gradient(60vmax 44vmax at 62% 104%,#4e48d688,transparent 70%),linear-gradient(#0a183e,#040a1e)}}
header,main,footer{{max-width:1080px;margin:auto;padding:28px 18px}}h1{{margin:0;font-size:clamp(34px,8vw,60px);letter-spacing:-.03em;color:#fff}}
header p{{margin:6px 0 0;color:#cee0ff}}main{{display:grid;gap:20px;grid-template-columns:repeat(auto-fill,minmax(min(100%,310px),1fr))}}
article{{background:#96b8ff24;border:1px solid #bed8ff3d;border-radius:26px;overflow:hidden;display:flex;flex-direction:column;padding:6px;
-webkit-backdrop-filter:blur(22px) saturate(1.5);backdrop-filter:blur(22px) saturate(1.5);box-shadow:inset 0 1px 0 #ffffff66,inset 0 -1px 0 #ffffff1f,0 14px 34px #00041466}}
article>div{{padding:14px 12px 12px;display:flex;flex-direction:column;flex:1}}img{{width:100%;height:auto;display:block;border-radius:20px 20px 8px 8px}}small{{color:#a9d6ff}}
h2{{margin:4px 0 6px;font-size:22px;line-height:1.2}}article p{{margin:0 0 16px;color:#d6e3fb}}nav{{display:flex;flex-wrap:wrap;gap:8px;margin-top:auto}}
a{{color:#bfe0ff}}nav a,nav button{{font:inherit;cursor:pointer;padding:10px 16px;border:1px solid #bed8ff5c;border-radius:99px;text-decoration:none;color:#fff;background:#a8c8ff26;box-shadow:inset 0 1px 0 #ffffff4d}}
nav a.get{{background:#fffffff2;color:#0b1a40;border-color:#fff;font-weight:700}}[popover]{{border:0;border-radius:26px;padding:20px;width:min(88vw,400px);background:#fff;color:#0b1a40;text-align:center}}[popover]::backdrop{{background:#020822cc}}
[popover] svg{{display:block;width:100%}}[popover] b,[popover] span{{display:block}}
a:focus-visible,button:focus-visible{{outline:3px solid #86c8ff;outline-offset:2px}}footer{{color:#b3c6ea;font-size:15px}}
</style></head><body>
<header><h1>WonkWorks</h1><p>PS Vita ports, games and projects by Wonka15.</p></header>
<main>{"".join(cards)}</main>
<footer>Free and open source (GPLv3): <a href="https://github.com/Wonka15/WonkWorks">code on GitHub</a>.
Built on <a href="https://github.com/WolffsRoom/WolffsStore">Wolff's Store</a> by WolffsRoom.</footer>
</body></html>
""".encode()


def check_links(db):
    """Asks every download for its size. A wrong size usually means a new version was uploaded."""
    bad = []
    for d in db.execute("SELECT * FROM download"):
        try:
            request = urllib.request.Request(d["url"], method="HEAD", headers={"User-Agent": "WonkWorks"})
            size = int(urllib.request.urlopen(request, timeout=60).headers.get("Content-Length") or 0)
        except Exception as error:
            bad.append(f"{d['name']}: can't be downloaded ({error})")
            continue
        print(f"{d['name']}: {size} bytes")
        if size and size != d["size_bytes"]:
            bad.append(f"{d['name']}: the file is {size} bytes, but projects.sql says {d['size_bytes']}")
    if bad:
        sys.exit("\n".join(bad))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--check", action="store_true")
    p.add_argument("--links", action="store_true")
    p.add_argument("--ask", metavar="SQL")
    p.add_argument("--save", metavar="FILE", help="also save the database, to open it in an app such as DB Browser for SQLite")
    args = p.parse_args()

    db = open_database()
    if args.ask:
        for row in db.execute(args.ask):
            print(" | ".join(str(value) for value in row))
        return
    if args.save:
        pathlib.Path(args.save).unlink(missing_ok=True)
        open_database(args.save).close()
    if args.links:
        check_links(db)

    files = {}
    projects = [app_project(db, row, files) for row in db.execute("SELECT * FROM project ORDER BY sort_order, title")]
    if len(projects) > 128:
        sys.exit("The Vita app can show 128 projects at most.")
    files["store.json"] = (json.dumps({"posts": projects}, ensure_ascii=False, indent=1) + "\n").encode()
    files["index.html"] = web_page(db, projects)
    wanted = {PUBLIC / name: data for name, data in files.items()}
    wanted[ROOT / "data" / "catalog.txt"] = offline_catalog(projects)

    old = {path for path in PUBLIC.rglob("*") if path.is_file()}
    # Pictures are named after their contents, so for those it is enough that the file is there.
    changed = [path for path, data in wanted.items() if not path.exists() or (path.suffix != ".png" and path.read_bytes() != data)]
    extra = old - set(wanted)
    if args.check:
        if changed or extra:
            sys.exit("Out of date. Run: python3 tools/store_db.py\n" + "\n".join(str(x.relative_to(ROOT)) for x in [*changed, *extra]))
    else:
        for path in changed:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(wanted[path])
        for path in extra:
            path.unlink()
    print(f"{len(projects)} projects, {sum(len(x['downloads']) for x in projects)} downloads, {len(changed)} files changed")


if __name__ == "__main__":
    main()
