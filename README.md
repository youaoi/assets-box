# assets-box

ボードゲームアプリ「ASOBI BOXX（仮）」（Godot 製）のために作った、**自作の 3D 素材 226 件**と、その作り方です。木のおもちゃ、部屋の家具と小物、ゲームの素材が入っています。

**使うときは、名前の表示が必要です。** 素材はすべて [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.ja)、著者名は **youaoi** です。商用でも使えます。書き方は次の「使うときの名前の書き方」にあります。

| フォルダ | 中身 | 数 | 容量 |
|---|---|---|---|
| [`Potteri-wood-toys/`](Potteri-wood-toys/STYLE.md) | ぽってりした木のおもちゃ。骨と 16 の動き、色替え用の絵つき | 175 | 815 MB |
| [`Potteri-wood-toys-lite/`](Potteri-wood-toys-lite/STYLE.md) | 低性能の端末向けの軽い木のおもちゃ（コンピューターの席のロボット）。骨なし・470 三角形 | 5 | 1 MB |
| [`aboxx-game-kits/`](aboxx-game-kits/STYLE.md) | ゲームの素材。いまは棚に置くゲーム（札立て・牌の盆・リバーシ・ソリティア・メモ帳と鉛筆） | 5 | 4 MB |
| [`aboxx-props/`](aboxx-props/STYLE.md) | 部屋の家具・灯り・敷物・棚の枠・壁の絵・扉と額と鏡、机の木目の画像 | 41 | 77 MB |

- 全部の一覧は [`catalog.md`](catalog.md)。
- 4 つのフォルダの素材をまとめて探し、3D で回して見られるカタログサイト（https://youaoi.github.io/assets-box/ ）があります。木のおもちゃは、動かして、色も替えられます。リポジトリを公開にしている間だけ出ます。しくみは [`site/README.md`](site/README.md)。

## 使うときの名前の書き方

ゲームのクレジット画面、配布ページ、動画の説明欄など、**使う人の目に入る所**に、次の 4 つを書きます。

1. **作品名**: フォルダの名前。1 点だけなら、素材の名前も（[`catalog.md`](catalog.md) にあります）
2. **著者名**: youaoi
3. **ライセンス**: CC BY-SA 4.0 と、その URL
4. **改変したか**: 色や形を変えたときは、何を変えたか。変えていなければ、書かなくてかまいません

できれば、出どころの URL（https://github.com/youaoi/assets-box ）も添えてください。

**そのまま使うとき**

```
Potteri-wood-toys © youaoi / CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/)
```

**1 点だけ、色を替えて使うとき**

```
「くま」（Potteri-wood-toys）© youaoi / CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/) / 改変: 色を青に変更
```

**いくつかのフォルダから使うとき**

```
Potteri-wood-toys, aboxx-props © youaoi / CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/) / 改変: aboxx-props の画像を縮小
https://github.com/youaoi/assets-box
```

- 素材に手を加えた物を配るときは、**同じ CC BY-SA 4.0** で配ります。
- glb の中にも、著者名とライセンスが入っています（`asset.copyright`）。消さずに残してください。
- くわしい説明と、言い切れない点は、フォルダごとの `CREDITS.md`（[木のおもちゃ](Potteri-wood-toys/CREDITS.md)・[軽い版](Potteri-wood-toys-lite/CREDITS.md)・[ゲームの素材](aboxx-game-kits/CREDITS.md)・[家具と小物](aboxx-props/CREDITS.md)）にあります。法律の専門家の確認は受けていません。

### ライセンスの範囲

ライセンスはフォルダごとに置いています（各フォルダの `LICENSE`）。素材のほか、そのフォルダの中のスクリプト・スキル・文書と、木のおもちゃのスキルで作った物にも、同じ条件が付きます。

- **ほかの人の物が 1 つだけあります。** `aboxx-props/source/vendor/cc0-props/` は、nayuengin さんの [CC0 PROPS](https://github.com/nayuengin/cc0-props) のコード 2 本の無改変の写しで、配布元の CC0 1.0 のままです。
- 4 つのフォルダの外（`tools/`・`site/`・`.claude/`・ルートの文書など）には、利用の許諾を出していません。
- 素材の形と絵は、どれもスクリプトから出た物です。スクリプトは AI（Claude）が書きました。外部のモデル・写真・画像は入っていません。

## 使うファイル

- **木のおもちゃ**: `<id>.glb` 1 つで、元の色のまま使えます。`_sakka` が付く方は、木の継ぎ目や塗り残しを足した「作家性版」です。色を替えるときは `_base.png`・`_zone.png`・`_iro.json` も使います（[`STYLE.md`](Potteri-wood-toys/STYLE.md) の §2、式は [`paint.md`](Potteri-wood-toys/skills/potteri-wood-toys/references/paint.md)）。
- **家具・小物・ゲームの素材**: `<素材名>.glb` 1 つで使えます。横の PNG は、glb の中の画像と同じ物です（`zabuton-*_albedo.png` の 3 枚だけは、色ちがいの絵）。
- `web/` はカタログサイト用の軽い版、`meta.json` は素材の記録です。使うだけなら要りません。

---

ここから下は、素材を作る・直す人のための説明です。AI（Claude）に作業を頼むときの案内は [`CLAUDE.md`](CLAUDE.md) にあります。

## 構成

```
assets-box/
  README.md / catalog.md / PUBLISH_CHECKLIST.md（公開に備える点検表）
  CLAUDE.md / .claude/skills/  … AI に作業を頼むときの案内とスキル
  tools/                       … 検査・取り込み・一覧作り（Python 標準ライブラリだけ。web/ を作るときだけ numpy と Pillow）
  site/                        … カタログサイト
  .github/workflows/           … 自動の点検、メタ情報の更新、サイトの配置（CI）
  Potteri-wood-toys/
    toys/<種類かテーマ>/<id>/   … 1 体ぶんの glb・色替え用の絵・meta.json・web/（フォルダ名の一覧は style.json の categories）
    botsu/<テーマ>/<id>/         … 採用しなかった体。理由と設計データつき（全体の一覧・件数には入れない）
    skills/potteri-wood-toys/   … 作り方のスキル（scripts/・examples/・references/・kensa/・first17/）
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
python3 tools/make_catalog.py           # catalog.md を作り直す
python3 tools/check.py                  # 全体の点検（実物との一致・著者名の表記・CC0 の混入・個人情報らしい文字）
```

素材を足す・直したら、この順に回してからコミットします。`web/` は、**元のファイルと同じコミット**に入れます。

main に入ると、CI が同じ点検をし、`meta.json`・`web/`・`catalog.md`・木のおもちゃの[題材の一覧](Potteri-wood-toys/skills/potteri-wood-toys/references/daizai.md)のずれを直して main に足します。だから、**push の前に `git pull`** します。くわしくは [`site/README.md`](site/README.md)。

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
- 作り方は、木のおもちゃは[スキルの SKILL.md](Potteri-wood-toys/skills/potteri-wood-toys/SKILL.md)、家具・小物・ゲームの素材は[こちらの SKILL.md](.claude/skills/furniture-style-modeling/SKILL.md) です。

## 作り直す（再生成）

木のおもちゃは Python 3.13 と `bpy` 5.3.1、ほかは Blender 5.3.0 で動かします。出力は**リポジトリの外**に出し、`timeout` を付けます。

```
timeout 900 blender -b --factory-startup -P aboxx-props/source/hinoki.py -- <出力フォルダ> shelf-koshi,zataku-table
timeout 900 blender -b --factory-startup -P aboxx-props/source/fit.py -- <出力フォルダ> ash:512
COLOR_PX=512 timeout 900 blender -b --factory-startup -P aboxx-props/source/zabuton.py -- <出力 .glb> ai
timeout 900 blender -b --factory-startup -P aboxx-game-kits/source/shelf_props.py -- <出力フォルダ> toy-tile-tray
python3 aboxx-props/source/make_grain.py <出力 .png>      # 机の木目。Blender は要らない
```

- 使い方は各スクリプトの先頭、素材ごとの引数は `meta.json` の `generator.args` にあります。
- `mirror.py`・`standlamp.py`・`kotatsu.py` は、Sculta（v0.5.1）で `*.sculta` から出した形を読みます（[手順](.claude/skills/sculta-usage/SKILL.md)）。
- `shelf_toys.py` は試作、`lineup.py` は並べて撮る補助です。`kotatsu.py`・`zabuton.py` には、採用していない色の設定も残っています。
- **Blender での作り直しは、家具・小物・ゲームの素材では確かめていません。** 同じ結果が出るかは、実行して比べるまで分かりません。机の木目は、同じ絵が出ます（2026-12-30 に確認）。木のおもちゃは、形の一致を確かめています（[`STYLE.md`](Potteri-wood-toys/STYLE.md) の §4）。

## 容量と Git LFS

素材は約 896 MB、`web/` は約 52 MB で、clone は 880 MB ほどあります。いちばん大きいファイルは 1.9 MB（`shelf-cornice.glb`）です。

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
