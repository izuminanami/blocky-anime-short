# 3Dシーンで使う文字入り画像を作る → tex/   （作例は example/texgen.py）
import os
from fontset import W8, W6, MARU, load
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex")
os.makedirs(OUT, exist_ok=True)


def page(name, lines, size=(1024, 1400), font=MARU, fs=96, color=(40, 40, 50), ruled=True, bg=(250, 248, 240)):
    """ノートや本のページ"""
    im = Image.new("RGB", size, bg); d = ImageDraw.Draw(im)
    if ruled:
        for y in range(160, size[1], 110):
            d.line([(60, y), (size[0] - 60, y)], fill=(185, 205, 230), width=3)
    y = 200
    for ln in lines:
        d.text((size[0] / 2, y), ln, font=load(font, fs), fill=color, anchor="mm"); y += int(fs * 1.5)
    im.save(os.path.join(OUT, name + ".png"))


def sign(name, text, bg, fg=(255, 255, 255), size=(1024, 256), fs=150, font=W8):
    """看板・横断幕・黒板"""
    im = Image.new("RGB", size, bg)
    ImageDraw.Draw(im).text((size[0] / 2, size[1] / 2), text, font=load(font, fs), fill=fg, anchor="mm")
    im.save(os.path.join(OUT, name + ".png"))


page("note_blank", [])
# loc_street() が使う看板
sign("sign_yaoya", "八百屋", (40, 120, 60)); sign("sign_pan", "パン", (180, 110, 50))
sign("sign_hon", "本屋", (60, 80, 150)); sign("sign_kissa", "喫茶", (120, 60, 50))
# loc_hall() が使う横断幕
sign("banner_hall", "全校集会", (150, 30, 40), fs=120, size=(2048, 256))
# この話の素材
sign("board_test", "抜き打ちテスト", (22, 78, 56), size=(1024, 256), fs=120, font=MARU)
print("TEX_OK")
