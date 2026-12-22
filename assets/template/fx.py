# この作品だけの画面演出。compose.py は直接変えず、ここに足す（続編を作るとき new_project.sh が引き継ぐ）
#   関数を書いて UI に登録すると、shots.py の ui で (開始秒, 終了秒, "名前", 値) として使える。check.py も名前を認識する
#   im は RGBA の画像。540幅と1080幅の両方で描くので、大きさは im.width に対する割合で決める
#
# def darken(im, t, t0, t1, val):
#     """画面を暗くする。値は濃さ 0〜1"""
#     from PIL import Image
#     im.alpha_composite(Image.new("RGBA", im.size, (0, 0, 0, int(255 * float(val)))))
UI = {}   # 例: {"darken": darken}
