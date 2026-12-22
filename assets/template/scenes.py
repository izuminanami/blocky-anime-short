# 各ショットの3D（関数名＝ショットID）。部品は references/scenes.md、作例は example/scenes.py
from stage import *


def hero(loc=(0, 0, 0), rotz=0):
    return character("hero", shirt=(0.15, 0.2, 0.45), pants=(0.12, 0.12, 0.18), hair=(0.25, 0.12, 0.06), style="pony", loc=loc, rotz=rotz)


def teacher(loc=(0, 0, 0), rotz=0):
    return character("teacher", shirt=(0.3, 0.45, 0.35), pants=(0.2, 0.18, 0.16), hair=(0.1, 0.1, 0.1), style="slick",
                     skin="mid", extras=("tie",), loc=loc, rotz=rotz)


def classroom():
    """教室。教壇は y=6 の壁側、生徒は+Yを向いて座る。主人公の席は (0, 1)"""
    world((0.6, 0.75, 0.95), 0.5)
    box("floor", (14, 16, 0.1), mat("cfloor", (0.6, 0.42, 0.26), 0.5, bump=0.1, bump_scale=6), None, (0, 1, -0.05), bevel=0)
    wall = mat("cwall", (0.93, 0.9, 0.82), 0.9)
    box("wallF", (14, 0.2, 5), wall, None, (0, 7, 2.5), bevel=0)
    box("wallR", (0.2, 16, 5), wall, None, (7, 1, 2.5), bevel=0)
    box("board", (7, 0.1, 2.0), mat("board", (0.08, 0.3, 0.2), 0.8), None, (0, 6.85, 2.7), bevel=0.02)
    plane("boardtext", 5.5, 1.38, mat("board_test.png", (1, 1, 1), 0.8, image="board_test.png"), None, (0, 6.78, 2.8), rot=(R(90), 0, 0))
    light('SUN', "sun", (0, 0, 10), 2.6, (1, 0.95, 0.85), rot=(50, -25, 0), angle=4)
    light('AREA', "fill", (0, -3, 5), 250, (0.85, 0.9, 1), rot=(35, 0, 0), size=6)
    wood = mat("deskwood", (0.75, 0.55, 0.33), 0.5)
    seats = [(x, y) for y in (1, -1.4) for x in (-4.4, -2.2, 0, 2.2, 4.4)]
    out = []
    for i, (x, y) in enumerate(seats):
        box("desk", (1.3, 0.7, 0.08), wood, None, (x, y + 1.05, 1.15), bevel=0.02)
        for sx in (-0.55, 0.55):
            box("dleg", (0.07, 0.6, 1.1), mat("steel", (0.5, 0.5, 0.55), 0.3, metal=0.8), None, (x + sx, y + 1.05, 0.55), bevel=0)
        box("chair", (0.9, 0.8, 0.1), wood, None, (x, y, 0.55), bevel=0.02)
        c = hero((x, y, 0), 180) if (x, y) == (0, 1) else mob(f"st{i}", (x, y, 0), 180, seed=20 + i, simple=False)
        sit(c, 1); blink(c, 0, DUR, seed=i); mouth(c, 1, "flat")
        out.append(c)
    return out, out[2]


def s01():
    cs, h = classroom()
    camera((3.5, -6.5, 5.0), (0, 2.5, 1.5), (2.5, -5.5, 4.4), (0, 2.5, 1.6), 1, NF, lens=30, fstop=None)


def s02():
    classroom()
    camera((0, 2.5, 2.6), (0, 6.8, 2.7), (0, 3.2, 2.6), (0, 6.8, 2.7), 1, NF, lens=28, fstop=None)


def s03():
    classroom()
    t = teacher((0, 5.4, 0), 0)
    blink(t, 0, DUR); talk(t, 0.2, 2.9, base="smile"); brows(t, 1, "angry")
    pose(t, 1, armR=(0, 0, 0)); pose(t, F(0.4), armR=(-80, 0, -15))
    camera((0.9, 2.3, 2.5), (0, 5.4, 2.1), (0.6, 2.7, 2.5), (0, 5.4, 2.2), 1, NF, lens=38, fstop=2.8)


def s04():
    cs, h = classroom()
    brows(h, 1, "sad"); talk(h, 0.5, 1.5, base="frown", rate=8)
    pose(h, 1, neck=(0, 0, 0)); pose(h, F(0.5), neck=(-8, 0, 0)); pose(h, F(1.4), neck=(18, 0, 0))
    camera((0.8, 4.6, 2.2), (0, 1, 1.9), (0.6, 4.1, 2.1), (0, 1, 1.85), 1, NF, lens=42, fstop=2.5)
