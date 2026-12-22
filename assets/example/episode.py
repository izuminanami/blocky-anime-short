# 作例の作品設定（書き方の参考。新しい話に人物や筋を持ち込まない）
NAME = "koe_town_ep1"
TITLE = ("声を出すたびに", "残高が減る町")
EPISODE, SUBTITLE = "第1話", "せーの"
END = ("第2話へつづく", "声を出すたびに【残高が減る町】")
BAND_LABEL = "声の残高"
MOB_WRISTBAND = True
MURMUR = ["どうする、払えないよね。", "十倍なんて、無理だよ。", "誰か言ってくれないかな。", "しっ、お金が減るよ。"]

CAST = {
    "koto": dict(calm=888753763, sad=888753765, normal=888753760, plain=888753761, tease=888753764),   # まお
    "mayor": dict(normal=1310138976, calm=1310138977, heavy=1310138979, shout=1310138981, surprise=1310138982),   # 阿井田 茂
    "leo": 1937616896,   # にせ
    "grocer": dict(normal=1628969216, anger=1628969217, happy=1628969218),   # TANAKA
    "crony": dict(normal=2029042368, shout=2029042370, far=2029042372),   # 澤原 玄二郎
}
NARRATOR = "koto.calm"
YOMI = {"1文字": "いちもじ", "2文字": "にもじ"}

LINES = [
    ("d01_irasshai", "grocer.happy", "いらっしゃい！", 1.7, 1.0),
    ("d02a_leo", "leo", "いやー、今日も声がよく出るわー！", 3.3, 1.0),
    ("d02b_leo", "leo", "あー！ あー！ あー！", 3.8, 0.6),
    ("d03_yaba_leo", "leo", "やばっ！", 1.3, 1.0),
    ("d03_yaba_crony", "crony.normal", "やばっ！", 1.3, 1.0),
    ("d04_leo_tease", "leo", "なんか言ってみろよー。あ、言えないんだっけ？", 3.6, 1.0),
    ("d05_mayor_price", "mayor.calm", "来月から、声の料金を、いちもじ、じゅうえんにします。", 4.2, 1.0),
    ("d06a_mayor", "mayor.calm", "反対の方は、明日の集会で、声に出してどうぞ。", 4.0, 1.0),
    ("d06b_mayor", "mayor.calm", "ただし、集会場の料金は、じゅうばいです。", 4.5, 0.95),
    ("d07_mayor_anyone", "mayor.normal", "反対の方は？……いませんねえ。", 4.2, 0.95),
    ("d08_mayor_decide", "mayor.normal", "では、値上げは、決定。", 2.6, 1.0),
    ("d09_leo_cant", "leo", "お前、しゃべれないだろ！", 2.4, 1.0),
    ("d10_koto_seeno", "koto.sad", "せーの！", None, 0.95),
    ("d12_mayor_baka", "mayor.surprise", "ば、ばかな……", 2.0, 0.95),
    ("d13_koto_arigato", "koto.sad", "お母さん、ありがとう。", None, 0.88),
    ("d14_mayor_jar", "mayor.heavy", "……だいよんじゅうはちじょうを、読める子がいたとはね。", 4.2, 0.95),
] + [(f"d11_hantai_{n}", st, "はんたいっ！！", 1.3, sp) for n, st, sp in [
    ("koto", "koto.normal", 1.0), ("mao2", "koto.tease", 0.93), ("mao3", "koto.plain", 1.06), ("mao4", "koto.sad", 0.97),
    ("mayor", "mayor.shout", 1.0), ("mayor2", "mayor.surprise", 0.94), ("leo", "leo", 1.0), ("leo2", "leo", 0.92),
    ("grocer", "grocer.anger", 1.0), ("grocer2", "grocer.happy", 0.95), ("crony", "crony.shout", 1.0), ("crony2", "crony.far", 0.95)]]
