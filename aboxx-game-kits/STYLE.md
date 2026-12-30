# スタイル aboxx-game-kits

ボードゲームアプリ「ASOBI BOXX（仮）」（Godot 製）の**ゲームの素材**です。機械が検査できる決まりは [`style.json`](style.json)、ここは人（と Claude）が読む説明です。

## 0. 範囲と出どころ

- 入れる物（ユーザーの決定 2026-12-29）: **棚に置くゲーム・ゲームの箱・机に広げるゲーム**。部屋の家具とそのほかの小物は `aboxx-props/` に置きます。
- いま入っているのは「遊ぶ」の棚に置くゲーム 5 点（`play-shelf/`）です。箱と机に広げるゲームは、このリポジトリにはまだありません。足すときは、置き場のフォルダと `style.json` の `kinds` を増やします。
- ライセンスは **CC BY-SA 4.0・著者名 youaoi** です（[`CREDITS.md`](CREDITS.md)）。glb の中にも表記が入ります。
- 形も画像も `source/` のスクリプトから出た自作です。土台のコード（`partkit.py`・`propkit.py`・`vendor/cc0-props/`）は `aboxx-props/source/` の物を読み込みます（写しは置きません。`vendor/` の 2 本だけは配布元の CC0 1.0）。
- 2026-12-29 に `aboxx-props/` から分けました。形と画像は変えていません。

## 1. 見た目

`aboxx-props/` の部屋の中に置くので、絵柄はそろえます（[`STYLE.md`](../aboxx-props/STYLE.md) の §1）。胡桃の木・真鍮・布・生成りの紙で、低彩度、艶は抑えめです。

- **札・牌の絵柄とリバーシのマス目は焼かない。** アプリが実行時に貼ります（外部デッキの絵を素材に入れない）。

## 2. 技術の決まり

- 1 素材 = glb 1 つ・材質 1 つ・焼き込みの PNG。三角形は 6,500 まで（実績 382〜1,752）。画像は色 512px・ほか 256px が基準。そのほかの上限と画像の決まりは `style.json`。
- **単位は本体の棚と同じ（1 = 100px）。** 正面は Blender の −Y、上は +Z（glb では正面 +Z・上 +Y）。底の面は見えないので付けません。
- 動く物（駒・石・鉛筆）は、台と同じ画像を使う別の部品にします。本体が部品の名前（`Stand`・`Tray`・`Frame`・`Stone`・`Board`・`Peg`・`Notebook`・`Pen`）で取り出すので、名前を変えません。
- 本体への置き場は `assets/props/toys/` です。取り込みの注意は `aboxx-props/STYLE.md` の §5 と同じです。

## 3. 作る・取り込む

```
timeout 900 blender -b --factory-startup -P aboxx-game-kits/source/shelf_props.py -- <出力フォルダ> [名前[:色の画像の辺],…]
python3 tools/init_meta.py --glb <出力>/<名前>.glb --style aboxx-game-kits --group play-shelf --kind toy-stand --title <日本語の名前> --slot 「遊ぶ」の棚 --script shelf_props.py --args <名前>
```

`init_meta.py` が、glb に著者名とライセンスを書き込み、カタログサイト用の `web/` を一緒に作ります（numpy と Pillow が要ります。glb と同じコミットに入れます）。`shelf_toys.py` は試作（見た目と容量の見比べ用）です。
