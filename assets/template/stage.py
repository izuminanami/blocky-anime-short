# ショット共通の舞台装置。scenes.py から `from stage import *` で使う（DUR=秒, NF=フレーム数 が入っている）
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import shots as SH
import episode as EP

args = sys.argv[sys.argv.index("--") + 1:]
SID = args[0]
MODE = args[1] if len(args) > 1 else "preview"
SHOT = {s["id"]: s for s in SH.SHOTS}[SID]
DUR = SHOT["dur"]
NF = int(round(DUR * FPS))
RES = (540, 960) if MODE == "preview" else (1080, 1920)
sc = reset(RES, 16 if MODE == "preview" else 64)
sc.frame_start, sc.frame_end = 1, NF


def street_mobs(spots, seed=0, gestures=()):
    out = []
    for i, (x, y, rz) in enumerate(spots):
        m = mob(f"mob{i}", (x, y, 0), rz, seed=seed + i, simple=False, band=EP.MOB_WRISTBAND)
        blink(m, 0, DUR, seed=i)
        mouth(m, 1, "flat")
        if i in gestures:      # 手話・筆談っぽく手を動かす
            for k, t in enumerate([x * 0.4 for x in range(int(DUR / 0.4) + 1)]):
                pose(m, F(t), armR=(-70 - 25 * (k % 2), 0, -20 * (k % 2)), armL=(-60 + 20 * (k % 2), 0, 10))
        out.append(m)
    return out


def hall_crowd(n_rows=6, n_cols=10, skip=(), stand_t=None, seed=0, pitch=1.4):
    crowd = []
    i = 0
    for r in range(n_rows):
        for cidx in range(n_cols):
            x, y = (cidx - (n_cols - 1) / 2) * pitch, 1 + r * 1.5
            if (r, cidx) in skip:
                i += 1; continue
            m = mob(f"m{i}", (x, y, 0), 180, seed=seed + i, simple=r > 1, band=EP.MOB_WRISTBAND)
            box(f"seat{i}", (1.0, 0.9, 0.12), mat("seat", (0.5, 0.1, 0.12), 0.6), None, (x, y + 0.05, 0.55), bevel=0.02)
            box(f"seatb{i}", (1.0, 0.12, 1.0), mat("seat", (0.5, 0.1, 0.12)), None, (x, y + 0.5, 1.0), bevel=0.02)
            sit(m, 1)
            mouth(m, 1, "flat")
            if stand_t is not None and stand_t < 0:
                pose(m, 1, legR=(0, 0, 0), legL=(0, 0, 0)); key(m["root"], "location", 1, (x, y, 0.0))
            elif stand_t is not None:
                f = F(stand_t + (i % 7) * 0.03)
                sit(m, f)
                pose(m, f + 6, legR=(0, 0, 0), legL=(0, 0, 0), armR=(0, 0, 0), armL=(0, 0, 0))
                key(m["root"], "location", f + 6, (x, y, 0.0))
                pose(m, f + 12, armR=(-160, 0, 0), armL=(-160, 0, 0))
                mouth(m, f + 4, "open")
            crowd.append(m)
            i += 1
    return crowd


def tv_set():
    """ニュース・放送の画面：青い背景と机。人物は原点に立たせる"""
    world((0.1, 0.15, 0.3), 0.6)
    plane("tvbg", 12, 8, mat("tvbg", (0.12, 0.25, 0.6), 0.6, emit=0.4), None, (0, 2.5, 3), rot=(R(90), 0, 0))
    box("tvdesk", (3, 1.2, 1.1), mat("tvdesk", (0.9, 0.9, 0.92), 0.3), None, (0, -0.7, 0.55), bevel=0.05)
    light('AREA', "key", (-2, -4, 4), 260, (1, 0.95, 0.9), rot=(50, 0, -25), size=3)
    light('AREA', "fill", (3, -3, 3), 90, (0.8, 0.9, 1), rot=(55, 0, 40), size=3)


def night_home():
    loc_home()
    bpy.data.materials["eveningsky"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.08, 0.12, 0.35, 1)
    bpy.data.lights["winlight"].energy = 60
    bpy.data.lights["winlight"].color = (0.5, 0.6, 1.0)
    bpy.data.lights["ceiling"].energy = 0
    light('POINT', "desklamp", (6.7, 4.4, 1.9), 12, (1.0, 0.8, 0.5), size=0.3)
