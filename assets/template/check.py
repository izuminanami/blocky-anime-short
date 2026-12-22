# 描く前・渡す前の点検。  python3 check.py voice      台本データと声（scenes.py を書く前）
#                         python3 check.py            それに加えて scenes.py の関数
#                         python3 check.py preview|final  それに加えてコマ数と完成動画
import difflib, json, os, re, subprocess, sys, unicodedata
import episode as EP, shots as SH, voices as V, fx
from compose import audio_path, segments, title_size, wrap, fit, font, W, S
from fontset import W8, W6, MARU, load
import shotsig

ARG = sys.argv[1] if len(sys.argv) > 1 else ""
if ARG not in ("", "voice", "preview", "final"): sys.exit("使い方: python3 check.py [voice|preview|final]")
HERE = os.path.dirname(os.path.abspath(__file__))
bad, warn, differ = [], [], []
def plain(x): return re.sub(r"[\W_ー]", "", x)
src = open(os.path.join(HERE, "scenes.py")).read()
man = os.path.join(V.OUT, "manifest.json")
man = json.load(open(man)) if os.path.exists(man) else {}
ids = [s["id"] for s in SH.SHOTS]
if len(set(ids)) != len(ids): bad.append("ショットIDが重複")
st, total = SH.starts()

def is2d(s): return any(u[2] == "end" for u in s.get("ui", []))

# 字がフォントにあるか（ないと□になる）
def missing(text, spec):
    f = load(spec, 40); no = bytes(f.getmask("\U0010FFFE"))
    return {c for c in text if not c.isspace() and bytes(f.getmask(c)) == no}

def calc_error(val):
    """「3文字 × 1円 × 10倍 ＝ 30円」「50円 − 3文字 × 10円 ＝ 20円」を検算する。合えば None"""
    s = unicodedata.normalize("NFKC", re.sub(r"「.*?」", "", re.sub("[【】〔〕]", "", val.split("@")[0]))).replace(",", "")
    s = re.sub("[−–]", "-", s).replace("×", "*").replace("÷", "/")
    parts = [p for p in s.split("=") if re.search(r"\d", p)]
    if len(parts) < 2 or not re.search(r"[*/+-]", parts[-2].strip()[1:]): return None
    unit = {"": 1, "万": 1e4, "億": 1e8}
    num = lambda m: str(float(m[1]) * unit[m[2] or ""])
    ex = re.sub(r"(\d+(?:\.\d+)?)\s*(万|億)?", num, parts[-2])
    ex = re.sub(r"[^\d.*/+()\s-]", " ", ex)
    a = re.search(r"(-?)\s*(\d+(?:\.\d+)?)\s*(万|億)?", parts[-1])
    try: got = eval(ex, {"__builtins__": {}})
    except (SyntaxError, TypeError, ZeroDivisionError): return "?"
    want = float(a[1] + a[2]) * unit[a[3] or ""]
    tol = 0.5 * 10 ** -len(a[2].partition(".")[2]) * unit[a[3] or ""] if "/" in ex else 1e-6   # 割り算は書いた桁までの四捨五入を許す
    return None if abs(got - want) <= tol + 1e-6 else f"{got:g}"

def font_ng(where, text, spec=W8):
    if m := missing(str(text), spec): bad.append(f"{where}: フォントにない字 {m}")

font_ng("episode.py", "".join((*EP.TITLE, EP.EPISODE, EP.SUBTITLE, *EP.END))); font_ng("episode.py", EP.BAND_LABEL, W6)
for x in EP.TITLE:
    if title_size(x) < 50: warn.append(f"題名「{x}」が長く、字が小さくなる（{title_size(x):.0f}／通常64）")
UI2D = ("title", "end", "band", "calc", "tv", "write", "write_erase", "flash")

for s in SH.SHOTS:
    i, d = s["id"], s["dur"]
    if ARG != "voice" and not is2d(s) and not re.search(rf"^def {i}\(", src, re.M): bad.append(f"{i}: scenes.py に関数がない")
    for a, b, text, kind in s.get("subs", []):
        if kind not in ("narr", "note", "line", "big"): bad.append(f"{i}: 字幕の種類 {kind}")
        if not 0 <= a < b <= d: bad.append(f"{i}: 字幕の時刻が範囲外「{text}」")
        font_ng(i, text, MARU if kind == "note" else W8)
        if kind in ("narr", "line"):
            z = fit(text, 66 if kind == "narr" else 74)
            if len(wrap(segments(text, None), font(W8, z * S), W * 0.9)) > 2: warn.append(f"{i}: 字幕が3行以上「{text}」。文を短くするか2つに分ける")
        elif kind == "note" and len(wrap(segments(text, None), font(MARU, 58 * S), W * 0.756)) > 3: warn.append(f"{i}: ノートの字幕が枠からはみ出す「{text}」")
    low = sorted(x for x in s.get("subs", []) if x[3] != "big")   # big 以外は同じ場所に出る
    for x, y in zip(low, low[1:]):
        if x[1] - y[0] > 0.02: bad.append(f"{i}: 字幕が重なる「{x[2]}」と「{y[2]}」")
    # セリフの字幕と、読ませる文の見比べ（ひらがな書きの違いがあるので、大きく違うときだけ注意し、残りは表に出す）
    said = [V.read(l[2]) for _, r, _ in s.get("sfx", []) for l in EP.LINES if (r[:2] == "v:" and l[0] == r[2:]) or (r[:2] == "g:" and l[0].startswith(r[2:]))]
    for a, b, text, kind in s.get("subs", []):
        if kind not in ("line", "big"): continue
        if not said:
            warn.append(f"{i}: セリフの字幕「{text}」に声がない"); continue
        k = plain(V.read(re.sub("[【】〔〕]", "", text)))
        if not k: continue
        def near(v): return sum(m.size for m in difflib.SequenceMatcher(None, k, plain(v), False).get_matching_blocks()) / max(1, min(len(k), len(plain(v))))
        v = max(said, key=near)
        if k in plain(v): continue
        if near(v) < 0.5 and len(k) > 4: warn.append(f"{i}: 字幕「{text}」と声「{v}」が違う文に見える")
        else: differ.append((i, text, v))
    for t, text, x, y in s.get("pops", []):
        if t > d: bad.append(f"{i}: 数字の時刻が範囲外 {text}")
        font_ng(i, text)
    for a, b, kind, val in s.get("ui", []):
        if kind not in UI2D and kind not in fx.UI: bad.append(f"{i}: uiの種類 {kind}（独自の演出は fx.py の UI に登録）")
        if kind in ("band", "calc", "tv"): font_ng(i, val.split("@")[0])
        if kind in ("write", "write_erase"): font_ng(i, val, MARU)
        if kind == "flash":
            m = re.fullmatch(r"(\w+)@([\d.]+)", val); src_shot = m and next((x for x in SH.SHOTS if x["id"] == m[1]), None)
            if not src_shot or float(m[2]) >= src_shot["dur"]: bad.append(f"{i}: flash の値 {val}（ショット@秒）")
        if kind == "calc":   # 「3文字 × 1円 × 10倍 ＝ 30円」を検算
            e = calc_error(val)
            if e == "?": warn.append(f"{i}: 式を検算できない「{val}」。手で確かめる")
            elif e: bad.append(f"{i}: 計算が合わない「{val}」→ 正しくは {e}")
    for t, ref, vol in s.get("sfx", []):
        if ref.startswith("g:"):
            if not any(l[0].startswith(ref[2:]) for l in EP.LINES): bad.append(f"{i}: 大合唱の声がない {ref}")
            continue
        try: audio_path(ref)
        except FileNotFoundError: bad.append(f"{i}: 音がない {ref}"); continue
        if ref[:2] == "v:" and t + man.get(ref[2:], {}).get("sec", 0) > d + 0.15: warn.append(f"{i}: セリフ {ref} が次のショットにはみ出す")
used = {r[2:] for s in SH.SHOTS for _, r, _ in s.get("sfx", []) if r[:2] == "v:"} 
grp = tuple(r[2:] for s in SH.SHOTS for _, r, _ in s.get("sfx", []) if r[:2] == "g:")
for l in EP.LINES:
    if l[0] not in used and not (grp and l[0].startswith(grp)): warn.append(f"セリフ {l[0]} がどのショットでも使われていない")
for job in V.jobs():
    name = job[0]; m = man.get(name)
    try: sg = V.sig(job)
    except (KeyError, TypeError): bad.append(f"{name}: 声の指定 {job[1]} が CAST にない"); continue
    if not m: bad.append(f"声がない {name}（voices.py を実行）")
    elif m.get("sig") != sg: bad.append(f"{name}: 声が今の台本と違う（voices.py を実行）")
    elif m["rate"] > 1.25: warn.append(f"{name}: 早口 x{m['rate']}。ショットを伸ばすか文を短く")
# 語りが、ほかの語りやセリフと同時に鳴らないか（セリフどうしの重なりは演出で使うので見ない）
sec = lambda n: man.get(n, {}).get("sec", 0)
talk = [(st[i] + a, st[i] + a + sec(n), n, True) for i, a, n, *_ in V.narration()]
for s in SH.SHOTS:
    for t, r, _ in s.get("sfx", []):
        k = r[2:]; at = st[s["id"]] + t
        if r[:2] == "v:": talk.append((at, at + sec(k), k, False))
        elif r[:2] == "g:": talk.append((at, at + max([sec(l[0]) for l in EP.LINES if l[0].startswith(k)], default=0), r, False))
talk.sort()
for x, p in enumerate(talk):
    for q in talk[x + 1:]:
        if (p[3] or q[3]) and (o := min(p[1], q[1]) - q[0]) > 0.05: warn.append(f"語りと声が {o:.1f}秒 重なる: {p[2]} と {q[2]}（{q[0]:.1f}秒ごろ）")
for a, b, n, v in SH.BGM:
    if a not in ids or b not in ids or ids.index(a) > ids.index(b): bad.append(f"BGMの区間 {a}-{b}")
    try: audio_path("s:" + n)
    except FileNotFoundError: bad.append(f"BGMがない {n}")

if ARG in ("preview", "final"):
    mode = ARG; root = os.path.join(HERE, "render" if mode == "final" else "preview")
    stale, unknown = [], []
    for s in SH.SHOTS:
        p = os.path.join(root, s["id"]); want = round(s["dur"] * 30)
        n = len([f for f in os.listdir(p) if f.startswith("f_")]) if os.path.isdir(p) else 0
        if is2d(s): continue
        if n != want: bad.append(f"{s['id']}: コマ数 {n}/{want}"); continue
        f = os.path.join(p, "sig.txt")
        if not os.path.exists(f): unknown.append(s["id"])
        elif open(f).read().strip() != shotsig.sig(s["id"]): stale.append(s["id"])
    if stale: (warn if "frames" in sys.argv else bad).append(f"描いた後に3D・画像・秒数を変えたショット → ./render.sh {mode} {' '.join(stale)}")
    if unknown: warn.append(f"描いたときの記録がなく、今の3Dと同じか分からない: {' '.join(unknown)}")
    mp4 = os.path.join(HERE, f"{EP.NAME}_{mode}.mp4")
    if "frames" not in sys.argv:
        if not os.path.exists(mp4): bad.append("動画がない")
        else:
            src = [os.path.join(HERE, f) for f in ("shots.py", "episode.py", "compose.py", "fx.py")] + [os.path.join(root, i) for i in ids]
            src += [os.path.join(V.OUT, j[0] + ".wav") for j in V.jobs()]
            for r in {r for s in SH.SHOTS for _, r, _ in s.get("sfx", []) if r[:2] == "s:"} | {"s:" + b[2] for b in SH.BGM}:
                try: src.append(audio_path(r))
                except FileNotFoundError: pass
            if any(os.path.getmtime(p) > os.path.getmtime(mp4) for p in src if os.path.exists(p)): bad.append(f"動画が台本・声・絵より古い（compose.py {mode} を実行）")
            j = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "stream=width,height:format=duration", "-of", "json", mp4]))
            sec = float(j["format"]["duration"]); v = j["streams"][0]
            if abs(sec - total) > 0.2: bad.append(f"動画の長さ {sec:.1f}s ≠ {total:.1f}s")
            e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", mp4, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
            lufs, pk = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+)", e)[-1])
            print(f"動画 {v['width']}x{v['height']} {sec:.1f}s  音量 {lufs} LUFS  ピーク {pk} dBFS")
            if not -17 < lufs < -13 or pk > -0.5: warn.append("音量が目標（−15 LUFS）から外れている")

goal = getattr(EP, "LENGTH", None)
if goal and abs(total - goal) > goal * 0.1: warn.append(f"合計 {total:.1f}秒が目標の {goal}秒から1割以上ずれている")
print(f"{len(ids)}ショット  合計 {total:.1f}秒  平均 {total / len(ids):.1f}秒/ショット" + (f"  目標 {goal}秒" if goal else ""))
if any(s.get("pops") for s in SH.SHOTS):
    print("― 飛び出す数字とその場のセリフ（作品のルールと合うか目で確かめる。文字数は記号を除く）")
    for s in SH.SHOTS:
        if s.get("pops"):
            ls = [re.sub(r"[【】〔〕\W_]", "", x[2]) for x in s.get("subs", []) if x[3] in ("line", "big")]
            print("  ", s["id"], sorted({p[1] for p in s["pops"]}), [f"{x}={len(x)}文字" for x in ls])
if differ:
    print("― 字幕と読ませる文が違うセリフ（表記だけの違いか目で確かめる）")
    for i, a, b in differ: print("  ", i, a, "／", b)
for w in warn: print("注意:", w)
for b in bad: print("NG:", b)
print("CHECK_NG" if bad else "CHECK_OK"); sys.exit(bool(bad))
