# レンダー済みショットに字幕・金額演出・UIを重ね、音をミックスして1本の動画にする
#   python3 compose.py preview|final
import multiprocessing, os, sys, math, re, random, subprocess, shutil
from fontset import W8, W6, MARU, load
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import shots as SH
import episode as EP
import fx

HERE = os.path.dirname(os.path.abspath(__file__))
MODE = sys.argv[1] if len(sys.argv) > 1 else "preview"
SRC = os.path.join(HERE, "render" if MODE == "final" else "preview")
W, H = (1080, 1920) if MODE == "final" else (540, 960)
S = W / 1080
FPS = 30
OUT = os.path.join(HERE, "comp_" + MODE)
YELLOW, RED = (255, 214, 0), (255, 75, 75)
_fc = {}

def font(path, size):
    k = (path, int(size))
    if k not in _fc:
        _fc[k] = load(path, max(6, int(size)))
    return _fc[k]

def ease_pop(a):
    """0→1 で 0.5→1.15→1.0"""
    if a < 0.5: return 0.5 + 1.3 * a
    return 1.15 - 0.3 * (a - 0.5)

# ---------------------------------------------------------------- rich text
def segments(text, base):
    segs, cur, col = [], "", base
    for ch in text:
        if ch in "【〔":
            if cur: segs.append((cur, col))
            cur, col = "", YELLOW if ch == "【" else RED
        elif ch in "】〕":
            if cur: segs.append((cur, col))
            cur, col = "", base
        else:
            cur += ch
    if cur: segs.append((cur, col))
    return segs

NO_HEAD = "、。，．！？!?」』）】〕…・ーぁぃぅぇぉっゃゅょァィゥェォッャュョ"   # 行の先頭に置かない字

def wrap(segs, f, maxw):
    """読点・句点など区切りのよい所で2行に分け、それでも長ければ文字単位で折り返す"""
    plain = "".join(t for t, _ in segs)
    if f.getlength(plain) > maxw:
        cands = [i + 1 for i, ch in enumerate(plain[:-1]) if ch in "、。！？ 」" and plain[i + 1] not in NO_HEAD and not (ch == "」" and plain[i + 1] in "もはのをとがに")]
        if cands:
            mid = len(plain) / 2
            cut = min(cands, key=lambda i: abs(i - mid))
            first, second, pos = [], [], 0
            for t, col in segs:
                if pos + len(t) <= cut: first.append((t, col))
                elif pos >= cut: second.append((t, col))
                else:
                    first.append((t[:cut - pos], col)); second.append((t[cut - pos:], col))
                pos += len(t)
            if f.getlength("".join(t for t, _ in first)) <= maxw and f.getlength("".join(t for t, _ in second)) <= maxw:
                return [first, second]
    return _wrap_chars(segs, f, maxw)

def _wrap_chars(segs, f, maxw):
    chars = [(ch, col) for t, col in segs for ch in t]
    lines, line = [], []
    for c in chars:
        if line and f.getlength("".join(x for x, _ in line) + c[0]) > maxw:
            k = len(line)          # 句読点などが行頭に来るなら、前の字ごと次の行へ送る
            head = c[0]
            while k > 1 and head in NO_HEAD:
                k -= 1; head = line[k][0]
            if head in NO_HEAD: k = len(line)
            lines.append(line[:k]); line = line[k:]
        line.append(c)
    if line: lines.append(line)
    out = []
    for ln in lines:
        m = []
        for ch, col in ln:
            if m and m[-1][1] == col: m[-1] = (m[-1][0] + ch, col)
            else: m.append((ch, col))
        out.append(m)
    return out

def fit(text, size):
    """字幕が2行に収まる大きさを返す。まず句読点で分けられる大きさ（−8まで）、だめなら字の途中で折っても2行になる大きさ（2割減まで）"""
    segs = segments(text, None); plain = "".join(t for t, _ in segs); m = W * 0.9
    for s in range(size, size - 9, -1):
        f = font(W8, s * S); ls = wrap(segs, f, m)
        if len(ls) == 1: return s
        if len(ls) == 2 and "".join(t for t, _ in ls[0])[-1] in "、。！？ 」": return s
    for s in range(size, int(size * 0.8) - 1, -1):
        if len(wrap(segs, font(W8, s * S), m)) <= 2: return s
    return int(size * 0.8)

def title_size(text):
    """題名の帯の字の大きさ。長いときは幅に収まるまで縮める"""
    return min(64, 64 * W * 0.94 / max(1, font(W8, 64 * S).getlength(text)))

def draw_rich(im, text, cx, cy, size, base=(255, 255, 255), stroke=(0, 0, 0), sw=10, fpath=W8, maxw=None, scale=1.0, alpha=1.0):
    f = font(fpath, size * S * scale)
    maxw = (maxw or W * 0.9)
    lines = wrap(segments(text, base), font(fpath, size * S), maxw)   # 拡大・縮小の途中で改行位置が変わらないよう、等倍で決める
    lh = f.size * 1.32
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    y = cy - lh * (len(lines) - 1) / 2
    for ln in lines:
        tw = sum(f.getlength(t) for t, _ in ln)
        x = cx - tw / 2
        for t, col in ln:
            d.text((x, y), t, font=f, fill=col + (255,), anchor="lm", stroke_width=int(sw * S * scale), stroke_fill=stroke + (255,))
            x += f.getlength(t)
        y += lh
    if alpha < 1:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    im.alpha_composite(layer)

def rrect(d, box, r, fill, outline=None, width=0):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)

# ---------------------------------------------------------------- elements
def title_bar(im):
    d = ImageDraw.Draw(im)
    top, h = int(H * 0.055), int(H * 0.115)
    d.rectangle([0, top, W, top + h], fill=(0, 0, 0, 235))
    d.text((W / 2, top + h * 0.3), EP.TITLE[0], font=font(W8, title_size(EP.TITLE[0]) * S), fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, top + h * 0.74), EP.TITLE[1], font=font(W8, title_size(EP.TITLE[1]) * S), fill=YELLOW, anchor="mm")

def subtitle(im, t, t0, t1, text, kind):
    a = min(1.0, (t - t0) / 0.12)
    sc = 0.85 + 0.15 * a
    fade = min(1.0, (t1 - t) / 0.15)
    if kind == "narr":
        draw_rich(im, text, W / 2, H * 0.74, fit(text, 66), base=(235, 243, 255), stroke=(15, 25, 55), sw=9, scale=sc, alpha=min(a, fade))
    elif kind == "line":
        draw_rich(im, text, W / 2, H * 0.74, fit(text, 74), scale=sc, alpha=min(a, fade))
    elif kind == "note":
        layer = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        bw, bh = W * 0.84, H * 0.16
        cx, cy = W / 2, H * 0.73
        rrect(d, [cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], int(24 * S), (252, 250, 240, int(240 * min(a, fade))))
        for k in range(1, 4):
            yy = cy - bh / 2 + bh * k / 4
            d.line([cx - bw / 2 + 30 * S, yy, cx + bw / 2 - 30 * S, yy], fill=(170, 195, 230, int(200 * min(a, fade))), width=max(1, int(3 * S)))
        im.alpha_composite(layer)
        draw_rich(im, text, cx, cy, 58, base=(40, 40, 55), stroke=(252, 250, 240), sw=0, fpath=MARU, maxw=bw * 0.9, alpha=min(a, fade))
    elif kind == "big":
        p = min(1.0, (t - t0) / 0.18)
        sc = 1.6 - 0.6 * p
        jit = (random.uniform(-1, 1) * 8 * S, random.uniform(-1, 1) * 8 * S) if t - t0 < 1.2 else (0, 0)
        draw_rich(im, "【" + text + "】", W / 2 + jit[0], H * 0.55 + jit[1], 190, stroke=(180, 20, 20), sw=16, scale=sc, alpha=fade)

def coin_pop(im, t, t0, text, x, y):
    age = t - t0
    if age < 0 or age > 1.1:
        return
    sc = ease_pop(min(1.0, age / 0.18))
    rise = -H * 0.07 * min(1.0, age / 1.0)
    alpha = 1.0 if age < 0.8 else max(0.0, 1 - (age - 0.8) / 0.3)
    f = font(W8, 64 * S * sc * (0.8 if len(text) > 5 else 1.0))
    cx, cy = W * x, H * y + rise
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    tw = f.getlength(text)
    r = f.size * 0.42
    if "円" in text:   # お金のときだけコインを付ける
        ccx = cx - tw / 2 - r * 1.3
        d.ellipse([ccx - r, cy - r, ccx + r, cy + r], fill=(255, 200, 40, 255), outline=(170, 110, 0, 255), width=max(1, int(4 * S)))
        d.text((ccx, cy), "円", font=font(W8, r * 1.1), fill=(170, 110, 0), anchor="mm")
    d.text((cx, cy), text, font=f, fill=(40, 170, 90) if text.startswith(("+", "＋")) else (255, 70, 60), anchor="mm", stroke_width=int(8 * S * sc), stroke_fill=(255, 255, 255))
    if alpha < 1:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    im.alpha_composite(layer)

def band_ui(im, t, t0, t1, val):
    x, y = 0.66, 0.56
    if "@" in val:
        val, pos = val.split("@"); x, y = map(float, pos.split(","))
    a = min(1.0, (t - t0) / 0.15); fade = min(1.0, (t1 - t) / 0.15)
    al = int(255 * min(a, fade))
    sc = ease_pop(a)
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    bw, bh = 300 * S * sc, 130 * S * sc
    cx, cy = W * x, H * y
    rrect(d, [cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], int(22 * S), (10, 25, 40, int(al * 0.85)), (60, 220, 255, al), max(1, int(5 * S)))
    d.text((cx, cy - bh * 0.24), EP.BAND_LABEL, font=font(W6, 30 * S * sc), fill=(150, 230, 255, al), anchor="mm")
    d.text((cx, cy + bh * 0.16), val, font=font(W8, 62 * S * sc), fill=(255, 255, 255, al), anchor="mm")
    im.alpha_composite(layer)

def calc_ui(im, t, t0, t1, text):
    y = 0.47
    if "@" in text:   # 縦位置の指定
        text, y = text.split("@"); y = float(y)
    a = min(1.0, (t - t0) / 0.2); fade = min(1.0, (t1 - t) / 0.2)
    al = min(a, fade)
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    bw, bh = W * 0.9, H * 0.1
    cx, cy = W / 2, H * y
    rrect(d, [cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], int(26 * S), (20, 10, 10, int(215 * al)), (255, 90, 80, int(255 * al)), max(1, int(5 * S)))
    im.alpha_composite(layer)
    draw_rich(im, text, cx, cy, 46, stroke=(20, 10, 10), sw=0, maxw=bw * 0.92, alpha=al)

def tv_ui(im, t, label):
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    for yy in range(0, H, max(2, int(6 * S))):
        d.line([0, yy, W, yy], fill=(0, 0, 0, 28))
    rrect(d, [W * 0.05, H * 0.19, W * 0.6, H * 0.235], int(10 * S), (200, 30, 40, 235))
    d.text((W * 0.325, H * 0.2125), label, font=font(W8, 40 * S), fill=(255, 255, 255), anchor="mm")
    if int(t * 2) % 2 == 0:
        d.ellipse([W * 0.82, H * 0.198, W * 0.85, H * 0.215], fill=(255, 40, 40, 255))
    d.text((W * 0.9, H * 0.2065), "LIVE", font=font(W8, 34 * S), fill=(255, 255, 255), anchor="mm")
    im.alpha_composite(layer)

def title_card(im, t):
    p = min(1.0, t / 0.2)
    sc = 2.2 - 1.2 * p
    dark = Image.new("RGBA", im.size, (0, 0, 0, int(120 * p))); im.alpha_composite(dark)
    if EP.EPISODE: draw_rich(im, EP.EPISODE, W / 2, H * 0.40, 80, stroke=(0, 0, 0), sw=8, scale=sc)
    draw_rich(im, "【" + EP.SUBTITLE + "】", W / 2, H * 0.50, min(220, 900 / max(1, len(EP.SUBTITLE))), stroke=(0, 0, 0), sw=16, scale=sc)

def write_ui(im, t, t0, t1, text, erase):
    """ノートに手書きで書いていく（画面中央）"""
    n = len(text)
    wt = (t1 - t0) * (0.55 if erase else 0.9)
    k = max(0, min(n, int(n * (t - t0) / wt) + 1)) if t >= t0 else 0
    alpha = 1.0
    if erase and t > t0 + wt + 0.6:
        alpha = max(0.0, 1 - (t - (t0 + wt + 0.6)) / 0.6)
    if k == 0 or alpha <= 0:
        return
    size = 130 if n <= 4 else 92
    maxw = W * 0.88
    draw_rich(im, text[:k], W / 2, H * 0.45, size, base=(50, 50, 65), stroke=(0, 0, 0), sw=0, fpath=MARU, maxw=maxw, alpha=alpha)

def end_card(im, t):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, H], fill=(0, 0, 0, 255))
    a = min(1.0, t / 0.4)
    draw_rich(im, EP.END[0], W / 2, H * 0.5, 100, stroke=(0, 0, 0), sw=0, alpha=a)
    draw_rich(im, EP.END[1], W / 2, H * 0.58, 44, stroke=(0, 0, 0), sw=0, alpha=a * 0.8)

def flash_ui(im, t, t0, t1, val):
    """思い出した場面を一瞬よぎらせる。値は「ショット@秒」"""
    sid, sec = val.split("@")
    p = os.path.join(SRC, sid, f"f_{int(float(sec) * FPS) + 1:04d}.png")
    if not os.path.exists(p):
        raise FileNotFoundError(p)
    a = min(1.0, (t - t0) / 0.08, (t1 - t) / 0.15)
    old = Image.open(p).convert("RGBA").resize((W, H))
    old = Image.blend(old, Image.new("RGBA", (W, H), (255, 250, 225, 255)), 0.2)
    old.putalpha(int(255 * max(0.0, a))); im.alpha_composite(old)

# ---------------------------------------------------------------- frames
def compose_frames():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    jobs, gi = [], 0
    for sh in SH.SHOTS:
        jobs.append((sh, gi)); gi += int(round(sh["dur"] * FPS))
    with multiprocessing.Pool(6) as pool:
        pool.starmap(compose_shot, jobs, chunksize=1)
    return gi

def compose_shot(sh, gi):
    for sh in [sh]:
        sid = sh["id"]
        nf = int(round(sh["dur"] * FPS))
        d = os.path.join(SRC, sid)
        avail = len([f for f in os.listdir(d) if f.startswith("f_")]) if os.path.isdir(d) else 1
        for i in range(nf):
            t = i / FPS
            src = os.path.join(SRC, sid, f"f_{min(avail, i * avail // nf + 1):04d}.png")
            if os.path.exists(src):
                im = Image.open(src).convert("RGBA")
                if im.size != (W, H):
                    im = im.resize((W, H))
            else:
                im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
            uis = sh.get("ui", [])
            is_end = any(u[2] == "end" for u in uis)
            for (u0, u1, kind, val) in uis:
                if not (u0 <= t <= u1):
                    continue
                if kind == "band": band_ui(im, t, u0, u1, val)
                elif kind == "calc": calc_ui(im, t, u0, u1, val)
                elif kind == "tv": tv_ui(im, t, val)
                elif kind == "flash": flash_ui(im, t, u0, u1, val)
                elif kind in fx.UI: fx.UI[kind](im, t, u0, u1, val)
                elif kind == "title": title_card(im, t - u0)
                elif kind == "end": end_card(im, t - u0)
            for (u0, u1, kind, val) in uis:
                if kind in ("write", "write_erase") and t >= u0:
                    write_ui(im, t, u0, u1, val, erase=(kind == "write_erase"))
            if not is_end:
                title_bar(im)
            for (p0, txt, x, y) in sh.get("pops", []):
                coin_pop(im, t, p0, txt, x, y)
            for (s0, s1, txt, kind) in sh.get("subs", []):
                if s0 <= t <= s1:
                    subtitle(im, t, s0, s1, txt, kind)
            gi += 1
            im.convert("RGB").save(os.path.join(OUT, f"c_{gi:05d}.png"))
        print("composed", sid, flush=True)
    return gi

# ---------------------------------------------------------------- audio
def audio_path(ref):
    """v:声 / s:効果音。効果音はwavでもflacでもよい"""
    kind, name = ref.split(":")
    d = os.path.join(HERE, "audio", "voice" if kind == "v" else "sfx")
    for ext in (".wav", ".flac", ".mp3"):
        if os.path.exists(os.path.join(d, name + ext)):
            return os.path.join(d, name + ext)
    raise FileNotFoundError(ref)

def mix(total):
    st, _ = SH.starts()
    ends = {s["id"]: st[s["id"]] + s["dur"] for s in SH.SHOTS}
    events = []
    for sh in SH.SHOTS:
        for (t, ref, vol) in sh.get("sfx", []):
            at = st[sh["id"]] + t
            if ref.startswith("g:"):   # g:接頭辞 … その名前で始まる声を全部重ねて大合唱にする
                rnd = random.Random(1)
                for fn in sorted(os.listdir(os.path.join(HERE, "audio", "voice"))):
                    if fn.startswith(ref[2:]) and fn.endswith(".wav"):
                        events.append((at + rnd.uniform(0, 0.06), audio_path("v:" + fn[:-4]), 0.5 * vol, None))
            else:
                events.append((at, audio_path(ref), vol, None))
    import voices as MV
    for sid, a, name, _, _ in MV.narration():
        events.append((st[sid] + a, audio_path("v:" + name), 1.0, None))
    inputs, filters, labels = [], [], []
    for i, (at, path, vol, maxlen) in enumerate(events):
        inputs += ["-i", path]
        trim = f"atrim=0:{maxlen}," if maxlen else ""
        ms = int(at * 1000)
        filters.append(f"[{i}:a]{trim}aformat=sample_rates=48000:channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[e{i}]")
        labels.append(f"[e{i}]")
    n = len(events)
    for j, (a, b, name, vol) in enumerate(SH.BGM):
        t0, t1 = st[a], ends[b]
        dur = t1 - t0
        inputs += ["-stream_loop", "-1", "-i", audio_path("s:" + name)]
        ms = int(t0 * 1000)
        filters.append(f"[{n + j}:a]atrim=0:{dur:.2f},aformat=sample_rates=48000:channel_layouts=stereo,volume={vol},"
                       f"afade=t=in:d=0.6,afade=t=out:st={max(0, dur - 0.9):.2f}:d=0.9,adelay={ms}|{ms}[b{j}]")
        labels.append(f"[b{j}]")
    filters.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,atrim=0:{total:.2f}[out]")
    out = os.path.join(HERE, "audio", f"mix_{MODE}.wav"); raw = out[:-4] + ".raw.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", ";".join(filters), "-map", "[out]", "-ar", "48000", "-c:a", "pcm_f32le", raw], check=True)
    # 全体に同じ増幅をかけて −15 LUFS へ。場面ごとに自動調整しないので、山場の前の静けさが残る。飛び出た所だけ抑える
    gain = LUFS - loudness(raw)
    for _ in range(3):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", f"volume={gain:.2f}dB,alimiter=limit=0.8:level=0:attack=2:release=60", "-ar", "48000", "-c:a", "pcm_s16le", out], check=True)
        d = LUFS - loudness(out)
        if abs(d) < 0.3: break
        gain += d
    os.remove(raw)
    return out

LUFS = -15.0
def loudness(p):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    v = float(re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", e)[-1])
    return max(v, -60.0)   # 無音に近いときに増幅しすぎない

if __name__ == "__main__":
    only_audio = "audio" in sys.argv
    _, total = SH.starts()
    if not only_audio:
        compose_frames()
    wav = mix(total)
    video = os.path.join(HERE, f"{EP.NAME}_{MODE}.mp4"); tmp = video[:-4] + ".tmp.mp4"   # 書き終えてから差し替える
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", os.path.join(OUT, "c_%05d.png"), "-i", wav,
                    "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv",
                    "-c:v", "libx264", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-crf", "18" if MODE == "final" else "22",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, video)
    print("VIDEO_OK", video)
