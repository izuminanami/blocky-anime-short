# 映像で使うフォント（どちらもSIL OFL 1.1・商用利用可。ライセンス文は fonts/ に同梱）
import os
from PIL import ImageFont
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
W8 = (os.path.join(D, "NotoSansJP.ttf"), 900)
W6 = (os.path.join(D, "NotoSansJP.ttf"), 700)
MARU = (os.path.join(D, "ZenMaruGothic-Medium.ttf"), None)

def load(spec, size):
    f = ImageFont.truetype(spec[0], int(size))
    if spec[1]:
        f.set_variation_by_axes([spec[1]])
    return f
