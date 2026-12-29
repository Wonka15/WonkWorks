#!/usr/bin/env python3
"""🟢 HOW IT WORKS: opens the finished VPK and makes sure it is really WonkWorks, complete, and independent."""
import struct
import sys
import zipfile

vpk, elf = sys.argv[1:3]
with zipfile.ZipFile(vpk) as z:
    assert z.testzip() is None
    names = set(z.namelist())
    for name in ("eboot.bin", "sce_sys/param.sfo", "sce_sys/icon0.png", "sce_sys/livearea/contents/bg0.png", "sce_sys/livearea/contents/startup.png",
                 "data/catalog.txt", "data/certs/cacert.pem", "data/tex/paw4.wrt", "data/tex/wallpaper.wrt", "data/tex/glass_pane.wrt", "data/tex/icons.wrt",
                 "data/tex/font_t2.wrt", "data/tex/font_t2.wid", "updater_v2/data/tex/font_title.wrt", "updater_v2/data/tex/font_t4.wid", "data/music/bossa.pcm", "updater_v2/eboot.bin", "updater_v2/sce_sys/param.sfo"):
        assert name in names, f"{name} is missing"
    assert b"WNKI00001" in z.read("sce_sys/param.sfo") and b"WNKI00002" in z.read("updater_v2/sce_sys/param.sfo")
    for name in names:
        if name.startswith(("sce_sys/", "updater_v2/sce_sys/")) and name.endswith(".png"):
            head = z.read(name)[:26]
            assert head[24] == 8 and head[25] == 3, f"{name} must be an 8-bit palette PNG, or the Vita refuses to install it"
    assert not [name for name in names if name.endswith((".suprx", ".skprx"))], "no system plugins may be inside"

program = open(elf, "rb").read()
assert b"raw.githubusercontent.com/Wonka15/WonkWorks/main/public/" in program, "wrong store address"
for word in (b"wolffsroom.store", b"workers.dev", b"WFFS00042", b"WOLF00001", b"ux0:data/WolffsStore"):
    assert word not in program, f"still tied to the original store: {word.decode()}"
print("ok:", len(names), "files")
