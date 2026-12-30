---
name: potteri-wood-toys-lite
description: 低性能の端末で使う、骨も動きもない超軽量の木のおもちゃ（600三角形以下・256pxの絵1枚）を作る・直す。「CPU用のロボットを直して」「軽い版を作って」「低スペック用の駒」と言われたときに使う。ふつうのアバターの木のおもちゃは potteri-wood-toys を使う。
---

# Potteri-wood-toys-lite

Potteri-wood-toys の見た目のまま、1体を 300〜500 三角形（上限 600）・1メッシュ・1材質・骨なし・256px にする。木目と色替えの式は `Potteri-wood-toys/skills/potteri-wood-toys/scripts/` を読み込んで使うので、2つのフォルダを並べて置く。環境の作り方もそちらの SKILL.md の「準備」と同じ。題材は、先に `../../../Potteri-wood-toys/skills/potteri-wood-toys/references/daizai.md` の近い分け方だけを読み、かぶらない物にする。

**初めて作るときは、見本シートを1回開く。** 絵は `../../../Potteri-wood-toys/skills/potteri-wood-toys/references/style_sheet.png`、見方は同じ場所の `style_sheet.md`。合わせるのは、太さ・木目・色。形は写さない。目や口は塗り分けで描くので、`style_sheet.md` の顔の値は、大きさと低さの目安にだけ使う。できたら1枚だけ見て、`../../../Potteri-wood-toys/skills/potteri-wood-toys/references/kansa.md` の「1枚で見るときの線」で合格かボツか決める（動きの話は当てはまらない）。数のそろえ方も、そちらの SKILL.md と同じ。

```bash
venv/bin/python scripts/cpu_robot.py <出力フォルダ>          # 1体 20秒ほど
venv/bin/python scripts/look.py 見下ろし.png 64 0 450 <出力>/cpu_robot.glb <比べる物>.glb   # 見下ろす角度、向き、1体のpx
venv/bin/python ../../../Potteri-wood-toys/skills/potteri-wood-toys/scripts/style_sheet.py kurabe.png <出力フォルダ> cpu_robot   # 見本シートの下に並べる
venv/bin/python scripts/init_lite.py <出力フォルダ> cpu_robot "CPU の席の駒"      # toys/ へ入れる。カタログサイト用の web/ も一緒にできる（同じコミットに入れる）
```

CPU ロボットの強さ4種類は `scripts/cpu_robot_tsuyosa.py <出力フォルダ> kantan|futsuu|tsuyoi|saikyou` で作る（形は同じ、絵だけの差分）。形や UV を変えるときは `cpu_robot.py` も一緒に直し、5体の形をそろえる。

新しい物は `scripts/cpu_robot.py` を写して書き換える。取り込んだら、`meta.json` の `title` に日本語の名前を書く（ないと検査で止まる。作り直しでは残る）。

## 軽くする決まり

- 部品は `box`（1段面取り、44三角形）と `turn`（ろくろ挽き、6〜12角）だけ。頂点の向きを広い面にそろえるので、1段でも角が丸く見える
- 目、口、ボタンは塗り分けで描く。形は足さない
- 左右で同じ部品は `share=True` で絵の場所を共用し、空いた分を顔に回す（`dens`）。左右で絵を変えたい部品（作家性版で片方だけ白木の耳など）は別々に足す
- 隠れる面は `drop`（平らな面だけ）か `cut`（面取りごと）で省く。前へ出した足の上など、少しでも見える所は省かない
- 見下ろすカメラ（約64度）では頭の上ばかり見える。顔の面を約20度上へ寝かせ、足、腕、耳を頭と胴の外へ出すと、ロボットと分かる
- 小さい点を4倍の細かさで焼いてから縮めるので、塗りの境目はにじまず、ぎざぎざにもならない
- 部品の継ぎ目では、同じ位置の頂点の向きをそろえる。違うと、アプリの縁取りの線に切れ目ができる
- 作家性版は絵（base・zone・iro）だけを足す。GLB は1つ

ライセンスは CC BY-SA 4.0、著者名 youaoi（`license.json`）。Blender を動かすスクリプトは GPL-3.0-or-later も選べる。GLB と `_iro.json` に自動で入る。
