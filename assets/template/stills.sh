#!/bin/zsh
# 静止画をまとめて撮り、1枚に並べる  ./stills.sh s05:1.5 s08:2 ...（ショット:秒。3本並行）→ test/stills.png
cd "${0:A:h}"; (( $# )) || { echo "使い方: ./stills.sh s05:1.5 s08:2 ..."; exit 1; }
export BL=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}; mkdir -p log test
printf "%s\n" "$@" | sort -u | xargs -P 3 -I{} zsh -c 's=${1%%:*}; t=${1##*:}; l=log/still_${s}_$t.log; rm -f test/still_${s}_$t.png
"$BL" -b -P build_shot.py -- $s preview still $t $t > $l 2>&1; grep -q SHOT_OK $l || { echo "FAIL $1"; grep -m3 -E "Error|line [0-9]+" $l; }' _ {}
python3 - "$@" <<'P'
import os, sys
from PIL import Image, ImageDraw
n = list(dict.fromkeys(sys.argv[1:])); W = Image.new("RGB", (324 * min(6, len(n)), 576 * ((len(n) + 5) // 6))); ng = []
for i, a in enumerate(n):
    p = f"test/still_{a.replace(':', '_')}.png"
    if not os.path.exists(p): ng.append(a); continue
    im = Image.open(p).convert("RGB").resize((324, 576)); ImageDraw.Draw(im).text((6, 4), a, fill=(255, 255, 0)); W.paste(im, (i % 6 * 324, i // 6 * 576))
W.save("test/stills.png"); print("STILLS_NG " + " ".join(ng) if ng else "STILLS_OK test/stills.png"); sys.exit(bool(ng))
P
