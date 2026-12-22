#!/bin/zsh
# 必要なものが揃っているか調べる（何も入れない・起動しない）
ok() { echo "OK  $1"; }; ng() { echo "NG  $1"; }
BL=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
v=$("$BL" --version 2>/dev/null | head -1); [[ "$v" == *" 4.1"* ]] && ok "$v" || ng "Blender 4.1（見つかったもの: ${v:-なし}）。4.2以降はEEVEEの仕様が変わり lib.py の reset() と mat() の修正が必要"
command -v ffmpeg >/dev/null && ok ffmpeg || ng "ffmpeg（brew install ffmpeg）"
python3 -c "import PIL" 2>/dev/null && ok Pillow || ng "Pillow（python3 -m pip install pillow）"
E=/Applications/AivisSpeech.app/Contents/Resources/AivisSpeech-Engine/run
[[ -x $E ]] && ok AivisSpeech || ng "AivisSpeech（https://aivis-project.com/ から）"
curl -s -m 3 http://127.0.0.1:10101/version >/dev/null && ok "音声エンジン起動中" || echo "--  音声エンジンは停止中（声を作る前に起動）"
df -h "$HOME" | awk 'NR==2{print "--  空き容量 " $4 "（本番は動画1分あたり約10GBを一時使用）"}'
