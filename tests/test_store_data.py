#!/usr/bin/env python3
"""🟢 HOW IT WORKS: builds the app's own catalog code on a computer and lets it read our files, like the Vita will."""
import json
import pathlib
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEST = r'''
#include "catalog.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
void poll_set_api(const char *a) { (void)a; }
int lp_data_icon_title_valid(const char *t) { (void)t; return 1; }
void utf8_to_latin1(const char *in, char *out, int n) {
    int o = 0;
    for (const unsigned char *p = (const unsigned char *)in; *p && o + 1 < n; p++) {
        if (*p < 0x80) out[o++] = *p;
        else if ((*p == 0xC2 || *p == 0xC3) && p[1]) { out[o++] = (char)(((*p & 3) << 6) | (p[1] & 0x3F)); p++; }
        else { fprintf(stderr, "a letter the Vita font does not have, in: %s\n", in); exit(1); }
    }
    out[o] = 0;
}
char *dup_latin1(const char *s) { char *d = malloc(strlen(s) + 1); utf8_to_latin1(s, d, (int)strlen(s) + 1); return d; }
int main(int argc, char **argv) {
    (void)argc;
    static char text[4 << 20]; static Post posts[MAX_POSTS]; AppRelease app;
    FILE *f = fopen(argv[1], "rb"); text[fread(text, 1, sizeof(text) - 1, f)] = 0; fclose(f);
    int n = store_parse(text, posts, MAX_POSTS, &app);
    for (int i = 0; i < n; i++)
        printf("%s|%d|%d|%d|%d|%d|%d|%s\n", posts[i].slug, posts[i].cat, posts[i].feat, posts[i].cover, posts[i].shots, posts[i].ndls,
               posts[i].t[LANG_EN].nblocks, posts[i].ndls ? posts[i].dls[0].tids[0] : "");
    printf("offline %d %s\n", catalog_load(argv[2]), g_posts[catalog_featured()].slug);
    return 0;
}
'''
with tempfile.TemporaryDirectory() as folder:
    source, program = pathlib.Path(folder, "t.c"), pathlib.Path(folder, "t")
    source.write_text(TEST)
    subprocess.run(["cc", "-std=gnu99", "-w", "-I", ROOT / "src", "-I", ROOT / "src/vendor", "-I", ROOT / "tests/host_stubs", source, ROOT / "src/store.c",
                    ROOT / "src/catalog.c", ROOT / "src/json.c", "-lm", "-o", program], check=True)
    out = subprocess.run([program, ROOT / "public/store.json", ROOT / "data/catalog.txt"], check=True, capture_output=True, text=True).stdout.splitlines()

projects = json.loads((ROOT / "public/store.json").read_text())["posts"]
assert len(out) == len(projects) + 1, out
for line, p in zip(out, projects):
    slug, cat, feat, cover, shots, downloads, blocks, title_id = line.split("|")
    assert slug == p["slug"] and int(cat) == ["ports", "ferramentas", "traducoes", "journal"].index(p["cat"])
    assert int(feat) == p["destaque"] and cover == "1" and int(shots) == len(p["capturas"]) and int(downloads) == len(p["downloads"])
    assert int(blocks) == len(p["en"]["blocos"])
    assert (ROOT / "public" / p["capa"]).is_file()
    assert not p["downloads"] or title_id == (p["downloads"][0]["titleids"] or [""])[0]
assert out[-1] == f"offline {len(projects)} " + next(p["slug"] for p in projects if p["destaque"])
print("ok:", len(projects), "projects read by the app's own code")
