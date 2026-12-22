# 3Dの組み立て

`scenes.py` に、ショットIDと同じ名前の関数を1つずつ書く。先頭は `from stage import *`。これで `lib.py` と `stage.py` の部品、`DUR`（秒数）、`NF`（コマ数）、`F(秒)`（秒→コマ）が使える。`end` だけのショットは関数不要。

作例：教室と生徒＝`assets/template/scenes.py`、30ショット分の芝居とカメラ＝`assets/example/scenes.py`（台本データは同じ場所の `shots.py`）。似た場面を探して写すのが早い。

## 座標

- 人物は身長約2.7。足元がz=0、**正面は−Y**。`rotz=180` で+Y向き
- 顔の高さは約z=2.35、胸は1.5。隣の人とは **2.1以上** 離す（腕込みの幅が2.0）。座席で1.4に詰めてよいのは腕を下ろしたまま動かさないときだけ
- `sit()` は座面z=0.55の椅子用

## 人物

```python
character(name, shirt=, pants=, hair=, style=, skin=, extras=(), loc=, rotz=, scale=)
```
- style：boy bob pony spiky slick cap bun ／ skin：light mid tan yellow
- extras：sunglasses apron tie cardigan goldhood wristband
- `mob(name, loc, rotz, seed, simple, band)`＝通行人。遠くの大人数は `simple=True`（眉なし・軽い）
- 作例の人物（そのまま使わず、新しい話では `character()` で作る）：`koto mother leo crony mayor grocer`（引数は loc, rotz）
- 材質は名前で使い回される。色違いは別の名前にする（同じ名前だと最初の色になる）

## 芝居

| 関数 | 使い方 |
|---|---|
| `talk(c, 秒, 秒, base="smile")` | 口パク。終わると base の口になる |
| `mouth(c, コマ, "smile/frown/flat/open")` | 口の形 |
| `brows(c, コマ, "normal/angry/sad/up")` | 眉。`simple=True` の人物にはない |
| `blink(c, 0, DUR, seed=)` | まばたき。顔が映る人物全員に |
| `pose(c, コマ, armR=(x,y,z), neck=(...))` | 角度は度。部位は armR/L legR/L neck |
| `walk(c, 秒, 秒, 始点, 終点)` | 歩き |
| `show(obj, コマ, True/False)` | 出す・消す（持ち物の受け渡しなど） |
| `key(obj, "location", コマ, 値)` | 自由な動き |

腕のx：−80で前へ、−150〜−175で上へ。首のx：正で下を向く。首のz：左右を向く。

## 場所

- `loc_street()` 商店街（道はY方向、`yaoya()` `gold_car()` を足せる）
- `loc_home()` 家（食卓＝原点付近、机＝x6、玄関＝x−6）、`night_home()` 夜の机
- `loc_hall()` 集会場（舞台y12、客席y1〜8）、`hall_crowd(stand_t=秒, pitch=間隔)` 満員の客。立たせて腕を上げるなら `pitch=2.3` 以上
- `loc_office()` 棚に瓶が並ぶ暗い部屋、`tv_set()` 放送の背景
- 新しい場所は `box plane sphere cyl light world` で作る。床・壁・主役の家具2〜3点・光で十分。`world()` を忘れると背景が真っ黒になる
- 文字や絵は `texgen.py` で画像にして `plane(..., mat("x.png", (1,1,1), image="x.png"))` で貼る。描く前に `python3 texgen.py` を実行する

## カメラ

`camera(始点, 見る点, 終点, 見る点, 1, NF, lens=, fstop=, shake=)`。縦長なので人物を中央に置き、毎ショットゆっくり寄るか横へ動かす。

- 顔アップ：距離1.5〜2.5・lens 45〜55 ／ 胸から上：4〜5・40〜45 ／ 引き：10以上・24〜32
- `fstop` 2〜3で背景がぼける。文字を読ませる・群衆を見せるときは `None`
- 上から17%は題名の帯、下の74%付近に字幕が乗る。顔は画面の30〜60%の高さに

## 画面演出を足す

字幕・数字・表示は `shots.py` の `subs` `pops` `ui` に書く。前の場面を一瞬よぎらせるのは `ui` の `flash`（値は `s05@1.2`）。ほかの演出は `fx.py` に関数を書いて登録する（書き方はファイルの中）。

## つまずいた所

- **面のちらつき**：2つの面がぴったり同じ位置にあると、しま模様が出る。0.01〜0.02ずらす
- **真上から撮る**：カメラと見る点のyを0.01ずらす（同じだと向きが定まらない）
- **壁の外から撮る**：手前の壁を `bpy.data.objects.remove(...)` で外す
- **抱き合う・内緒話**：顔どうしが重なるので、首のzを回して頬を寄せる形にする
- **暗い**：`light('AREA', ...)` を顔の側に足す。日中の外は `loc_street` の明るさが基準
- **強調した文字が読めない**：色の板を重ねず、マーカー付きの画像を別に作って切り替える
- 失敗したショットは `log/sXX.log` に理由が出る
