# blocky-anime-short

ブロック人形の縦型ショートアニメ（1080×1920・30fps）を、企画・脚本から3D、声、効果音・BGM、字幕合成、書き出しまで一貫して作る Claude Code 用のスキルです。

## 必要なもの

- macOS
- Blender 4.1（4.2以降は修正が必要）
- ffmpeg
- Python 3 と Pillow
- [AivisSpeech](https://aivis-project.com/)（使う声は `references/audio.md` を参照）

## 入れ方

```bash
git clone https://github.com/izuminanami/blocky-anime-short.git ~/.claude/skills/blocky-anime-short
```

環境の確認：

```bash
~/.claude/skills/blocky-anime-short/scripts/doctor.sh
```

Claude Code で「ブロック人形の短編アニメを作って」と頼むか、`/blocky-anime-short` で使えます。

## 素材について

- フォント（Noto Sans JP、Zen Maru Gothic）：SIL Open Font License 1.1。ライセンス文は `assets/template/fonts/` に同梱
- 効果音・BGM：`assets/template/audio.py` で合成したもの。群衆の声（murmur、gasp、laugh、cheer）は AivisSpeech の音声を使用
- 声の利用条件：[ACML 1.0](https://github.com/Aivis-Project/ACML/blob/main/ACML-1.0.md)

Roblox Corporation とは関係のない非公式のものです。
