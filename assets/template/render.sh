#!/bin/zsh
# 描画して合成する。  ./render.sh preview|final [s05 s06 ...]   （省略時は全ショット。2本並行）
setopt pipefail
cd "${0:A:h}"; MODE=$1
[[ $MODE == (preview|final) ]] || { echo "使い方: ./render.sh preview|final [s05 s06 ...]"; exit 1; }
shift
BL=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
mkdir -p log; rm -f log/failed
if (( $# )); then ids=($@); else ids=($(python3 -c "import shots as S;print(*[s['id'] for s in S.SHOTS if not any(u[2]=='end' for u in s.get('ui',[]))])")); fi
one() { local sig=$(python3 shotsig.py $1); "$BL" -b -P build_shot.py -- $1 $2 > log/$1.log 2>&1; if grep -q "SHOT_OK" log/$1.log; then echo $sig > $([[ $2 == final ]] && echo render || echo preview)/$1/sig.txt; else echo "FAIL $1"; echo $1 >> log/failed; grep -m3 -E "Error|line [0-9]+" log/$1.log; fi }
lane() { local m=$1 k=$2; for ((i = k; i <= $#ids; i += 2)); do one $ids[$i] $m; done }
caffeinate -i -w $$ &
lane $MODE 1 & a=$!; lane $MODE 2 & b=$!; wait $a $b
[[ -s log/failed ]] && { echo "RENDER_NG 描画に失敗したので合成しない: $(sort log/failed | tr '\n' ' ')（理由は log/ の中）"; exit 1; }
python3 check.py $MODE frames || exit 1
python3 compose.py $MODE | tail -1 || { echo "COMPOSE_NG 合成に失敗。動画は更新していない"; exit 1; }
python3 check.py $MODE
