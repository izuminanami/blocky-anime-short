# 3Dシーンで使う文字入りテクスチャを作る（ノート・ルールブック・瓶のラベル・看板）
import os
from fontset import W8, W6, MARU, load
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "tex")
os.makedirs(OUT, exist_ok=True)


def page(name, lines, size=(1024, 1400), font=MARU, fs=96, color=(40, 40, 50), ruled=True, bg=(250, 248, 240)):
    im = Image.new("RGB", size, bg)
    d = ImageDraw.Draw(im)
    if ruled:
        for y in range(160, size[1], 110):
            d.line([(60, y), (size[0] - 60, y)], fill=(185, 205, 230), width=3)
    f = load(font, fs)
    y = 200
    for ln in lines:
        d.text((size[0] / 2, y), ln, font=f, fill=color, anchor="mm")
        y += int(fs * 1.5)
    im.save(os.path.join(OUT, name + ".png"))


def sign(name, text, bg, fg=(255, 255, 255), size=(1024, 256), fs=150, font=W8):
    im = Image.new("RGB", size, bg)
    d = ImageDraw.Draw(im)
    d.text((size[0] / 2, size[1] / 2), text, font=load(font, fs), fill=fg, anchor="mm")
    im.save(os.path.join(OUT, name + ".png"))


# ノート
page("note_blank", [])
page("note_seeno", ["", "せーの"], fs=260)
page("note_signal", ["私が合図します。", "一緒に", "「反対」と", "言って"], fs=120)
page("note_cover", [], ruled=False, bg=(240, 200, 60))

# ルールブック（第48条を含むページ）
rule = Image.new("RGB", (1024, 1400), (245, 238, 220))
d = ImageDraw.Draw(rule)
fh = load(W6, 54)
fb = load(MARU, 34)
fs_ = load(MARU, 24)
d.text((512, 90), "声の町　規則集", font=fh, fill=(60, 40, 30), anchor="mm")
y = 180
body = [("第45条", "声の残高は、他人に譲ることができる。"),
        ("第46条", "心の中の声には、料金はかからない。"),
        ("第47条", "残高が0になった者は、声を出せない。")]
for h, t in body:
    d.text((80, y), h, font=fb, fill=(80, 50, 40)); d.text((230, y), t, font=fb, fill=(60, 50, 45)); y += 70
y += 20
CLAUSE_Y = y
y += 215
for i in range(49, 56):
    d.text((80, y), f"第{i}条", font=fs_, fill=(120, 100, 90))
    d.text((200, y), "……" * 9, font=fs_, fill=(150, 140, 130)); y += 48
# 第48条は少し大きく。強調版（黄色のマーカーを文字の下に引いたもの）も作る
def clause(im, marked):
    d = ImageDraw.Draw(im); y = CLAUSE_Y; f = load(W6, 48)
    d.rectangle([50, y - 10, 974, y + 165], fill=(255, 222, 60) if marked else None, outline=(200, 160, 60), width=4)
    d.text((66, y + 34), "第48条", font=load(W6, 40), fill=(170, 20, 20), anchor="lm")
    d.text((236, y + 34), "同じ言葉を同時に言った場合、", font=f, fill=(40, 25, 20), anchor="lm")
    d.text((236, y + 112), "料金は人数で割り勘とする。", font=f, fill=(40, 25, 20), anchor="lm")
    return im
clause(rule.copy(), True).save(os.path.join(OUT, "rulebook_hl.png"))
clause(rule, False).save(os.path.join(OUT, "rulebook.png"))

# 瓶のラベル
for name, txt, sub in [("label_mother", "コトの母", "10年分の声"), ("label_a", "八百屋", "3年分の声"),
                       ("label_b", "パン屋", "5年分の声"), ("label_c", "郵便屋", "7年分の声")]:
    im = Image.new("RGB", (512, 320), (235, 225, 200))
    d = ImageDraw.Draw(im)
    d.rectangle([12, 12, 500, 308], outline=(120, 90, 60), width=6)
    d.text((256, 120), txt, font=load(W8, 86), fill=(60, 30, 20), anchor="mm")
    d.text((256, 230), sub, font=load(W6, 56), fill=(120, 40, 30), anchor="mm")
    im.save(os.path.join(OUT, name + ".png"))

# 看板・横断幕
sign("sign_yaoya", "八百屋", (40, 120, 60))
sign("sign_pan", "パン", (180, 110, 50))
sign("sign_hon", "本屋", (60, 80, 150))
sign("sign_kissa", "喫茶", (120, 60, 50))
sign("banner_hall", "町民集会　〜声の料金について〜", (150, 30, 40), fs=90, size=(2048, 256))
sign("monitor_idle", "町長からのお知らせ", (20, 40, 90), fs=110)
print("TEX_OK")
