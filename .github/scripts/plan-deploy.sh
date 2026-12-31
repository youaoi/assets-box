#!/usr/bin/env bash
# main の CI が、サイトを組み立てるか・配置するかを決める（.github/workflows/catalog.yml の plan が呼ぶ）。
#
# 環境変数: EVENT_NAME（github.event_name）、BEFORE（push の直前のコミット）、PRIVATE（リポジトリが非公開なら true）
#          TARGET（比べる先。省略すると HEAD。手元の試験用）
# 出力（GITHUB_OUTPUT。手元では標準出力）:
#   deploy=1  サイトの出力が変わりうる。組み立てて、点検して、配置する
#   build=1   組み立てて点検する（配置はしないことがある）
#
# 配置を飛ばす理由は、artifact（1 回約 71 MB）を増やさないため。サイトの出力に効かない変更
# （点検の道具・文書だけ）なら、組み立ても配置もしない。迷う変更は、配置する側に倒す。
set -euo pipefail

TARGET=${TARGET:-HEAD}

# サイトの出力に効く入力（site/build.py が読む物）。ここに入る変更があれば配置する。
# 素材の meta.json・web/・action.json、スタイルの style.json・license.json、ガチャの台紙、ボツ、
# 動きと色の文書（rig.md・paint.md）、build.py が読み込む tools の 4 本、サイト本体（点検の smoke.sh と README は出力に入らない）。
SITE=(
  site ':(exclude)site/smoke.sh' ':(exclude)site/README.md'
  tools/_common.py tools/action.py tools/botsu.py tools/gacha.py tools/web_props.py
  '*/meta.json' '*/web/*' '*/action.json' '*/style.json' '*/license.json'
  '*/gacha-daishi/*' '*/botsu/*' '*/references/rig.md' '*/references/paint.md'
  .github/images .github/workflows .github/scripts
)
# 出力は変わらないが、点検（smoke）の結果が変わりうる物。組み立てて点検だけする。
CHECK=(site/smoke.sh '*/scripts/web.py' '*/references/*.md')

deploy=0; build=0; why=""
if [ "${EVENT_NAME:-}" = push ] && [ -n "${BEFORE:-}" ] && [ "${BEFORE//0/}" != "" ] && git cat-file -e "$BEFORE^{commit}" 2>/dev/null; then
  if ! git diff --quiet "$BEFORE" "$TARGET" -- "${SITE[@]}"; then deploy=1; build=1; why="サイトの出力に効く変更がある"
  elif ! git diff --quiet "$BEFORE" "$TARGET" -- "${CHECK[@]}"; then build=1; why="点検にだけ効く変更がある（配置はしない）"
  else why="サイトにも点検にも効かない変更だけ（文書・道具）なので、組み立ても配置もしない"; fi
else
  # 手で動かしたとき・公開に変えたとき・比べる元が無いときは、必ず組み立てて配置する
  deploy=1; build=1; why="${EVENT_NAME:-?} なので、全部やる（比べる元: ${BEFORE:-なし}）"
fi
# 非公開の間は配置しない（組み立てと点検はする）
if [ "${PRIVATE:-false}" = true ] && [ "$deploy" = 1 ]; then deploy=0; why="$why / 非公開なので配置は飛ばす"; fi

echo "判定: build=$build deploy=$deploy ... $why" >&2
if [ -n "${GITHUB_OUTPUT:-}" ]; then { echo "build=$build"; echo "deploy=$deploy"; } >> "$GITHUB_OUTPUT"; else echo "build=$build"; echo "deploy=$deploy"; fi
