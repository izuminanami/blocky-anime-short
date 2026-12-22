# 完成動画から各ショットの絵を抜き、一覧画像にする（目視確認用）
#   python3 sheet.py preview|final [s05 s06 ...]   → test/sheet_1.png …   ショットごとに 25% と 75%、それに写らない字幕・数字・表示があればその瞬間も足す
import glob, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
import episode as EP, shots as SH

HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, "test"); os.makedirs(T, exist_ok=True)
mode, only = sys.argv[1], sys.argv[2:]
mp4 = os.path.join(HERE, f"{EP.NAME}_{mode}.mp4"); st, _ = SH.starts()

def times(s):
    """字幕・数字・表示がどれも1回は写るように、撮る時刻を選ぶ"""
    d = s["dur"]; ts = [d * 0.25, d * 0.75]
    spans = [(t + 0.2, t + 0.8) for t, *_ in s.get("pops", [])]
    spans += [(a + min(0.25, (b - a) / 3), b - min(0.2, (b - a) / 3)) for a, b, *_ in s.get("subs", []) + s.get("ui", [])]
    for a, b in sorted(spans, key=lambda x: x[1]):
        a, b = min(a, d - 0.05), min(b, d - 0.05)
        if not any(a <= t <= b for t in ts): ts.append(b)
    return sorted(ts)

P = [(s["id"], t, st[s["id"]] + t) for s in SH.SHOTS if not only or s["id"] in only for t in times(s)]
for old in glob.glob(os.path.join(T, "sheet_*.png")): os.remove(old)   # 前回の一覧が混ざらないように

def grab(a):
    k, (sid, at, t) = a
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", mp4, "-frames:v", "1", "-vf", "scale=324:576", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    im = Image.frombytes("RGB", (324, 576), raw); ImageDraw.Draw(im).text((6, 4), f"{sid}  {at:.1f}s", fill=(255, 255, 0)); return im

with ThreadPoolExecutor(6) as ex:
    ims = list(ex.map(grab, enumerate(P)))
for n in range(0, len(ims), 12):
    part = ims[n:n + 12]; sh = Image.new("RGB", (6 * 324, 576 * ((len(part) + 5) // 6)))
    for i, im in enumerate(part): sh.paste(im, (i % 6 * 324, i // 6 * 576))
    p = os.path.join(T, f"sheet_{n // 12 + 1}.png"); sh.save(p); print(p)
