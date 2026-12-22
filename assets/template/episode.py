# 作品ごとの設定。話を作るときに書き換える（合成・声・3Dで共有）
NAME = "sigh_class_ep1"                          # 出力ファイル名の頭
TITLE = ("ため息をつくと", "1分戻る教室")         # 上の黒帯。1行目=白 2行目=黄（各10文字くらいまで）
EPISODE, SUBTITLE = "第1話", "はぁ"               # タイトルカード。短編は EPISODE = ""（話数を出さない）
END = ("第2話へつづく", "ため息をつくと【1分戻る教室】")   # 短編は ("おわり", …)
LENGTH = 14                                      # 目標の長さ（秒）。1割以上ずれると check.py が注意を出す
NARR_SPEED = 1.0                                 # 語りの話速。ゆったり0.95 / ふつう1.0 / 速い1.15 / すごく速い1.3
BAND_LABEL = "残り時間"                           # ui の band（数値表示）の見出し
MOB_WRISTBAND = False                            # モブに光る腕輪を付けるか
MURMUR = ["え、今の聞いた？", "なにそれ。", "うそでしょ。", "ねえ、どうする？"]   # audio.py murmur のざわめき

# 声：役名 → AivisSpeechのスタイルID（1つ、または 名前=ID の辞書）
CAST = {
    "hero": dict(calm=888753763, sad=888753765, normal=888753760),      # まお
    "teacher": dict(normal=1310138976, calm=1310138977, surprise=1310138982),   # 阿井田 茂
}
NARRATOR = "hero.calm"      # subs の narr / note を読み上げる声。読み上げないなら None
YOMI = {"1分": "いっぷん"}   # 読み間違いの修正（表示する字幕には影響しない）

# セリフ：(ファイル名, 役.スタイル, 読ませる文, 使える秒数 or None, 話速)
LINES = [
    ("d01_teacher", "teacher.normal", "では、抜き打ちテストを始めます。", 2.8, 1.0),
    ("d02_sigh", "hero.sad", "はぁ……", None, 0.9),
]
