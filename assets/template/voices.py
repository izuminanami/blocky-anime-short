# AivisSpeech（ローカル・無料）で声を作る。要：エンジンが http://127.0.0.1:10101 で起動中
#   python3 voices.py     文・声・秒数・話速が変わったものだけ作り直す → audio/voice/
import json, os, re, subprocess, urllib.parse, urllib.request
import episode as EP
import shots as SH

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "audio", "voice")
API = "http://127.0.0.1:10101"

def post(path, params, body=None):
    r = urllib.request.Request(f"{API}{path}?{urllib.parse.urlencode(params)}", method="POST",
                               data=json.dumps(body).encode() if body is not None else b"", headers={"Content-Type": "application/json"})
    return urllib.request.urlopen(r, timeout=120).read()

def style(ref):
    """"役.スタイル" → ID"""
    who, _, st = ref.partition(".")
    v = EP.CAST[who]
    return v[st] if st else v

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))

def level(p, target):
    """声ごとの音量差をそろえる"""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    gain = target - float(re.search(r"mean_volume: (\S+)", err).group(1))
    tmp = p + ".tmp.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", p, "-af", f"volume={gain}dB,alimiter=limit=0.9:level=0", tmp], check=True)
    os.replace(tmp, p)

def narration():
    """心の声とノートの文。(ショット, 開始秒, 名前, 使える秒数, 文)"""
    if not EP.NARRATOR:
        return
    for sh in SH.SHOTS:
        subs = [s for s in sh.get("subs", []) if s[3] in ("narr", "note")]
        for i, (a, b, text, kind) in enumerate(subs):
            end = subs[i + 1][0] if i + 1 < len(subs) else sh["dur"]
            yield sh["id"], a, f"n_{sh['id']}_{i}", end - a - 0.1, re.sub("[【】〔〕]", "", text)

def jobs():
    """(名前, 声, 文, 使える秒数, 話速, 音量)"""
    for _, _, name, limit, text in narration():
        yield name, EP.NARRATOR, text, round(limit, 2), getattr(EP, "NARR_SPEED", 1.0), -18.0
    for name, who, text, limit, speed in EP.LINES:
        yield name, who, text, limit, speed, -17.0

def read(text):
    """読みの置き換え。数字で始まる・終わる語は、別の数字の一部には使わない（「1分」が「11分」に当たらないように）"""
    for k, v in EP.YOMI.items():
        pre = r"(?<!\d)(?<!\d[.,．，])" if k[:1].isdigit() else ""
        post = r"(?!\d)(?![.,．，]\d)" if k[-1:].isdigit() else ""
        text = re.sub(pre + re.escape(k) + post, lambda _: v, text)
    return text

def sig(job):
    """声を作り直すべきかの目印。文・読み・声・秒数・話速のどれかが変わると変わる"""
    name, who, text, *rest = job
    return json.dumps([name, who, read(text), *rest, style(who)], ensure_ascii=False)

def make(job):
    name, who, text, limit, speed, lv = job
    text = read(text)
    p, sid, base = os.path.join(OUT, name + ".wav"), style(who), speed
    q = json.loads(post("/audio_query", {"speaker": sid, "text": text}))
    q.update(prePhonemeLength=0.02, postPhonemeLength=0.05)
    for _ in range(4):          # 秒数に収まらなければ話速を上げる
        q["speedScale"] = speed
        with open(p, "wb") as f:
            f.write(post("/synthesis", {"speaker": sid}, q))
        d = dur(p)
        if not limit or d <= limit:
            break
        speed *= d / limit * 1.03
    level(p, lv)
    print(f"{name:20} {d:5.2f}s / {limit or 0:4.1f}  x{speed:.2f}  {q.get('kana')}", flush=True)
    return dict(sec=round(d, 2), rate=round(speed / base, 2), kana=q.get("kana"))

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    mp = os.path.join(OUT, "manifest.json")
    man = json.load(open(mp)) if os.path.exists(mp) else {}
    names = set()
    for j in jobs():
        names.add(j[0]); sg = sig(j)
        if man.get(j[0], {}).get("sig") == sg and os.path.exists(os.path.join(OUT, j[0] + ".wav")):
            continue
        man[j[0]] = dict(make(j), sig=sg)
        json.dump(man, open(mp, "w"), ensure_ascii=False, indent=1)
    for old in [n for n in man if n not in names]:   # 台本から消えた声は片付ける（大合唱に混ざるのを防ぐ）
        man.pop(old)
        if os.path.exists(os.path.join(OUT, old + ".wav")): os.remove(os.path.join(OUT, old + ".wav"))
    json.dump(man, open(mp, "w"), ensure_ascii=False, indent=1)
    print("VOICE_OK", len(names))
