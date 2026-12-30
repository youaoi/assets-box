---
name: sculta-usage
description: Sculta（v0.5.1。コードで硬い形を書いて glb に出す道具）の使い方と、assets-box の mirror.py・standlamp.py・kotatsu.py へ形を渡す流れ。「Sculta で作る」「.sculta を書く」「硬い形（枠・脚・天板・柱）を出す」と言われたとき、または Blender と Sculta のどちらで作るか迷うときに使う。Sculta 本体は同梱しない（GPL-3.0）。
---

# sculta-usage

**Sculta 本体はこのリポジトリに入れません**（GPL-3.0-or-later。コミット・同梱・再配布をしない）。入れるのは、自分で書いた入力 `*.sculta` と、そこから出した形を読んで仕上げる自作のスクリプトだけです。出力した形は通常の形状データで、GPL の対象外と読んでいます（**本体の台帳の記載どおり。法的な確認ではない**）。

## 1. 入手元（事実）

| 項目 | 内容 |
|---|---|
| 名前・版 | Sculta **v0.5.1**（これで固定。新しい版を勝手に取り込まない） |
| 入手元 | https://github.com/wrong-nebula/sculta （公式の GitHub Releases から v0.5.1 を固定で取得） |
| ライセンス | GPL-3.0-or-later |
| 確かめ方 | 取得した配布物の SHA-256 `2b716db7aa8a5c8d9ea62dedef3061edc72f3fa901c6db7712acef8a886c61db` が配布元の値と一致していた（本体の計画、2026-12-26）。署名・来歴の証明は公開されていない |
| 置き場 | **このリポジトリの外**（例: ホームの下の別 dir）。通信なし・書き込み先を限った状態で動かした。認証・課金・規約同意は要らなかった |
| この環境 | `sculta` は PATH にない（2026-12-27 に `which sculta` で確認）。使うには、上のとおり取得して場所を決める。**取得・導入はユーザーの許可を得てから**（新しい外部の実行ファイルを入れる操作） |

## 2. 流れ（事実）

```
# ① 形を出す（0.03 秒・起動込みの実績）
sculta eval --scene --out <出力>/mirror_shape.glb aboxx-props/source/mirror.sculta
# ② 材質・傾き・焼き込みは Blender 側のスクリプトが付ける（blender-modeling スキル）
timeout 900 blender -b --factory-startup -P aboxx-props/source/mirror.py -- <出力>/standing-mirror.glb <出力>/mirror_shape.glb
```

| 形の元 | 形を読むスクリプト | 引数 |
|---|---|---|
| `mirror.sculta`（全身鏡の枠・ガラス・背板・柱・足・つまみ・軸・横の棒） | `mirror.py` | `<出力 .glb> [<形の .glb>]`（形を省くと Blender だけで作る） |
| `standlamp.sculta`（三脚・受け・真鍮の輪と支柱） | `standlamp.py` | `<出力 .glb> <形の .glb>`（かさは Blender 側で作る） |
| `kotatsu.sculta`（天板） | `kotatsu.py` | `<出力 .glb> <形の .glb> <布団の色の名前>`（布団は Blender 側） |

`propkit.load_shape` が形の GLB を読み、**部品ごとの物体（名前は Sculta の名前）**にして、材質を外し、面ごとに分かれた頂点をつなぎ直します（`remove_doubles` 1e-5）。部品の名前（`frame`・`glass`・`back`…）を見て、`mirror.py` が材質（木・鏡面・真鍮）を割り当てるので、**名前を変えるとスクリプトも直す**必要があります。

## 3. `.sculta` の書き方（既存の 3 ファイルから読み取れた範囲。公式の全文書は未確認）

- 1 行に 1 つの部品: `名前 = 形 | 操作 | 操作 …`。`|` で右へ渡す。`#` は注釈。数値の変数（`W = 0.46`）は先頭に書いて式の中で使える。**単位は m**。Z が上。
- 形: `rect2d(w, h, at=(x, z), r=丸み, segs=分割)`・`circle2d(r, segs=)`・`extrude2d(z0, z1, plane="xz")`（平面の図形を押し出す。点の列 `[(x,y),…]` も渡せる）・`revolve([(r, z),…], segs=)`（回転体）・`sweep(断面, [点の列], scale_end=)`（道に沿って通す）・`box(w, d, h, at=)`・`cyl(r, 長さ, segs=, axis=x, at=, z0=)`・`torus(R, r, segs=, rings=, at=)`。
- 操作: `cut2d(形)`（くり抜き）・`bevel(sharp|all, 幅, segs=)`（面取り）・`move(x, y, z)`・`rot(rx, ry, rz)`（度）・`mirror(x)`・`radial(n)`（回して n 個）・`add(形)`（足す）。
- **`mirror(x)` は元に足した複製を作る**（元は残る）。柱を両側に出したいときは、片側だけを書いて `| mirror(x)`。書き直しの実績: 最初に「その場で反転する」と思い込み、柱が重なった（検査の警告で気づいた）。
- 検査: 形の**穴・重なり・離れた部品を自動で警告**する。警告が出たら直す（無視して Blender へ進まない）。
- 書く量の実績: 全身鏡で Sculta 13 行・1,053 文字、Blender 45 行・2,897 文字（約 1/3）。

## 4. Blender と Sculta の使い分け（事実と見立て）

- 向く（Sculta）: 枠・脚・天板・柱・つまみのような**硬い形**。書く量が少なく、形の間違いを機械が見つける。
- 向かない: 座布団・布団のような**柔らかい形**と、**質感の焼き込み**（Sculta は焼けない。Blender へ取り込んで焼く）。
- 見た目は同じになる（足元の拡大画像の一致度 SSIM 0.995）。使い分けは作りやすさで決めてよい。三角形は、1 枚に見える面の割り方の差でわずかに違う（鏡: Blender 1,808／Sculta 1,684）。
- 新しい `.sculta` を足したら、`aboxx-props/source/` に置き、`meta.json` の `generator.sculta_shape` に書く（`init_meta.py --sculta <名前>`）。台帳には「Sculta は硬い形だけに使用・同梱しない・GPL の対象外と読んでいる（法的な確認ではない）」を残す（`asset-license-check` スキル）。

## 5. 未検証（この環境では確かめていない）

- Sculta の実行（`sculta` が未導入）。上の構文は 3 つの既存ファイルの読み取りで、公式の文書・`--help` は見ていない。**新しい構文を使うときは、導入後に小さい例で `sculta eval` を通して確かめる。**
- 3 つの `.sculta` から出る glb が、現在の素材と同じ形になること（取り込み時点の glb は本体の履歴にあり、再生成はしていない）。
