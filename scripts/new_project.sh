#!/bin/zsh
# 新しい話の作業フォルダを作る。  new_project.sh 作成先 [前の話のフォルダ]    続編では、前の話の台本データ・人物・場所・設定を引き継ぐ
set -e
S="${0:A:h:h}/assets"; D="$1"; P="$2"
[[ -n "$D" ]] || { echo "作成先を指定してください"; exit 1; }
[[ -e "$D" ]] && { echo "既にあります: $D"; exit 1; }
[[ -z "$P" || -f "$P/episode.py" ]] || { echo "前の話のフォルダではありません: $P"; exit 1; }
mkdir -p "${D:h}"; cp -R "$S/template" "$D"
if [[ -n "$P" ]]; then
  for f in episode shots scenes texgen lib stage audio fx; do [[ -f "$P/$f.py" ]] && cp "$P/$f.py" "$D/"; done
  [[ -f "$P/series.md" ]] && cp "$P/series.md" "$D/"
  [[ -f "$P/script.md" ]] && cp "$P/script.md" "$D/script_prev.md"
  [[ -d "$P/audio/sfx" ]] && cp -R "$P/audio/sfx/." "$D/audio/sfx/"
  # 合成や点検の仕組みはスキルの最新版を使う。前の話で直接書き換えていたら知らせる
  for f in compose.py check.py voices.py sheet.py build_shot.py render.sh; do
    [[ -f "$P/$f" ]] && ! cmp -s "$P/$f" "$S/template/$f" && diffs+=($f)
  done
  (( $#diffs )) && echo "確認: 前の話と中身が違う仕組みのファイル: $diffs
  スキルが新しくなっただけなら問題なし。前の話で足した演出があれば $D/fx.py に移す（diff \"$P/ファイル名\" \"$D/ファイル名\" で見る）"
fi
mkdir -p "$D/test"; echo "PROJECT_OK ${D:A}"
