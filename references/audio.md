# 声・効果音・BGM

## 声（AivisSpeech）

起動（裏で実行。最初の1回は読み込みに時間がかかる）：
```
/Applications/AivisSpeech.app/Contents/Resources/AivisSpeech-Engine/run --host 127.0.0.1 --port 10101 --use_gpu
```
既に動いていれば起動しない。終わったら、自分が起動したものだけ止める。声の一覧は `curl -s http://127.0.0.1:10101/speakers`。

導入済みで、商用利用できると確認した声（ACML 1.0、2026年12月時点）：

| 声 | 向く役 | スタイルID |
|---|---|---|
| まお | 少女・語り | ノーマル888753760 ふつー…761 あまあま…762 おちつき…763 からかい…764 せつなめ…765 |
| 阿井田 茂 | 低い大人・権力者・先生 | ノーマル1310138976 Calm…977 Far…978 Heavy…979 Mid…980 Shout…981 Surprise…982 |
| にせ | うるさい少年 | 1937616896 |
| TANAKA | 威勢のいい男性 | ノーマル1628969216 Anger…217 Happy…218 Silly…219 surprise…220 |
| 澤原 玄二郎 | 取り巻き・大人 | ノーマル2029042368 close…369 close-shout…370 far…371 far-shout…372 |

（「…」は前の数字の続き。まおの「ふつー」は888753761）

- 語りの速さは `episode.py` の `NARR_SPEED`、セリフの速さは `LINES` の話速。スピード感に合わせて両方をそろえる
- 語りとノートの文は `shots.py` の字幕から自動で作られる。セリフは `episode.py` の `LINES` に書き、`sfx` に `v:名前` で置く
- 出力のカナで読みを確かめる。「1文字」は「ヒトモジ」と読まれた。数字＋助数詞、固有名詞は `YOMI` に入れるか、`LINES` にひらがなで書く。数字で始まる語は別の数字の途中には効かないので、「1分」と「11分」は別々に入れる
- 大合唱は、同じ接頭辞の名前で10人分ほど作り、`sfx` に `g:接頭辞` を1つ置く（例：`d05_all_1`〜`d05_all_10` を作り、`g:d05_all_`）

## 同梱の音（自作なので権利の心配なし）

- 効果音：coin coin_rain don kiran heart page eraser tv_noise gavel_drop car_door whoosh pop boom jaan beep（機械の音） tick（時計） crack（ひび） shatter（割れる）
- 環境・群衆：street night dishes murmur gasp laugh cheer
- BGM：bgm_comic（軽快） bgm_quiet（静か） bgm_ominous（不穏） bgm_hope（希望） bgm_climax（最高潮） bgm_warm（温かい）

`murmur` は「え、今の聞いた？」など、どの話にも合う言葉のざわめき。作品に合わせたいときは `episode.py` の `MURMUR` を書き換えて作り直す（下の「音を足す」）。

音量の目安：セリフ1.0、効果音0.4〜1.0、環境音0.2〜0.6、BGM 0.16〜0.28。`bgm_ominous` と `bgm_climax` は元が大きいので低め。全体は−15 LUFSに自動でそろう。場面ごとの自動調整はしないので、付けた音量の差がそのまま残る（小さくした所は小さいまま）。

## 音を足す

`audio.py` に関数を足し、numpyとscipyを入れた一時的な環境で動かす（システムのPythonには入れない）：
```
python3 -m venv 一時フォルダ/av && 一時フォルダ/av/bin/pip install numpy scipy
一時フォルダ/av/bin/python audio.py murmur 新しい音の名前
```
ユーザーが用意した曲は `audio/sfx/名前.wav`（flac・mp3も可）に置けば `s:名前` やBGMとして使える。
