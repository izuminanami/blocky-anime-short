# 作例の全ショット（関数名＝ショットID）
from stage import *

# ====================================================================== shots
def s01():
    loc_street(); yaoya((-5.4, 4.0, 0))
    spots = [(-5.2, -1, 180), (-4.5, 6, 0), (4.8, 2, 90), (5.6, 2.2, -90), (1.0, 9, 0), (-1.5, 13, 180),
             (5.0, 10, 0), (-5.0, 14, 0), (2.5, 4.5, 200)]
    ms = street_mobs(spots, seed=10, gestures=(2, 3))
    walk(ms[0], 0, DUR, (-5.2, -1, 0), (-5.2, 2.0, 0))
    walk(ms[5], 0, DUR, (-1.5, 13, 0), (-1.5, 10.5, 0))
    camera((0, -14, 4.5), (0, 6, 1.6), (0, -11, 3.0), (0, 6, 1.8), 1, NF, lens=32, fstop=8)


def s02():
    loc_street()
    camera((1.5, -6, 0.5), (0, 12, 3.5), (1.2, -5.2, 0.6), (0, 12, 3.8), 1, NF, lens=24, fstop=None)


def s03():
    loc_street(); yaoya((-5.4, 6.5, 0))
    g = grocer((-6.5, 6.5, 0), 90)
    blink(g, 0, DUR)
    talk(g, 0.4, 1.6, base="smile")
    pose(g, 1, armR=(0, 0, 0), armL=(0, 0, 0), neck=(0, 0, 0))
    pose(g, F(0.4), armR=(-40, 0, -30))
    pose(g, F(1.6), armR=(-40, 0, -30))
    pose(g, F(2.0), armR=(-150, 0, 25), neck=(10, 0, 0))   # 口を押さえる
    mouth(g, F(1.7), "frown"); brows(g, 1, "normal"); brows(g, F(1.8), "sad")
    camera((-3.1, 4.9, 2.2), (-6.5, 6.5, 2.1), (-3.4, 5.3, 2.15), (-6.5, 6.5, 2.2), 1, NF, lens=38, fstop=2.8)


def s04():
    loc_street()
    gold_car((2.6, -0.5, 0), 0)
    l = leo((1.0, -1.0, 0), 0)
    blink(l, 0, DUR)
    walk(l, 0.3, 0.9, (1.6, -0.6, 0), (1.0, -1.6, 0))
    talk(l, 0.9, 8.3, base="smile", rate=3)
    for k, t in enumerate([1.0 + 0.5 * i for i in range(15)]):
        pose(l, F(t), armR=(-120 - 40 * (k % 2), 0, -30), armL=(-30 * (k % 3), 0, 20 + 10 * (k % 2)), neck=(-10 * (k % 2), 0, 8 * ((k % 3) - 1)))
    brows(l, 1, "up")
    camera((3.0, -10.0, 1.5), (1.3, -1.6, 1.9), (2.4, -8.8, 1.7), (1.2, -1.6, 2.0), 1, NF, lens=40, fstop=2.8)


def s05():
    loc_street()
    k = koto((-5.4, 7, 0), 0)
    blink(k, 0, DUR); mouth(k, 1, "flat")
    walk(k, 0, DUR, (-5.4, 7.0, 0.08), (-5.4, 4.0, 0.08), step=0.35, swing=22)
    for f in range(1, NF + 1, 20):
        pose(k, f, armR=(-60, 0, 25))
    notebook("knote", k["handR"], (0.15, -0.25, -0.05))
    camera((-4.6, 1.2, 1.9), (-5.4, 7, 1.9), (-4.6, -1.6, 1.8), (-5.4, 4, 1.7), 1, NF, lens=45, fstop=2.2)


def s06():
    loc_street()
    l = leo((0.0, 0, 0), 10); c = crony((1.3, 0.4, 0), -15)
    for ch in (l, c):
        blink(ch, 0, DUR)
    talk(l, 0.85, 1.4, base="frown"); talk(c, 0.85, 1.4, base="frown", seed=3)
    g = l["glasses"]
    key(g, "location", F(0.2), g.location.copy())
    key(g, "location", F(0.55), (0, -0.6, -1.95))
    pose(l, 1, armR=(0, 0, 0)); pose(l, F(0.9), armR=(-80, 0, -20))
    pose(c, 1, armR=(0, 0, 0)); pose(c, F(0.9), armR=(-150, 0, 20))
    brows(l, F(0.8), "up"); brows(c, F(0.8), "up")
    camera((0.8, -6, 1.7), (0.6, 0, 1.8), (0.7, -5.4, 1.7), (0.6, 0, 1.8), 1, NF, lens=40, fstop=3)


def s07():
    loc_street()
    k = koto((-0.9, 0, 0), 25); l = leo((0.9, 0, 0), -25); c = crony((2.2, 1.2, 0), -30)
    for ch in (k, l, c):
        blink(ch, 0, DUR)
    mouth(k, 1, "flat"); brows(k, F(0.7), "sad"); mouth(k, F(0.8), "frown")
    n1, _ = notebook("knote", k["handR"], (0.15, -0.25, -0.05))
    pose(k, 1, armR=(-60, 0, 25)); pose(k, F(0.5), armR=(-60, 0, 25)); pose(k, F(0.7), armR=(-10, 0, 0))
    show(n1, 1, True); show(n1, F(0.6), False)
    n2, _ = notebook("lnote", l["handR"], (0, -0.2, -0.2))
    show(n2, 1, False); show(n2, F(0.6), True)
    pose(l, 1, armR=(0, 0, 0)); pose(l, F(0.45), armR=(-80, 0, -40)); pose(l, F(0.9), armR=(-150, 0, -10))
    for t in (1.5, 2.3, 3.1, 3.9):
        pose(l, F(t), armR=(-160, 0, -10)); pose(l, F(t + 0.4), armR=(-140, 0, -25))
    talk(l, 0.8, 4.3, base="smile", rate=3)
    talk(c, 3.2, 4.4, base="smile", seed=5)
    camera((-2.2, -3.6, 2.3), (0.6, 0, 2.2), (-2.0, -3.2, 2.3), (0.6, 0, 2.3), 1, NF, lens=35, fstop=2.8)


def s08():
    loc_street()
    k = koto((0, 0, 0), 0)
    blink(k, 0, DUR); mouth(k, 1, "frown"); brows(k, 1, "sad")
    notebook("knote", k["handR"], (0.15, -0.25, -0.05))
    pose(k, 1, armR=(-40, 0, 25), neck=(18, 0, 0))
    pose(k, NF, armR=(-42, 0, 25), neck=(22, 0, 0))
    camera((0.6, -4.2, 1.9), (0, 0, 1.9), (0.5, -3.7, 1.9), (0, 0, 1.85), 1, NF, lens=45, fstop=2.0)


def s09():
    loc_home()
    k = koto((0, 0.25, 0.1), 180); m = mother((0, 2.75, 0.1), 0)
    for ch in (k, m):
        sit(ch, 1); blink(ch, 0, DUR, seed=hash(ch["name"]) % 7)
        mouth(ch, 1, "flat")
    for t in [0.2 + 0.9 * i for i in range(8)]:
        pose(m, F(t), armR=(-70, 0, 10)); pose(m, F(t + 0.45), armR=(-40, 0, 10))
    pose(k, 1, neck=(15, 0, 0)); pose(k, F(2.5), neck=(15, 0, 0)); pose(k, F(3.0), neck=(-5, 0, 0))
    pose(k, F(4.5), neck=(-5, 0, 0)); pose(k, F(5.0), neck=(15, 0, 0))
    camera((4.2, -1.8, 2.5), (0, 1.5, 1.4), (3.8, -1.4, 2.4), (0, 1.5, 1.4), 1, NF, lens=30, fstop=3.5)


def s10():
    loc_home()
    bpy.data.lights["ceiling"].energy = 70
    nb, pg = notebook("tablenote", None, (0.75, 1.5, 1.11), "note_blank.png", size=(0.7, 0.95))
    camera((0.75, 1.49, 2.32), (0.75, 1.5, 1.1), (0.75, 1.49, 2.26), (0.75, 1.5, 1.1), 1, NF, lens=40, fstop=None)


def s11():
    loc_street()
    plane("monitor", 4.0, 2.25, mat("monitor_idle.png", (1, 1, 1), 0.4, emit=1.5, image="monitor_idle.png"), None,
          (6.8, 12, 5.5), rot=(R(90), 0, R(-90)))
    box("monframe", (0.2, 4.3, 2.5), mat("monframe", (0.1, 0.1, 0.1), 0.3), None, (6.95, 12, 5.5), bevel=0.03)
    ms = street_mobs([(-1, 4, -60), (0.5, 3.5, -70), (2, 5, -80), (-2.5, 6, -55)], seed=30)
    for m in ms:
        pose(m, 1, neck=(-25, 0, 0))
    camera((-4, -2, 1.4), (5, 12, 4.5), (-4, -1.4, 1.4), (5, 12, 4.8), 1, NF, lens=28, fstop=None)


def mayor_tv():
    tv_set()
    m = mayor((0, 0, 0), 0)
    blink(m, 0, DUR); brows(m, 1, "normal")
    return m


def s12():
    m = mayor_tv()
    talk(m, 0.2, 4.4, base="smile", rate=4)
    pose(m, 1, armR=(-50, 0, -10), armL=(-50, 0, 10))
    camera((0, -6.0, 2.2), (0, 0, 1.9), (0, -5.2, 2.2), (0, 0, 1.95), 1, NF, lens=45, fstop=4)


def s13():
    loc_street()
    ms = street_mobs([(-1.0, 0, 15), (0.3, 0.6, 0), (1.5, 0.1, -15)], seed=40)
    for m in ms:
        brows(m, 1, "sad"); mouth(m, 1, "frown")
        pose(m, 1, neck=(-5, 0, 0)); pose(m, NF, neck=(5, 0, 0))
    camera((0.2, -5.0, 2.1), (0.2, 0, 2.2), (0.2, -4.2, 2.1), (0.2, 0, 2.2), 1, NF, lens=40, fstop=3, shake=0.01)


def s14():
    m = mayor_tv()
    talk(m, 0.2, 8.7, base="smile", rate=4, seed=2)
    for k, t in enumerate([0.5 + 1.2 * i for i in range(7)]):
        pose(m, F(t), armR=(-60 - 20 * (k % 2), 0, -10), armL=(-50, 0, 10 + 10 * (k % 2)))
    brows(m, F(4.3), "angry")
    camera((0.8, -5.0, 2.3), (0, 0, 2.1), (0.3, -4.0, 2.3), (0, 0, 2.2), 1, NF, lens=45, fstop=3.5)


def s15():
    night_home()
    k = koto((6.0, 3.6, 0.1), 180)
    sit(k, 1); blink(k, 0, DUR); mouth(k, 1, "flat")
    box("chair_d", (0.8, 0.7, 0.1), mat("tablewood", (0.62, 0.42, 0.25)), None, (6.0, 3.6, 0.6), bevel=0.02)
    # 机の正面（壁側）から顔と本を見せる。壁はカメラの前になるので外す
    for n in ("wallback", "winframe", "winsky"):
        bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
    bpy.data.lights["desklamp"].energy = 45
    light('AREA', "roomfill", (4.0, 7.5, 4.0), 90, (0.65, 0.75, 1.0), rot=(-50, 0, -25), size=3)
    rb = box("rulebook", (1.0, 0.66, 0.06), mat("rulecover", (0.4, 0.1, 0.1), 0.6), None, (6.0, 4.62, 1.27), bevel=0.01)
    paper = mat("paper", (0.95, 0.92, 0.84), 0.8)
    for sx in (-1, 1):
        box("leaf", (0.47, 0.6, 0.02), paper, rb, (sx * 0.24, 0, 0.04), bevel=0.005)
    for i in range(4):   # めくれるページ
        h = empty("flip%d" % i, rb, (0, 0, 0.055)); box("flipleaf", (0.46, 0.58, 0.006), paper, h, (0.23, 0, 0), bevel=0)
        t0 = 0.3 + 0.9 * i
        key(h, "rotation_euler", F(t0), (0, 0, 0)); key(h, "rotation_euler", F(t0 + 0.45), (0, R(-178), 0))
    for t in [0.2 + 0.5 * i for i in range(8)]:
        pose(k, F(t), armR=(-80, 0, -10 + 25 * (int(t / 0.5) % 2)), neck=(25, 0, 0))
    camera((6.9, 8.4, 3.0), (6.0, 4.1, 1.75), (6.7, 7.9, 2.9), (6.0, 4.1, 1.75), 1, NF, lens=38, fstop=5.6)


def s16():
    night_home()
    for o in [o for o in bpy.data.objects if o.name.startswith("book")]:   # 積んだ本がページに重なるので外す
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.lights["desklamp"].energy = 18
    page = plane("rulepage", 0.9, 1.23, mat("rulebook.png", (1, 1, 1), 0.7, image="rulebook.png"), None, (6.0, 4.5, 1.3))
    hl = plane("hl", 0.9, 1.23, mat("rulebook_hl.png", (1, 1, 1), 0.7, image="rulebook_hl.png"), page, (0, 0, 0.002))
    show(hl, 1, False); show(hl, F(1.2), True)
    finger = box("finger", (0.06, 0.25, 0.06), mat("skin_light", (0.95, 0.78, 0.62)), page, (0.35, 0.55, 0.04), bevel=0.02)
    key(finger, "location", 1, (0.35, 0.6, 0.04)); key(finger, "location", F(1.1), (0.36, 0.0, 0.04))
    camera((6.0, 4.49, 2.85), (6.0, 4.5, 1.3), (6.0, 4.62, 2.72), (6.0, 4.63, 1.3), 1, NF, lens=36, fstop=None)


def s17():
    night_home()
    notebook("desknote", None, (6.0, 4.5, 1.26), "note_blank.png")
    camera((6.0, 4.49, 2.7), (6.0, 4.5, 1.26), (6.0, 4.49, 2.6), (6.0, 4.5, 1.26), 1, NF, lens=40, fstop=None)


def hall_base(stand_t=None, skip=((1, 3),), koto_seat=(1, 3)):
    loc_hall()
    crowd = hall_crowd(stand_t=stand_t, skip=skip)
    m = mayor((0, 11.6, 1.2), 0)
    blink(m, 0, DUR)
    r, cidx = koto_seat
    k = koto((-6.3 + cidx * 1.4, 1 + r * 1.5, 0), 180)
    box("kseat", (1.0, 0.9, 0.12), mat("seat", (0.5, 0.1, 0.12)), None, (k["root"].location.x, k["root"].location.y + 0.05, 0.55), bevel=0.02)
    sit(k, 1); blink(k, 0, DUR)
    return crowd, m, k


def s18():
    crowd, m, k = hall_base()
    mouth(k, 1, "flat")
    talk(m, 0.6, 3.2, base="smile")
    pose(m, F(0.6), armR=(-90, 0, -20)); pose(m, F(1.6), armR=(-100, 0, -10))
    camera((0, -6, 6.5), (0, 8, 2.2), (0, -4.5, 5.5), (0, 8, 2.3), 1, NF, lens=26, fstop=None)


def s19():
    crowd, m, k = hall_base()
    for c in crowd:
        brows(c, 1, "sad")
    camera((2.5, 12.0, 3.2), (-1, 2.5, 1.3), (2.2, 11.5, 3.0), (-1, 2.5, 1.3), 1, NF, lens=35, fstop=3.5)


def s20():
    crowd, m, k = hall_base()
    gavel = empty("gavel", m["handR"], (0, -0.25, -0.15))
    cyl("gavelhandle", 0.04, 0.5, mat("gavelwood", (0.4, 0.22, 0.1), 0.4), gavel, (0, 0, 0)).rotation_euler.x = R(90)
    box("gavelhead", (0.35, 0.18, 0.18), mat("gavelwood", (0.4, 0.22, 0.1)), gavel, (0, -0.5, 0), bevel=0.03)
    talk(m, 0.1, 2.6, base="smile")
    pose(m, 1, armR=(-40, 0, 0)); pose(m, F(1.5), armR=(-175, 0, -10))
    brows(m, F(0.5), "angry")
    camera((1.6, 9.4, 3.3), (0, 11.6, 3.5), (1.3, 9.7, 3.3), (0, 11.6, 3.6), 1, NF, lens=35, fstop=2.8)


def s21():
    crowd, m, k = hall_base()
    nb, _ = notebook("signal", k["handR"], (0.3, -0.3, -0.1), "note_signal.png", size=(0.9, 1.2))
    nb.rotation_euler = (R(-90), 0, 0)
    f = F(0.3)
    sit(k, f)
    x, y = k["root"].location.x, k["root"].location.y
    pose(k, f + 8, legR=(0, 0, 0), legL=(0, 0, 0), armR=(-170, 0, -10), armL=(-30, 0, 0))
    key(k["root"], "location", f + 8, (x, y, 0.0))
    mouth(k, 1, "flat"); brows(k, f, "angry")
    for c in crowd[:20]:
        pose(c, 1, neck=(0, 0, 0)); pose(c, F(0.7), neck=(0, 0, 40 if c["root"].location.x < x else -40))
    camera((x + 0.5, y + 4.2, 5.4), (x, y, 2.6), (x + 0.4, y + 3.9, 5.3), (x, y, 2.9), 1, NF, lens=30, fstop=None)


def s22():
    crowd, m, k = hall_base(skip=((1, 3), (1, 4), (2, 4)))
    l = leo((-0.7, 4.0, 0), 180)
    sit(l, 1); blink(l, 0, DUR)
    pose(l, 1, neck=(0, 0, 0)); pose(l, F(0.3), neck=(0, 0, 0))
    key(l["root"], "rotation_euler", 1, (0, 0, R(180))); key(l["root"], "rotation_euler", F(0.4), (0, 0, R(-20)))
    talk(l, 0.1, 2.4, base="smile", rate=3)
    pose(l, F(0.4), armR=(-90, 0, -30))
    camera((-1.4, 2.0, 3.0), (-0.7, 4.0, 2.4), (-1.35, 2.2, 3.0), (-0.7, 4.0, 2.45), 1, NF, lens=40, fstop=2.5)


def koto_close(push=0.4):
    loc_hall()
    k = koto((0, 0, 0), 180)
    blink(k, 0, DUR)
    return k


def s23():
    k = koto_close()
    mouth(k, 1, "flat"); brows(k, 1, "sad"); brows(k, F(3.0), "normal")
    pose(k, 1, armL=(-100, 0, -40), neck=(20, 0, 0))
    pose(k, F(2.4), armL=(-100, 0, -40), neck=(20, 0, 0)); pose(k, F(3.2), armL=(0, 0, 0), neck=(0, 0, 0))
    camera((0.4, 2.8, 2.4), (0, 0, 2.0), (0.3, 2.3, 2.4), (0, 0, 2.1), 1, NF, lens=45, fstop=2.0)


def s24():
    k = koto_close()
    mouth(k, 1, "flat"); brows(k, 1, "angry")
    talk(k, 1.05, 1.9, base="smile", rate=5)
    pose(k, 1, neck=(0, 0, 0)); pose(k, F(0.9), neck=(-8, 0, 0)); pose(k, F(1.2), neck=(3, 0, 0))
    camera((0, 2.2, 2.35), (0, 0, 2.3), (0, 1.5, 2.35), (0, 0, 2.32), 1, NF, lens=55, fstop=1.8)


def s25():
    loc_hall()
    crowd = hall_crowd(n_cols=9, stand_t=0.15, pitch=2.3)
    camera((0, 11.5, 4.0), (0, 3, 1.8), (0, 11.0, 3.6), (0, 3, 2.0), 1, NF, lens=24, fstop=None, shake=0.03)


def s26():
    loc_hall()
    crowd = hall_crowd(stand_t=-10, pitch=2.4)
    for k, c in enumerate(crowd):
        mouth(c, 1, "smile")
        for t in [0.2 * i for i in range(14)]:
            sgn = 1 if (round(t / 0.2) + k // 10) % 2 else -1   # 同じ列は同じ向きに振る（腕が重ならない）
            pose(c, F(t), armR=(-160 - 8 * sgn, 0, 0), armL=(-160 + 8 * sgn, 0, 0))
    camera((-5, 11.5, 6), (0, 3, 1.5), (-4, 11.5, 6.2), (0.5, 3, 1.5), 1, NF, lens=24, fstop=None)


def s27():
    loc_hall()
    m = mayor((0, 11.6, 1.2), 0)
    blink(m, 0, DUR)
    gavel = empty("gavel", None, (0, 0, 0))
    cyl("gavelhandle", 0.04, 0.5, mat("gavelwood", (0.4, 0.22, 0.1), 0.4), gavel, (0, 0, 0)).rotation_euler.x = R(90)
    box("gavelhead", (0.35, 0.18, 0.18), mat("gavelwood", (0.4, 0.22, 0.1)), gavel, (0, -0.5, 0), bevel=0.03)
    key(gavel, "location", 1, (-0.7, 11.2, 4.0)); key(gavel, "location", F(0.5), (-0.9, 10.5, 1.25))
    key(gavel, "rotation_euler", 1, (0, 0, 0)); key(gavel, "rotation_euler", F(0.5), (R(80), R(30), 0))
    pose(m, 1, armR=(-175, 0, -10)); pose(m, F(0.3), armR=(-30, 0, -20))
    mouth(m, F(0.4), "open"); brows(m, F(0.4), "up")
    talk(m, 0.9, 2.5, base="open", rate=5)
    camera((0.3, 8.6, 2.8), (0, 11.6, 3.1), (0.2, 9.2, 2.9), (0, 11.6, 3.15), 1, NF, lens=40, fstop=2.5)


def s28():
    loc_hall()
    k = koto((0, 4, 0), 180)
    blink(k, 0, DUR); mouth(k, 1, "smile")
    ang = [i * 36 for i in range(10)]
    import math as _m
    for i, a in enumerate(ang):
        x, y = 3.5 * _m.sin(R(a)), 4 + 3.5 * _m.cos(R(a))
        m = mob(f"r{i}", (x, y, 0), a + 180 if True else 0, seed=60 + i, band=True)
        m["root"].rotation_euler.z = _m.atan2(-x, (y - 4)) + _m.pi
        mouth(m, 1, "smile"); blink(m, 0, DUR, seed=i)
        for t in (0.4 + 0.15 * i, 1.6 + 0.12 * i, 2.8 + 0.1 * i):
            pose(m, F(t), neck=(15, 0, 0)); pose(m, F(t + 0.3), neck=(0, 0, 0))
    camera((-3.0, -2.6, 8.6), (0, 4, 1.0), (3.0, -2.6, 8.6), (0, 4, 1.0), 1, NF, lens=27, fstop=None)


def s29():
    loc_home()
    bpy.data.lights["ceiling"].energy = 120
    m = mother((-6.0, 4.0, 0), 0)
    k = koto((-6.0, 2.4, 0), 180)
    for ch in (m, k):
        blink(ch, 0, DUR, seed=len(ch["name"]))
    mouth(m, 1, "smile"); mouth(k, 1, "flat")
    talk(k, 1.2, 3.9, base="smile", rate=5)
    brows(m, F(2.0), "sad")
    camera((-3.6, 4.9, 2.5), (-6.0, 3.0, 2.1), (-3.8, 4.7, 2.45), (-6.0, 2.8, 2.15), 1, NF, lens=30, fstop=3.5)


def s30():
    loc_home()
    bpy.data.lights["ceiling"].energy = 120
    m = mother((-6.0, 4.0, 0), 0)
    k = koto((-6.0, 2.6, 0), 180)
    for ch in (m, k):
        blink(ch, 0, DUR, seed=len(ch["name"]))
        mouth(ch, 1, "smile")
    key(m["root"], "location", 1, (-6.0, 4.0, 0)); key(m["root"], "location", F(0.6), (-6.0, 3.25, 0))
    pose(m, 1, armR=(0, 0, 0), armL=(0, 0, 0)); pose(m, F(0.7), armR=(-80, 0, 35), armL=(-80, 0, -35))
    pose(k, 1, armR=(0, 0, 0), armL=(0, 0, 0)); pose(k, F(0.9), armR=(-75, 0, 30), armL=(-75, 0, -30))
    pose(k, 1, neck=(0, 0, 0)); pose(k, F(0.9), neck=(0, 0, -80))   # 顔を横に向けて母に寄せる
    pose(m, 1, neck=(0, 0, 0)); pose(m, F(0.9), neck=(0, 0, 50))
    brows(m, 1, "sad"); brows(k, 1, "sad")
    camera((-3.2, 3.0, 2.4), (-6.0, 3.0, 2.0), (-3.6, 3.0, 2.35), (-6.0, 3.0, 2.05), 1, NF, lens=35, fstop=2.5)


def s31():
    jars = loc_office()
    m = mayor((0.6, 2.4, 0), 200)
    blink(m, 0, DUR); brows(m, 1, "angry")
    talk(m, 0.5, 4.3, base="smile", rate=5)
    camera((-2.5, -2.5, 2.2), (0.3, 3.0, 2.4), (-2.0, -1.8, 2.2), (0.3, 3.0, 2.4), 1, NF, lens=30, fstop=2.8)


def s32():
    jars = loc_office()
    j = jars[13]   # 2段目の中央付近
    lab = plane("label", 0.34, 0.21, mat("label_mother.png", (1, 1, 1), 0.7, image="label_mother.png"), j, (0, -0.245, 0.25),
                rot=(R(90), 0, 0))
    x, y, z = j.location
    camera((x + 0.6, y - 3.0, z + 0.6), (x, y, z + 0.3), (x + 0.05, y - 1.0, z + 0.32), (x, y, z + 0.3), 1, NF, lens=40, fstop=2.0)
