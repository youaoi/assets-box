---
name: furniture-style-modeling
description: 家具・灯り・敷物・壁の絵・扉・棚に置くゲームなどを、スタイル（aboxx-props・aboxx-game-kits など）の決まりに沿って新しく作り、検査して assets-box に取り込む手順。新しい素材を作る・量産する・部屋のテーマを足す・別の絵柄のスタイルを足すと言われたときに使う。スタイルの決まりは aboxx-props/STYLE.md と aboxx-props/style.json。
---

# furniture-style-modeling

素材を作って assets-box に置くまでの手順です。**作る前に `aboxx-props/STYLE.md`（人向けの決まり）を読み、機械の検査は `aboxx-props/style.json`** を使います。**棚に置くゲーム・ゲームの箱・机に広げるゲームは、ここではなく `aboxx-game-kits/` に作ります**（先に `aboxx-game-kits/STYLE.md` を読み、下の手順のスタイル名を読み替える）。ライセンスはどちらも CC BY-SA 4.0・youaoi・記名必須で、CC0 にはしません。Blender の操作は `blender-modeling`、Sculta は `sculta-usage`、台帳とライセンスは `asset-license-check` のスキルを使います。

## 0. やってよいこと・いけないこと

- やってよい: `aboxx-props/source/` のスクリプトを足す・直す／Blender を回して glb を作る（`blender-modeling` の注意を守る）／素材 dir・`meta.json`・`catalog.md` の更新／コミット（AI の表記を入れない）／`main` への push（検査が通ってから。先に `git pull`）。
- **やってはいけない**: 外部素材・外部由来の物（Kenney・gobkit・OpenGameArt・購入素材・写真）を置く／秘密・個人情報を置く／リポジトリの公開への切り替え／課金・外部サービスの登録／Git LFS の有効化／Sculta・Blender・Godot の本体を置く／`vendor/` の無改変コードを直す。
- 作ってよいかの承認: 本体のアプリに入れるのはユーザーの承認後。**このリポジトリに保管するだけなら承認前でもよい**が、`meta.json` の `app_status` を「未採用（保管のみ）」にする。承認されていない物を、採用されたように書かない。

## 1. 作る前に決めること

1. **何の素材か**（kind・置く部屋・スロット）: `aboxx-props/style.json` の `kinds` から選ぶ（furniture・lamp・rug・wall-art・shelf-frame・fitting・texture。棚に置くゲームは `aboxx-game-kits/style.json` の toy-stand）。本体の宣言（`RoomFurniture`）の役割名（`corner`・`mirror`・`lamp`・`table`・`seat`・`rug`・`shelf`・`door`・`sign`・`shell.wall`・`extra`・`small`）を `slot` に書く。
2. **素材名**: 英小文字・数字・ハイフン。本体の `assets/props/` に置く名前と同じ（例 `kaku-andon`）。既存の名前（`catalog.md`）と重ねない。複数の部屋で使う物は `props/shared/`、1 つの部屋なら `props/<部屋>/`、「遊ぶ」の棚に置くゲームは `aboxx-game-kits/` の `play-shelf/`、2D の画像は `art/`。
3. **予算**: 三角形 6,500 まで・画像の大きさ（大きい物は色 1024px、小さい物は 512px）・素材全体 4 MB まで（`STYLE.md` §2）。大きさは実物の寸法で、原点は足元の中心（`STYLE.md` §3）。
4. **近い既存素材**を見つけ、そのスクリプトの関数をひな形にする（例: 椅子は `quanyi_chair`・`balloon_chair`・`velvet_chair`）。`catalog.md` の「作り方」の列と `meta.json` の `generator.args` で素材 → 関数が分かる。

## 2. 作る

1. 該当テーマのスクリプト（`hinoki.py`・`lantern.py`・`navy.py`・`fuji.py`・`fit.py` など。棚に置くゲームは `aboxx-game-kits/source/shelf_props.py`）に関数を足し、末尾の `run({...})` に登録する（新しい部屋のテーマなら、近いスクリプトを写して `<テーマ>.py` を作る）。形は `partkit.py` の関数（`blender-modeling` の reference.md）。**配色・質感は `STYLE.md` §1 に従う**（低彩度・艶は抑える・光るのは真鍮と灯りだけ）。
2. Blender を回す（**出力はリポジトリの外の新しい空のフォルダ**）:
   ```
   OUT=$(mktemp -d)        # 例。出力の絶対パスを控える
   timeout 900 blender -b --factory-startup -P aboxx-props/source/<テーマ>.py -- "$OUT" <素材名>
   ```
   複数の素材は `-- "$OUT" 名前1,名前2` で 1 回にまとめる（起動と準備を何度も払わない）。ログの `TRIS`・`SIZE_M`・`BAKE`・`TOTAL` を読む。失敗・タイムアウトのときは、同じコマンドを黙って繰り返さず、原因（ログの最後の行）を見る。
3. **この環境で Blender を回していない場合は、素材を作ったと書かない**（「未検証」と報告する）。

## 3. 検査して取り込む

```
python3 tools/inspect_glb.py "$OUT/<素材名>.glb"          # 三角形・部品名・画像の大きさを目で確認
python3 tools/init_meta.py --glb "$OUT/<素材名>.glb" --style aboxx-props --group props/<部屋> \
    --kind <kind> --title <日本語の名前> --rooms <部屋,…> --slot <スロット> --script <テーマ>.py --args <素材名> \
    [--note 文]        # glb と画像を置き、著者名とライセンスを入れ、meta.json を作る（--dry-run で先に確認）
python3 tools/check_asset.py <素材名>                      # NG が 0 になるまで直す
python3 tools/make_catalog.py                              # catalog.md を作り直す
python3 tools/check.py                                     # 全体の点検（著者名の表記・CC0 の混入・個人情報・パス・vendor の SHA-256 まで）
```

- `check_asset.py` が見る物: glb の形式（先頭・版・長さ・chunk）・三角形が上限以内で meta と一致・材質 1 つ・skin/animation/拡張なし・画像の名前と大きさ（2 の冪・正方形・色より大きくない）・PNG 写しが埋め込みと同一・容量・原点（警告）・meta の必須項目。**決まりを破ったときは、素材を直す。`style.json` を緩めるのはユーザーの決定が要る**。
- `init_meta.py` は、カタログサイト用の軽い版 `web/` も作る（numpy と Pillow が要る）。**glb と同じコミット**に入れる。glb や絵だけを直したら `python3 tools/refresh_meta.py <素材名>`。
- `meta.json` を整える: `init_meta.py` は `app_status`=「未採用（保管のみ）」・`ledger.row`=0 で作る。本体に採用されたら、`app_status`・`ledger.row`・`note` を直し、本体の台帳に行を足す（`asset-license-check`）。`created` は取り込んだ日。**`meta.json` を手で書き換えたら `check_asset.py` をもう一度回す。**
- 色ちがいは、形の glb を増やさず、画像だけを差し替える（`zabuton-ai` と `zabuton-<色>_albedo.png` の作りを参照。`meta.json` の `files`・`app_paths` にそのファイルを足す）。

## 4. コミットする

- 意味のまとまりごとに分ける（例: スクリプトの追加／素材 1 点（または 1 部屋分）／catalog と文書）。`git status` で、意図しないファイル（`.DS_Store`・`.import`・出力フォルダの残り）が入っていないか見る。
- コミットメッセージに AI の表記・共同著者を入れない。メールは GitHub の noreply のまま（`git config user.email` を確認する）。
- push する前に `python3 tools/check.py` と `python3 tools/check_asset.py` が通っていること。main に入ると CI が同じ点検をし、`meta.json`・`catalog.md` のずれを直して足すので、次に push する前に `git pull` する。

## 5. 本体へ戻すとき

`python3 tools/sync_to_app.py --app <本体の絶対パス> --dry-run` で差分を見てから、`--only <素材名>` で写す（`.import` は写さない。Godot が作る）。本体側の変更（`RoomFurniture` の宣言・台帳・テスト）は本体のリポジトリで行う（ここでは行わない）。

## 6. 新しいスタイル（別の絵柄）を足す

1. 同じ階層に新しいスタイルの dir を作る（`<新スタイル>/`。英小文字・ハイフン）。**直下に `style.json` を置く**（`tools/` はこれでスタイルと見なす）。生成スクリプトは `source/` か `skills/<スキル名>/` に置く。ライセンスはスタイルごとに決める（ユーザーの決定。自作の物を CC0 にはしない）。`LICENSE`・`CREDITS.md`・`license.json` は `aboxx-props/` の物をひな形にする。
2. `<新スタイル>/style.json`（`aboxx-props/style.json` をひな形に、`name`・`summary`・`kinds`・`limits`・`images`・`origin` を新しい絵柄に合わせる。数値は既存素材の実績ではなく、**この絵柄の決まり**として決める）と、`<新スタイル>/STYLE.md`（見た目の言語化・技術の決まり・原点と向きと大きさ・影と光る面・作り方の目安。`aboxx-props/STYLE.md` の章立てに倣う）を書く。**絵柄の決定はユーザーのもの**。新しいスタイルを作るのは、依頼があったときだけ。
3. `<新スタイル>/source/` に、そのスタイルの生成スクリプトと共通コードを置く。土台のコードは `aboxx-props/source/vendor/cc0-props/` を共有できる（`propkit.py` は `CC0_PROPS_SRC` で別の場所を指せる。コピーするなら無改変・`SHA256SUMS` つき）。
4. 素材は `<新スタイル>/props/…` などに置き、`init_meta.py --style <新スタイル>` で `meta.json` を作る。`check_asset.py --style <新スタイル>` が通ること。カタログサイトに載せるなら、`site/README.md` の「スタイルを足す」も行う。`make_catalog.py` を回し（`catalog.md` と README の表が変わる。README の説明文は `site/config.json` の `about`）、`tools/README.md` の構成の欄を直す。
5. 外部のコードや素材を土台にするときは、出どころ・ライセンス・コミット・SHA-256 を `vendor/<名前>/README.md` に書き、`asset-license-check` を通す（CC0 の物でも、置く前にユーザーに確認する。外部のコードは配布元のライセンスのままにし、`vendor/` の外へ出さない）。

## 7. 未検証になりやすい点（報告に必ず書く）

- Blender の再生成・焼き込みを実行していないこと／見た目（色・質感・形のかわいさ）の目視確認／本体の Godot に置いたときの見え方・当たり・負荷／Sculta の実行。検査スクリプトが通ることと、見た目が良いことは別。
