---
name: blender-modeling
description: Blender 5.3.0 をヘッドレスで動かして、assets-box の自作素材（家具・灯り・敷物・壁の絵・扉額鏡・おもちゃの台）の形と焼き込み PBR 画像を作り、glb に書き出す手順。「Blender で作る」「スクリプトを回す」「焼き込む」「glb を出す」「素材を再生成する」と言われたとき、aboxx-props/source/ と aboxx-game-kits/source/ のスクリプトを動かす・直すときに使う。
---

# blender-modeling

assets-box の家具・小物・ゲームの素材は、**Blender 5.3.0 のヘッドレス実行**で `aboxx-props/source/`（棚に置くゲームは `aboxx-game-kits/source/`）の Python スクリプトを回して作ります。木のおもちゃは別の作り方で、`potteri-wood-toys` のスキルを使います。形も焼き込みの画像もすべてスクリプトから出ます（手でモデリングしない）。このスキルは、実際に使われてきたコマンド・環境・ハマりどころの**事実だけ**を書いています。推測は「未確認」と明記します。

## 0. 先に確認すること

- **重い実行です。** 焼き込み（Cycles）は CPU を使います。回す前に「本当に必要か」「まとめて 1 回で回せるか」を考えます（下の §3 のとおり、スクリプトは名前をカンマで並べて複数を 1 回で作れる）。**同時に 2 本回さない**（`partkit.py` が描画のスレッドを 4 本に固定して、ほかの作業の邪魔をしにくくしている）。順番待ちになったら再考します。
- 必ず `timeout` を付けます（下のコマンドの例）。実績: 座布団 1 色（形・焼き込み・書き出し）が Mac で約 8 秒（本体の計画）。部屋の家具 1 点は、その数倍の想定（**未確認**。各スクリプトの `BAKE <名前> <秒>` と `TOTAL <名前> <秒>` の出力で測る）。長引くときは中断して原因を見ます（無限に待たない）。
- 出力は**リポジトリの外**の新しい空のフォルダに出し、検査（`tools/check_asset.py`）を通してから取り込みます（`furniture-style-modeling` スキルの手順）。

## 1. 環境（確認済み）

| 項目 | 内容 |
|---|---|
| Blender | **5.3.0**（macOS の `Blender.app` の `Info.plist` で確認。スクリプトも 5.3.0 で作られている）。実行ファイル: `/Applications/Blender.app/Contents/MacOS/Blender`。この Mac には `~/.local/bin/blender`（上を `exec` するだけの 2 行のシェル）がある。PATH に `blender` が無ければ、上の絶対パスを使う |
| 土台のコード | `aboxx-props/source/vendor/cc0-props/pipeline/craft_lib.py`（形づくり）と `pbr_materials.py`（材質）。CC0 1.0・コミット `8ff0085…`・**無改変**（`tools/check.py` が SHA-256 を照合）。`propkit.py` が読み込む。環境変数 `CC0_PROPS_SRC` に別の場所（`pipeline/` を持つ dir）を入れると、そちらを使う |
| 実行する Python | Blender に同梱の Python（`bpy`・`bmesh`・`mathutils`・`numpy` が使える）。**PIL（Pillow）は入っていない**（下の §4） |
| 通信 | 要らない（外部素材・画像を読まない） |

## 2. 基本のコマンド

```
timeout 900 blender -b --factory-startup -P aboxx-props/source/<スクリプト>.py -- <出力フォルダ> [名前,名前… または 名前:画像の辺]
```

- `-b` ヘッドレス、`--factory-startup` で個人の設定・アドオンを読まない（結果をそろえる）、`-P` でスクリプト、`--` から後ろはスクリプトの引数（`sys.argv[sys.argv.index("--") + 1:]`）。
- 作業 dir はリポジトリの直下（`aboxx-props/source/…` の相対パスで動く）。出力フォルダは**絶対パス**にします。
- 各スクリプトの引数と例（先頭の docstring が正）:

| スクリプト | 作る物 | 引数 |
|---|---|---|
| `hinoki.py`・`lantern.py`・`navy.py`・`fuji.py` | 部屋のテーマごとの棚の枠・机・椅子・灯り・敷物・壁の絵 | `<出力フォルダ> [素材名,…]`（省略で全部）。素材名はハイフン（`shelf-koshi`）。名前の後ろに `:512` で色の画像の辺を指定できるスクリプトもある（`fit.py`・`shelf_props.py`） |
| `fit.py` | 部屋ごとの扉・扉の枠・額の縁・全身鏡（1 部屋 1 glb） | `<出力フォルダ> [部屋[:色の画像の辺],…]`（既定 1024。本番は 512 で作った） |
| `door.py`（Blender は要らない） | 扉の glb に、開ける動きと閉める動きを入れる。`fit.py` が書き出しのあとに自動で呼ぶ。動きだけを直すときは、これを直接かける | `<扉の glb>…` |
| `aboxx-game-kits/source/` の `shelf_props.py` | 「遊ぶ」の棚に置くゲーム 5 点（共通コードは `aboxx-props/source/` を読み込む） | `<出力フォルダ> <名前[:色の画像の辺],…>`（省略で全部・512） |
| `shelf_walnut.py` | 既存 4 部屋の棚の枠 | `<出力フォルダ>` |
| `zabuton.py` | 座布団（色ちがい） | `<出力 .glb の絶対パス> <色の名前>`（`ai`・`karashi`・`matsuba`・`enji`・`sumi`・`kinari`）。色の画像の辺は環境変数 `COLOR_PX`（既定 1024、部屋の家具は 512） |
| `mirror.py`・`standlamp.py`・`kotatsu.py` | 全身鏡・スタンドライト・コタツ | `<出力 .glb> <Sculta で出した形の .glb> [色]`（`mirror.py` は形の引数を省くと Blender だけで作る）。`COLOR_PX` は環境変数。Sculta の手順は `sculta-usage` スキル |
| `lineup.py`・`unpack_png.py`、`aboxx-game-kits/source/` の `shelf_toys.py` | 試作・確認用 | 先頭の docstring を見る（`unpack_png.py` は Blender を使わない普通の Python: `python3 aboxx-props/source/unpack_png.py <glb…>`） |

meta.json の `generator.args` に、各素材を作った引数が書いてあります（取り込み時点の記録）。

## 3. 1 点ができるまで（`propkit.py`・`partkit.py` が共通）

1. `cl.clear_scene()`（`read_factory_settings(use_empty=True)`、メートル法、Cycles）。部品を `partkit.py` の関数で組む（`bx` 面取りの箱・`loft`・`extrude`・`soft`・`join` など。API は [reference.md](reference.md)）。
2. `cl.normalize_prop`（足元の中心を原点へ・底を y=0）→ `cl.unwrap_prop_uvs`（UV を開く。島の余白は小さい物 0.002〜0.006）→ `propkit.bake`。
3. `bake`: 1 枚の UV にまとめ、Cycles（CPU・デノイズなし・余白 8）で **色（8 サンプル）・凹凸（8）・粗さ（4）・金属（4）・AO（64）**、発光があれば発光（4）を焼く。色（と発光）は `color_px`、ほかは `color_px // 2`。粗さ・金属・AO を **1 枚（R=AO、G=粗さ、B=金属）に束ねて `ao-roughness-metallic`** にし、画像を `pack()` して材質 1 つに張り直す（Godot が取り出す名前になる）。
4. glTF 書き出し: `use_selection=True, export_apply=True, export_tangents=False, export_animations=False, export_extras=False`、`export_format="GLB"`。
5. 画面に出る行: `TRIS <三角形数> SIZE_M [x, y, z]`、`BAKE <画像名> <秒>`、`GLB <バイト数>`、`TOTAL <名前> <秒>`。**取り込むときに TRIS と SIZE_M を控える**（meta.json の三角形数は `init_meta.py` が glb から数えるので一致するはず）。

複数の部品は 1 回の `run` で続けて作れます（部品ごとに `clear_scene` と材質・画像の掃除をする）。

## 4. ハマりどころ（本体の記録とコードのコメントから）

- **PIL が無い。** `pbr_materials.py` は先頭で `from PIL import Image` を読むが、Mac の Blender に PIL は無い。`propkit.py` が `sys.modules.setdefault("PIL", types.SimpleNamespace(Image=None))` で差し替えて読み込む。そのため、**`pm.bake_prop_pbr`（素材集の焼き込み）は使えない**（`propkit.bake` を使う）。
- **`CC0_PROPS_SRC` を設定しなくてよい。** 既定は `aboxx-props/source/vendor/cc0-props`。設定すると、そちらが優先される（古い版を指していると結果が変わるので、通常は設定しない）。
- **`.import` が先にあると、画像が取り出されない。** アプリ（Godot）は glb の埋め込み画像を `<glb 名>_<画像名>.png` として取り出すが、`.import` を先に用意した素材では取り出さない。焼き直したときは `python3 aboxx-props/source/unpack_png.py <glb…>` で同じ名前の PNG を横に置く（`init_meta.py` も同じ名前で取り出して置く）。
- **Sculta の形を読むと、面ごとに頂点が分かれている。** `propkit.load_shape` が `remove_doubles`（距離 1e-5）でつなぎ直し、`apply_smooth_by_angle` をかける。自前で読み込むときも同じ処理が要る。
- **平らな面の 4 分割 UV。** 敷物・壁の絵は、1 枚の絵を `planar_uv`（正面投影）で貼る。枠の横の面は奥行きの分だけ内側の色を見る（面積 0 の UV は接線が壊れ、縁に白い点が出る）。本体側では `generate_lods` を切る（`aboxx-props/STYLE.md` §5）。
- **床に置く物の中心。** 三脚のライトのように外形の中心と軸がずれる物は、`finish(..., keep_xy=True)` / `done` で、作ったときの軸を原点に残す（`partkit.done` は常に `keep_xy=True`）。
- **向き。** Blender の正面は −Y（glb では +Z、Godot の正面）。扉は蝶番の軸を板の表の角に置く（板の厚みの中に置くと、開いたとき角が柱にめり込む。本体の計画）。
- **リバーシの盤面。** `shelf_toys.py` の `bake` は盤面の線の割り付けが作り直されて 8×8 にならない（試作の欠け。本番の `shelf_props.py` では盤面を別の面にして、アプリが貼る）。
- **見えない面は付けない。** おもちゃの台は底の面を外す（`shelf_props.make` が、下向きで高さ 0.003 未満の面を消す）。三角形を節約する。
- **AO のサンプル数。** 64 が既定で、増やすほど遅い（必要なければ変えない）。

## 5. 直したあとの確認

- 作った glb は、取り込む前にリポジトリ外で `python3 tools/inspect_glb.py <glb>`（三角形・部品名・画像サイズ）を見る。
- 取り込んだら `python3 tools/check_asset.py <名前>`。NG が出たら、スクリプトか決まり（`aboxx-props/style.json`）のどちらを直すかを考える（決まりを緩めるのは、ユーザーの決定が要る）。
- **見た目の確認（目視）はこのリポジトリの検査では行えない。** Blender の絵（`lineup.py` で並べて撮る）か、本体の Godot で見る。見た目の最終判断はユーザー（本体の判断カード）。
