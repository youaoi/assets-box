# assets-box（ASOBI BOXX（仮）の自作素材の置き場・作業場）

日本語（敬語）で、結論から答えます。

## 目的

ボードゲームアプリ「ASOBI BOXX（仮）」（Godot 製）の**自作素材の正本**を保管し、**新しい素材を量産する作業場**です。素材の形も絵もスクリプトから出します（木のおもちゃは `bpy` 5.3.1、家具・小物・ゲームの素材は Blender 5.3.0）。素材はすべて **CC BY-SA 4.0・著者名 youaoi・記名必須**です。アプリ本体は別のリポジトリ（非公開）で、写した物を自分の `assets/` に持ちます。写す手順は `tools/README.md` にあります。

## 最初に読む

1. `README.md`（使う人向け。中身・ファイルの選び方・名前の書き方）と `tools/README.md`（作る人向け。構成・点検と取り込みの手順・LFS の判断）
2. 作るスタイルの `STYLE.md`（絵柄の決まり。作る前に必ず）と `style.json`（機械の検査が読む決まり）。スタイルは `aboxx-props/`（部屋の家具と小物）、`aboxx-game-kits/`（棚に置くゲーム・ゲームの箱・机に広げるゲーム。いま入っているのは棚に置くゲームだけ）、`Potteri-wood-toys/`（木のおもちゃ。骨と動き入り）、`Potteri-wood-toys-lite/`（低性能の端末向け。骨なし）
3. `catalog.md`（全素材の一覧。素材名を重ねない）
4. `PUBLISH_CHECKLIST.md`（公開に備える点検。公開前に未決の点がある）

## スキル（`.claude/skills/`）

| スキル | いつ使うか |
|---|---|
| `furniture-style-modeling` | 素材を新しく作って取り込む（作る前の決め事 → Blender → 検査 → meta → catalog → コミット）。新しいスタイルを足す手順も |
| `blender-modeling` | Blender 5.3.0 のヘッドレス実行・スクリプトの引数・共通コード（propkit/partkit）・ハマりどころ |
| `sculta-usage` | 硬い形を Sculta v0.5.1 で書いて Blender の仕上げへ渡す流れ（Sculta 本体は同梱しない） |
| `potteri-wood-toys` | 木のおもちゃ（アバターの駒）を新しく作る・直す・色を替える。実体は `Potteri-wood-toys/skills/potteri-wood-toys/`（`.claude/skills/` からはリンク） |
| `potteri-wood-toys-lite` | 骨なし・600 三角形以下の軽い木のおもちゃ（CPU の席のロボットなど）を作る・直す。実体は `Potteri-wood-toys-lite/skills/potteri-wood-toys-lite/` |
| `potteri-gacha-daishi` | 木のおもちゃのカテゴリから、ゲーム内のガチャの台紙（正方形の絵。`Potteri-wood-toys/gacha-daishi/`）を作る・直す。実体は `Potteri-wood-toys/skills/potteri-gacha-daishi/` |
| `asset-license-check` | 自作か外部かの仕分け、本体の台帳に書く行、公開前の点検 |

## 道具（`tools/`。Python 標準ライブラリだけ。Blender は要らない）

`check_asset.py`（素材 1 件ごとの検査）・`check.py`（全体の点検）・`init_meta.py`（家具・小物・ゲームの素材の取り込みと meta.json。glb に著者名も入れる）・`stamp_license.py`（同じ素材の glb に著者名とライセンスを付け直す）・`init_toy.py`（木のおもちゃの取り込みと meta.json。軽い版はスキルの `init_lite.py`）・`make_catalog.py`（catalog.md と、木のおもちゃの題材の一覧、文書の中の件数の生成）・`narabi.py`（README の並びの絵。Pillow が要る）・`refresh_meta.py`（実物から決まる項目と、サイト用の軽い版 `web/` を作り直す。`web/` には numpy と Pillow が要る）・`botsu.py`（ボツにした体を理由つきで残す・その点検）・`gacha.py`（ガチャの台紙の点検。台紙を置いた・描き直したあとは `gacha.py karuku` を 1 回）・`ci_assets.py`（CI が呼ぶ）・`sync_to_app.py`（本体へ写す）・`inspect_glb.py`。使い方は各ファイルの先頭の説明。`python3 tools/check_asset.py` と `python3 tools/check.py` が通ることが、コミットの前の条件。

## CI とカタログサイト（`site/README.md`）

- main に入ると、CI が変わった素材の `meta.json`（実物から決まる項目）・`web/`・`catalog.md`・文書の中の件数を直して main に足します。件数は手で書きません。**push の前に `git pull` します。**
- 元のファイルを直したら、`web/` も同じコミットに入れます（取り込みの `init_toy.py`・`init_meta.py` が一緒に作る。手で直したときは `tools/refresh_meta.py <名前>`）。
- 木のおもちゃを新しく考えるときは、絵を開かずに、題材の一覧（`Potteri-wood-toys/skills/potteri-wood-toys/references/daizai.md`。自動で更新）の近い分け方だけを読みます。
- サイトは、main に入ったときに、サイトの出力に効く変更（素材・`site/`・スタイルの設定など。文書と点検の道具だけなら飛ばす）があれば、GitHub Pages（https://youaoi.github.io/assets-box/）へ配置されます。判定は `.github/scripts/plan-deploy.sh`、しくみは `site/README.md` の CI の節です。**配置のたびに約 71 MB の artifact ができ、無料枠は 0.5 GB です**（配置のあとに CI が古い分を消します）。同じ日に何度も配置するときは、まとめて入れます。検査に落ちた素材を main に置かない（サイトは main 全体から作る）。

## やってはいけないこと

- **外部素材・外部由来の物を置かない**（Kenney・gobkit・OpenGameArt・購入素材・写真・外部のフォントや音・cc0-props の素材そのもの。CC0 でも）。出どころが「自作」と確かに言えない物は置かず、ユーザーに報告する。
- **秘密・個人情報・ユーザーの絶対パスを書かない**（スクリプト・meta・文書・コミットのメール）。コミットのメールは GitHub の noreply のまま。
- **リポジトリの公開範囲を変えない。** 変えるのはユーザー（手順は `PUBLISH_CHECKLIST.md` の §5）。履歴の作り直しや force push もしない。
- **ライセンスを変えない。** ライセンスはスタイルごとに決める（`Potteri-wood-toys/`・`Potteri-wood-toys-lite/`・`aboxx-game-kits/`・`aboxx-props/` のどれも CC BY-SA 4.0・著者名 youaoi）。**自作の物を CC0 にしない**（ユーザーの決定 2026-12-30。`tools/check.py` が NG にする。例外は無改変の外部コード `vendor/` だけ）。全体の `LICENSE` は置かない。Blender を動かすスクリプトだけは GPL-3.0-or-later も選べる（ユーザーの決定 2026-12-30。先頭に SPDX の 2 行を書く。`tools/check.py` が見る）。変えるのはユーザーの決定。
- **課金・外部サービスの登録・秘密の登録をしない。** Git LFS を有効にしない（必要なら提案だけ。`tools/README.md` の判断を見る）。
- **道具の本体（Blender・Sculta・Godot）を置かない。** Sculta は GPL-3.0。入手元とバージョンを書くだけ。
- `aboxx-props/source/vendor/cc0-props/` は**無改変**（`tools/check.py` が SHA-256 を照合）。
- 決まり（`style.json`）を黙って緩めない。緩めるのはユーザーの決定。
- 本体リポジトリのファイルを直さない（読むだけ）。本体の台帳・宣言・テストの変更は本体側で行う。
- **コミットに AI の表記を入れない**（`Co-Authored-By`・「Generated with …」・セッション URL を含めない）。

## 重い実行の決まり

Blender の焼き込みは CPU を使います。回す前に「必要か」「まとめて 1 回で回せるか」を考え、必ず `timeout` を付け、同時に 2 本回さず、出力はリポジトリの外へ出します。順番待ちになったら再考します。

## 報告のしかた

作った物・検査の結果（`check_asset.py` の NG/WARN の件数）・**未検証の点**（Blender を実行していない、見た目の目視をしていない、本体の Godot で見ていない、Sculta を実行していない、など）を分けて書きます。検査が通ったことと、見た目が良いことは別です。

<!-- decision-cards:start -->
## 判断カード（swipe-decision-cards MCP）

- カードのプロジェクト名: `assets-box`。フォルダ名やワークツリー名が違っても、必ずこの名前を使う
- 私の判断が必要になったら、チャットで止まって待たずに、スキル `decision-cards` に従って判断カードを作る。スキルがなければ、MCP サーバーの説明に従う
- 元に戻せない操作（削除、公開、課金、外部への送信）の前に `risk: high` のカードを作り、承認されるまで実行しない
- 作業の区切りと次の開始時に、このプロジェクトの回答を確認する（`list_cards` の `unread: true`）
- 会話中ですぐ答えが返るときと、MCP が使えないときは、チャットで聞く。承認は省略しない
<!-- decision-cards:end -->
