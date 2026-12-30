# 素材を作る・直す人へ

フォルダの構成、点検と取り込みの手順、アプリへの写し方です。素材を使うだけなら、[最初の README](../README.md) で足ります。AI（Claude）に作業を頼むときの案内は [`CLAUDE.md`](../CLAUDE.md) にあります。

## 構成

```
assets-box/
  README.md（使う人向け） / catalog.md（全部の一覧） / PUBLISH_CHECKLIST.md（公開に備える点検表）
  CLAUDE.md / .claude/skills/  … AI に作業を頼むときの案内とスキル
  tools/                       … 検査・取り込み・一覧作り（Python 標準ライブラリだけ。web/ を作るときだけ numpy と Pillow）
  site/                        … カタログサイト
  .github/                     … 自動の点検、メタ情報の更新、サイトの配置（CI）と、README の並びの絵
  Potteri-wood-toys/
    toys/<種類かテーマ>/<id>/   … 1 体ぶんの glb・色替え用の絵・meta.json・web/（フォルダ名の一覧は style.json の categories）
    botsu/<テーマ>/<id>/         … 採用しなかった体。理由と設計データつき（全体の一覧・件数には入れない）
    skills/potteri-wood-toys/   … 作り方のスキル（scripts/・sekkei/・examples/・references/・kensa/・first17/）
  Potteri-wood-toys-lite/      … 数が少ないので toys/<id>/ に直接置く。スキルは skills/potteri-wood-toys-lite/
  aboxx-game-kits/
    play-shelf/<素材名>/        … 棚に置くゲーム
    source/                     … 生成スクリプト（共通コードは aboxx-props/source/ を読み込む）
  aboxx-props/
    props/<部屋>/<素材名>/      … 部屋の家具・灯り・敷物・棚の枠・壁の絵・扉と額と鏡
    props/shared/<素材名>/      … 複数の部屋で使う物
    props/retired/<素材名>/     … アプリで使わなくなった物。消さずに保管
    art/<素材名>/               … 2D の画像（机の木目）
    source/                     … 生成スクリプトと共通コード。vendor/cc0-props/ は外部のコード（無改変）
```

4 つのフォルダを「スタイル」と呼びます。どれも直下に `STYLE.md`（人向けの決まり）、`style.json`（機械の検査用の決まり）、`LICENSE`、`CREDITS.md` を持ちます。

- `tools/` は「直下に `style.json` を持つフォルダ」をスタイルとして自動で見つけます。名前を変えるときは、`git mv` のあと、文書・`style.json`・`license.json` の名前を直し、glb の表記を付け直して（下の `stamp_license.py`）、`make_catalog.py` を回します。
- 家具の部屋の名前（porcelain・ash・sage・charcoal・hinoki・lantern・navy・fuji）と、家具・小物・ゲームの素材のファイル名は、アプリの中の名前と同じです。

## meta.json

素材ごとの記録です。実物から決まる項目は `tools/refresh_meta.py` が合わせ、`tools/check.py` が突き合わせます。

| 項目 | 内容 |
|---|---|
| `name`・`title` | 素材名（フォルダ名と同じ）、日本語の名前 |
| `tokucho`・`level` | 見分ける特徴と、ぽってりレベル（木のおもちゃだけ。題材の一覧に出る） |
| `kind`・`rooms`・`slot` | 種類（おもちゃ・家具・灯り・敷物・壁の絵・棚の枠・扉額鏡・棚に置くゲーム・テクスチャ）、使う部屋、アプリでの置き場 |
| `created` | 作った日 |
| `generator` | 作り方。スクリプト（スタイルの中のパス）・引数・道具・土台のコード（使った物だけ）・「AI がスクリプトを書いた」の記載 |
| `rig`・`bones`・`clips` | 骨タイプ、骨の数、動きの名前（木のおもちゃだけ） |
| `triangles`・`vertices`・`images`・`parts` | 三角形と頂点の数、画像の大きさ、glb の中の部品名 |
| `files`・`bytes` | ファイルと大きさ（`web/` は入れない） |
| `app_status`・`app_paths`・`ledger` | アプリでの使用状況、アプリの `assets/` の中のパス、アプリの素材台帳の行番号（0 はまだない） |
| `adoption_cards` | 使っていない項目（空の配列） |
| `origin` | `own`＝自作。ほかの値は検査で止まる |
| `license` | 画像だけの素材のライセンス。glb のある素材は、glb の中に書いてある |

## 点検して入れる

```
python3 tools/refresh_meta.py [名前…]   # 実物から決まる項目と、web/ を作り直す。--check は見るだけ
python3 tools/check_asset.py [名前…]    # 素材ごとの検査（形・画像・容量・原点・meta・版の組）
python3 tools/make_catalog.py           # catalog.md と、題材の一覧、文書の中の件数を作り直す
python3 tools/check.py                  # 全体の点検（実物との一致・著者名の表記・CC0 の混入・個人情報らしい文字）
```

素材を足す・直したら、この順に回してからコミットします。`web/` は、**元のファイルと同じコミット**に入れます。

main に入ると、CI が同じ点検をし、実物から決まる物のずれを直して main に足します。だから、**push の前に `git pull`** します。直す物と、失敗にする物は、[`site/README.md`](../site/README.md) の「CI」にあります。

文書の件数は手で書きません。`<!-- 自動: … -->` で囲んだ所（README のスタイルの表、木のおもちゃの `STYLE.md` のフォルダの表）は、`make_catalog.py` が書き換えます。README の絵は `python3 tools/narabi.py` で作り直します（Pillow が要ります）。サイトを共有したときの絵 `share.jpg` は、フォントの置き場を `--font` で渡したときだけ作り直します。ガチャの台紙は、置いた・描き直したあとに `python3 tools/gacha.py karuku` を 1 回（Pillow が要ります）、点検は `python3 tools/gacha.py` です（置き方は、ファイルの先頭の説明）。サイトのファビコンとホーム画面のアイコンは `python3 tools/icons.py` です（numpy と Pillow が要ります）。

外部の素材は、CC0 の物でも置きません。`check.py` は、CC0 のライセンスや表記が混ざると NG にします。

## 新しい素材を取り込む

```
python3 tools/inspect_glb.py <glb…>          # 三角形数・部品名・画像の大きさを見る
python3 tools/init_toy.py --from <出力フォルダ> --category <フォルダ> --sekkei <設計データ> <id>…   # 木のおもちゃ
python3 tools/init_meta.py --glb <glb> --style <スタイル> --group <置き場> --kind <種類> --title <日本語の名前> --slot <使う所> --script <スクリプト>   # 家具・小物・ゲームの素材
python3 tools/botsu.py ireru --from <出力フォルダ> --theme <フォルダ> --sekkei <設計データ> --riyu <理由.json>   # ボツにした木のおもちゃ
python3 tools/stamp_license.py <スタイル>    # 家具・小物・ゲームの素材の glb に、著者名とライセンスを付け直す
```

- どちらも、カタログサイト用の `web/` を一緒に作ります（numpy と Pillow が要ります）。
- 著者名とライセンスは、木のおもちゃではスキルの書き出しが、ほかでは `init_meta.py` が glb に入れます。木のおもちゃの付け直しは、スキルの `scripts/kenri.py` です。
- 軽い木のおもちゃは、スキルの `scripts/init_lite.py` で取り込みます。
- 作り方は、木のおもちゃは[スキルの SKILL.md](../Potteri-wood-toys/skills/potteri-wood-toys/SKILL.md)、家具・小物・ゲームの素材は[こちらの SKILL.md](../.claude/skills/furniture-style-modeling/SKILL.md) です。

## 作り直す（再生成）

木のおもちゃは Python 3.13 と `bpy` 5.3.1、ほかは Blender 5.3.0 で動かします。出力は**リポジトリの外**に出し、`timeout` を付けます。

```
timeout 900 blender -b --factory-startup -P aboxx-props/source/hinoki.py -- <出力フォルダ> shelf-koshi,zataku-table
timeout 900 blender -b --factory-startup -P aboxx-props/source/fit.py -- <出力フォルダ> ash:512
COLOR_PX=512 timeout 900 blender -b --factory-startup -P aboxx-props/source/zabuton.py -- <出力 .glb> ai
timeout 900 blender -b --factory-startup -P aboxx-game-kits/source/shelf_props.py -- <出力フォルダ> toy-tile-tray
python3 aboxx-props/source/make_grain.py <出力 .png>      # 机の木目。Blender は要らない
python3 aboxx-props/source/gacha.py <出力フォルダ>         # ガチャの台 3 種とカプセル。Blender は要らない（numpy・Pillow と cc）
GACHA_FONTS=<フォント> python3 aboxx-props/source/gacha_signs.py <出力フォルダ>   # 売り切れの札とコンプリートの看板。要る物はスクリプトの先頭
python3 aboxx-props/source/gacha_signs_2d.py <上の出力> <出力フォルダ>            # その 2D の絵
```

- 使い方は各スクリプトの先頭、素材ごとの引数は `meta.json` の `generator.args` にあります。
- `mirror.py`・`standlamp.py`・`kotatsu.py` は、Sculta（v0.5.1）で `*.sculta` から出した形を読みます（[手順](../.claude/skills/sculta-usage/SKILL.md)）。
- `shelf_toys.py` は試作、`lineup.py` は並べて撮る補助です。`kotatsu.py`・`zabuton.py` には、採用していない色の設定も残っています。
- **Blender での作り直しは、家具・小物・ゲームの素材では確かめていません。** 同じ結果が出るかは、実行して比べるまで分かりません。机の木目は、同じ絵が出ます（2026-12-30 に確認）。木のおもちゃは、形の一致を確かめています（[`STYLE.md`](../Potteri-wood-toys/STYLE.md) の §4）。

## 容量と Git LFS

素材は約 0.9 GB あり、ほとんどが木のおもちゃです（今の件数と MB は [`catalog.md`](../catalog.md)）。いちばん大きいファイルでも 2 MB ほどです。

- **Git LFS は使っていません。** GitHub の 1 ファイルの上限（100 MB）には遠く、普通の git のまま push できます。
- 困るのは、clone が重いことと、絵を作り直して入れるたびに履歴が増えることです。GitHub がすすめる大きさ（1 GB 未満）に近いので、直しはまとめて入れます。
- LFS は無料枠と課金に関わるので、有効にするかはリポジトリの持ち主が決めます。

文書や道具だけを直すなら、絵とモデルを除いて取り寄せられます。

```
git clone --filter=blob:none --no-checkout https://github.com/youaoi/assets-box && cd assets-box
git sparse-checkout set --no-cone '/*' '!*.glb' '!*.png' '!*.webp' '!*.glb.gz' && git checkout main
```

## アプリとの関係

素材の**正本はここ**です。アプリは、自分の `assets/` に写した物を使います。食い違ったら、ここを直してから写します。

```
python3 tools/sync_to_app.py --app <アプリの絶対パス> --dry-run          # 何が違うかを見る
python3 tools/sync_to_app.py --app <アプリの絶対パス> --only fit-ash,zabuton-ai
```

- 写すのは、家具・小物・ゲームの素材だけです。上書きだけで、アプリのファイルは消しません。`.import` は写しません（Godot が作ります）。`app_status` が「使用していない」の素材（`standing-mirror`）は、`--only` で名指ししたときだけ写します。
- 木のおもちゃは、アプリの側の道具が絵を縮めて取り込みます。
- いまアプリに入っている家具・小物・ゲームの素材は、glb に著者名の表記が付く前の物です。違いは表記だけで、形と絵は同じです。
