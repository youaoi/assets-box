# ASOBI BOXX（仮）の 3D 素材集

ボードゲームアプリ「ASOBI BOXX（仮）」のために作った、木のおもちゃ、部屋の家具と小物、ゲームの素材です。`.glb` の 3D モデルで、Godot や Blender など、glTF を読めるソフトで使えます（机の木目だけは画像です）。

木のおもちゃのスタイル「Potteri」は、ぽてっとした可愛さを数式で決めています。だから、ここにない題材も、同じ雰囲気で作り足せます。

**商用でも無料で使えます。使うときは、著者名（youaoi）の表示が必要です。** 手を加えて配るときは、同じライセンス（[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.ja)）にします。[そのまま写せる書き方](#名前の書き方)

![木のおもちゃ、部屋の家具と小物、ゲームの素材の並び](.github/images/narabi.webp)

## 特徴

### ない物は、好みで作り足せます

木のおもちゃは、ここにない題材でも、AI に頼めば新しく作れます。同じ雰囲気で、骨と 16 の動きも付きます。たとえば、こう頼みます。

> 忍びの里をテーマに、木のおもちゃを 10 体作って

![忍びの里をテーマに作った木のおもちゃ 10 体](.github/images/shinobi.webp)

この 10 体は、14 体作った中から選びました。

作り方は[スキル](Potteri-wood-toys/skills/potteri-wood-toys/SKILL.md)にまとめてあります。要るのは、スキルを読んでコマンドを動かせる AI（Claude で確かめています）と、Python 3.13、Python 用の Blender（`bpy` 5.3.1）です。

### 可愛さを、数式で決めています

木のおもちゃのスタイル「Potteri」は、ぽてっとした可愛さを数式にして、**ぽってりレベル**（0〜10）という数字 1 つで調整できるようにしました。数字を上げるほど、下がふくらみ、上がすぼまり、どっしり座ります。だから、題材が変わっても、同じ可愛い雰囲気をくり返し作れます。

![ぽってりレベル 0、2、3、5、7、10 の形](.github/images/level.webp)

目安は、丸い物と顔が 3、柔らかい体が 5、乗り物などの硬い体が 2 です。[数式を見る](Potteri-wood-toys/skills/potteri-wood-toys/references/script.md#ぽってりレベル)

## 入っている物

<!-- 自動: スタイル -->
全部で 236 点です。

| 種類 | 数 | 中身 |
|---|---|---|
| [木のおもちゃ](Potteri-wood-toys/STYLE.md)<br>`Potteri-wood-toys` | 175 | 動物、乗り物、妖怪など。骨と 16 の動きがあり、色を替えられる |
| [軽い木のおもちゃ](Potteri-wood-toys-lite/STYLE.md)<br>`Potteri-wood-toys-lite` | 5 | 低性能の端末向けのロボット。骨なし、色替えあり |
| [部屋の家具と小物](aboxx-props/STYLE.md)<br>`aboxx-props` | 51 | 家具、灯り、敷物、棚の枠、壁の絵、扉と額と鏡、ガチャの台、机の木目の画像 |
| [ゲームの素材](aboxx-game-kits/STYLE.md)<br>`aboxx-game-kits` | 5 | 棚に置くゲーム（札立て、牌の盆、リバーシ、ソリティア、メモ帳と鉛筆） |
<!-- /自動 -->

## 探す

- **[カタログサイト](https://youaoi.github.io/assets-box/)**: 3D で回して見て、そのままダウンロードできます。木のおもちゃは、動かしたり、色を替えたりもできます。テーマごとのガチャの台紙は、おもちゃのファイルごと、まとめて zip で保存できます。
- **[一覧の表](catalog.md)**: 全部の名前、三角形の数、大きさ。素材のフォルダへつながっています。
- **[ボツのカタログ](https://youaoi.github.io/assets-box/botsu/)**: 採用しなかった木のおもちゃと、その理由。

## コマンドで取る

カテゴリ 1 つだけを、履歴なしで取れます（Git 2.35 以上）。例は「忍びの里」の 10 体と台紙で、約 53 MB です。

```sh
git clone --depth 1 --filter=blob:none --sparse https://github.com/youaoi/assets-box.git shinobi
git -C shinobi sparse-checkout set --no-cone Potteri-wood-toys/toys/shinobi "Potteri-wood-toys/gacha-daishi/**/shinobi.*" "Potteri-wood-toys/LICENSE*"
```

ほかのカテゴリのコマンドは、カタログサイトの台紙のページ（木のおもちゃ）と、素材のページの「ファイル」（ほかの素材）からコピーできます。

全部なら、次の 1 行です。約 1 GB で、取ったあとは `.git` と合わせて約 2 GB になります。

```sh
git clone --depth 1 https://github.com/youaoi/assets-box.git
```

## どのファイルを使うか

使うだけなら、素材のフォルダにある `.glb` 1 つで足ります。

**木のおもちゃ**（例: `bear`）

| ファイル | 使いどころ |
|---|---|
| `bear.glb` | 通常版。骨と動きが入り、元の色のまま使える |
| `bear_sakka.glb` | 作家性版。形と動きは同じで、木の継ぎ目や塗り残しがある |
| `_base.png`、`_zone.png`、`_iro.json` | 色を替えるとき。[塗り方の式](Potteri-wood-toys/skills/potteri-wood-toys/references/paint.md) |

- 動きは 16 種類で、どのおもちゃも同じ名前です（`joy` よろこぶ、`bow` お辞儀、`wave` 手をふる など）。[動きの一覧](Potteri-wood-toys/skills/potteri-wood-toys/references/rig.md#動き)
- 何もしていないときは `stand` を流します。首を少しかしげた、標準の立ち姿です。
- 色替え用の絵は、通常版と作家性版を混ぜると、もようがずれます。`_sakka` の付く物どうしで組にしてください。
- 軽い版には骨と動きがなく、`.glb` は 1 つだけです。作家性版は色替え用の絵で表します。[くわしく](Potteri-wood-toys-lite/STYLE.md)

**部屋の家具と小物、ゲームの素材**

- `.glb` 1 つで使えます。横にある PNG は、その中の画像と同じ物です。`zabuton-`・`gacha-block-`・`gacha-capsule-` で始まる絵は、色ちがいです。ガチャの台は、台紙と透明の板を使う側で付けます（[使い方](aboxx-props/GACHA.md)）。売り切れの札とコンプリートの看板は、日本語と英語があります（[使い方](aboxx-props/GACHA_SIGNS.md)）。`gacha-open-` で始まる 3 点は、カプセルを開ける光の演出です。カプセルとおもちゃを付けて使います（[使い方](aboxx-props/GACHA_OPEN.md)）。
- 大きさは、家具と小物が 1 = 1 m、ゲームの素材が 1 = 100 px です。

**どの素材にもある物**

- `web/` はカタログサイト用の小さい版、`meta.json` は記録です。使うだけなら要りません。

## 名前の書き方

ゲームのクレジット画面、配布ページ、動画の説明欄など、**使う人の目に入る所**に載せてください。

```
Potteri-wood-toys © youaoi / CC BY-SA 4.0
https://creativecommons.org/licenses/by-sa/4.0/
https://github.com/youaoi/assets-box
アセットの一部と生成スキルを利用（一部改変）
```

最後の行は、使い方に合わせて書き換えてください。色や形を変えたときは「改変」と分かれば十分で、細かく書く必要はありません。

- 1 行目は、使ったフォルダの名前です。いくつか使ったときは、`Potteri-wood-toys, aboxx-props` のように並べます。
- 手を加えた素材を配るときは、同じ CC BY-SA 4.0 で配ってください。
- `.glb` の中にも著者名とライセンスが入っています。消さずに残してください。

### ライセンスの範囲

- CC BY-SA 4.0 なのは、上の表の 4 つのフォルダです。素材のほか、中のスクリプト、文書、木のおもちゃのスキルで作った物にも付きます。くわしい説明は、各フォルダの `CREDITS.md` にあります（[木のおもちゃ](Potteri-wood-toys/CREDITS.md)、[軽い木のおもちゃ](Potteri-wood-toys-lite/CREDITS.md)、[家具と小物](aboxx-props/CREDITS.md)、[ゲームの素材](aboxx-game-kits/CREDITS.md)）。
- Blender を動かすスクリプトだけは、GPL-3.0-or-later も選べます（ファイルの先頭に書いてあります）。
- **ほかの人の物が 1 か所だけあります。** [`aboxx-props/source/vendor/cc0-props/`](aboxx-props/source/vendor/cc0-props/) のコード 2 本は、nayuengin さんの [CC0 PROPS](https://github.com/nayuengin/cc0-props) の写しで、CC0 1.0 のままです。家具と小物、ゲームの素材の土台に使いました。
- 4 つのフォルダの外（`tools/`、`site/` など）には、利用の許諾を出していません。

## 制作について

- 素材は AI（Claude）を使って作りました。Claude が書いたスクリプトを、主に Blender で動かし、形と絵を出しています。
- PNG の多くには、Claude が扱ったファイルであることを示す来歴の記録（C2PA）が付いています。見た目には影響しません。

## 素材を作る・直す人へ

フォルダの構成、点検、取り込みの手順は、[こちら](tools/README.md)にまとめています。木のおもちゃのほかにも、[軽い木のおもちゃ](Potteri-wood-toys-lite/skills/potteri-wood-toys-lite/SKILL.md)と、[家具と小物](.claude/skills/furniture-style-modeling/SKILL.md)の作り方があります。
