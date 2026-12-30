#!/bin/bash
# 動き、目、絵の重なりをまとめて検査する。 bash kensa/kensa.sh <出力フォルダ>    python は環境変数 PY で選ぶ（既定 python）
D=$(cd "$1" && pwd); K=$(cd "$(dirname "$0")" && pwd); M=$K/../first17; P=${PY:-python}
L=$(ls "$D"/*.glb | grep -v _sakka)
$P $K/lab.py $L
$P $M/check.py "$D"/*.glb & $P $M/moving.py $L | sed 's/{.*//' & $P $K/uvchk.py $L & wait
