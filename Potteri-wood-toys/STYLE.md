# スタイル Potteri-wood-toys

ASOBI BOXX（仮）でアバターの代わりに使う、ぽってりした木のおもちゃです。機械が検査できる決まりは [`style.json`](style.json)、作り方は [`skills/potteri-wood-toys/SKILL.md`](skills/potteri-wood-toys/SKILL.md) にあります。aboxx-props（部屋の家具）とは別の絵柄なので、決まりを混ぜません。ライセンスは CC BY-SA 4.0 で、使うときは著者名 youaoi の表示が必要です（[`CREDITS.md`](CREDITS.md)）。

このスタイルの特徴は 2 つです。

- **可愛さを数式で決めています。** 下をふくらませ、上をすぼめる変形を、ぽってりレベル 0〜10 の数字 1 つで調整します。題材が変わっても、同じ雰囲気をくり返し作れます（[数式](skills/potteri-wood-toys/references/script.md#ぽってりレベル)）。
- **ない題材を作り足せます。** スキルを読める AI に「〇〇のおもちゃを作って」と頼むと、同じ雰囲気の体が、骨と 16 の動きつきでできます。できた物は、検査と 1 枚の絵で採用かボツかを決めます。

## 1. 見た目

![見本シート](skills/potteri-wood-toys/references/style_sheet.png)

完成した8体の[見本シートと特徴](skills/potteri-wood-toys/references/style_sheet.md)が基準です。新しい体は、太さ・顔・木目・色をこれに合わせ、形は写しません。合格とボツの線は[監査の基準](skills/potteri-wood-toys/references/kansa.md)、入っている題材は[題材の一覧](skills/potteri-wood-toys/references/daizai.md)にあります。

- 木を削って塗った玩具。重心が低く、下がふっくらしている（ぽってりレベル: 顔と丸い物 3、柔らかい体 5、硬い体 2）。
- 主役の色は1〜2色で、くすんだ塗装に白木を合わせる。目は黒い点だけ。乗り物、食べ物、置物には目を付けない。
- 首のある動物は、首を6度かしげた姿が標準の立ち姿。

## 2. 1体のファイル（`toys/<分け方のフォルダ>/<id>/`）

| ファイル | 中身 |
|---|---|
| `<id>.glb` | 通常版。形、骨、動き16、元の色の絵1枚 |
| `<id>_base.png` | 色のない木目と陰影 |
| `<id>_zone.png` | 塗る場所の地図（R=メイン、G=サブ、B=木地、黒=固定） |
| `<id>_iro.json` | 元の色と塗りの濃さ |
| `<id>_sakka.glb`・`_sakka_base.png`・`_sakka_zone.png`・`_sakka_iro.json` | 作家性版。形、UV、骨、動きは通常版と同じで、絵だけが違う |
| `meta.json` | 作り方、骨タイプ、容量などの記録 |
| `web/` | カタログサイト用の軽い版（約 0.3 MB）。上のファイルから `scripts/web.py` が作る。手で直さない。ゲームでは使わない |

**4つのファイルは、必ず同じ版どうしで組にします。** 通常版の GLB に作家性版の zone を合わせると、塗り残しや蝶の模様がずれます。色替えの計算式は [`references/paint.md`](skills/potteri-wood-toys/references/paint.md) にあります。

### ボツ（`botsu/<テーマ>/<id>/`）

採用しなかった体を、あとで調整して使えるように残します。通常版のファイル、設計データ（`sekkei.json`）、`web/`、`meta.json`（どこが悪いか・原因・直すならどこか・良い所・当たった基準・日付）が入ります。`catalog.md`・件数・決まりの検査・ゲームへの取り込みには入れません。入れ方は [`tools/botsu.py`](../tools/botsu.py)、理由の一覧は [`references/botsu.md`](skills/potteri-wood-toys/references/botsu.md) です。

## 3. 技術の決まり

- 1体 1,400 三角形以下（ゲームの上限）、材質1つ、絵は 1024px、骨は Godot の人型の名前＋Tail。
- 正面は Blender で −Y（GLB では +Z）、足元が原点。大きさは、いちばん長い辺がおよそ 1.0。
- 動きの名前は全員同じ: `joy` `frustrated` `sorrow` `fun` `surprise` `idea` `shy` `root` `whew` `nod` `breath` `sway` `look`（ゲームのエモーションと同じ13種類）、`bow` `wave`、何も再生しないときの `stand`。

## 4. 入っている体

`toys/` の下は、種類かテーマごとのフォルダに分けます。フォルダ名と中身の一覧は `style.json` の `categories` にあり、そこにない名前のフォルダは検査で止まります。名前（日本語）と数は [`catalog.md`](../catalog.md) で見られます。

<!-- 自動: フォルダ -->
全部で 175 体です。

| フォルダ | 中身 | 数 |
|---|---|---|
| `mijika/` | 身近な動物 | 10 |
| `mori/` | 森の動物 | 13 |
| `savanna/` | サバンナ・ジャングル | 11 |
| `tori/` | 鳥 | 8 |
| `mizube_mushi/` | 水辺・虫 | 10 |
| `kyoryu_fantasy/` | 恐竜・空想 | 6 |
| `norimono_omocha/` | 乗り物・おもちゃ | 7 |
| `yokai/` | 捨てられた道具の妖怪 | 10 |
| `junkfood/` | 真夜中に動きだすジャンクフード | 10 |
| `punk/` | パンク・メタルバンドの動物 | 10 |
| `poison/` | 毒をもつ植物と生き物 | 10 |
| `hakaba/` | お墓のゆかいな住人 | 10 |
| `shinkai/` | 深海の異形 | 10 |
| `yuenchi/` | 廃遊園地のこわれた仲間 | 10 |
| `kodai/` | 古代文明の謎の神像 | 10 |
| `uchu/` | 宇宙から来た寄生生物 | 10 |
| `micro/` | 体の中のミクロ生物 | 10 |
| `shinobi/` | 忍びの里 | 10 |
<!-- /自動 -->

- 上の7つは、色替えの試着ページと同じ分け方です。ほかはテーマごとに作った体で、ID がフォルダ名から始まります（例 `yokai_kasa`）。
- 上の7つの65体は、アプリのアバターで使っています。テーマの体は、まだアプリに入れていません（2026-12-30）。
- フォルダを分けても ID は全体で1つだけです。同じ ID を別のフォルダに置くと、検査で止まります。

### テーマの体

- 忍びの里の10体は、設計データ `sekkei/shinobi.json` から `scripts/tsukuru.py` で作りました。作ったあとに型を直したので、作り直すと継ぎ目の場所や部品の曲がり方が少し変わります。ボツにした4体は `botsu/shinobi/` に、理由と設計データつきで残しています。
- 忍びの里より前の100体は、`examples/<id>.py` から作り直せます。形は、2026-12-29 に100体すべてを作り直して比べ、同じでした（きっぷ売り場とバクテリオファージは、スキルの直しに合わせて作り直した物を入れました）。絵まで作り直して比べてはいません。
- `punk_*` の10体は、共通の部品 `examples/punk_parts.py` を読み込みます。
- 体の横に持ち物や取っ手がある物は、横の中心が最大 14 cm ずれます（検査の WARN。`yuenchi_cup` など）。
- 書き出したあとの手入れ（絵の重なり、突き抜け、動くと見える黒い帯など）は、`examples/` の後処理のスクリプトが行い、各 `examples/<id>.py` が最後に呼びます。`yuenchi_*` と `kodai_*` の分は `yuenchi_kodai_teire.py`、黒い帯は共通の `kage_naoshi.py` です。

### 種類ごとの65体の骨タイプ

| 骨タイプ | おもちゃ | 補足 |
|---|---|---|
| `stand` | bear、beaver、bunny、chick（ヒヨコ）、dragon、duck、eagle、giant_panda（パンダ）、hamster、jackalope（角のあるウサギ）、koala、mallard（カモ）、monkey、mouse、penguin、raccoon、squirrel、yeti、bat、robot、crystal_golem、caterpillar、crab | 足で立つ鳥とコウモリは、翼を腕にした。ワシも足で立つ |
| `quad` | cat、dog、corgi、fox、hyena、lion、tiger、deer、giraffe、zebra、donkey、unicorn、cow、buffalo、goat、pig、hog（イノシシ）、elephant、hippo、rhino、tapir、panda（レッサーパンダ）、polar（シロクマ）、skunk、platypus、axolotl、dino、beetle（カブトムシ） | 恐竜は長い首ごと頭にした |
| `fish` | fish、shark、angler（アンコウ） | アンコウは、ちょうちんを頭の骨にした |
| `bird_fly`・`bird_perch` | bird_fly、bee（ハチ）／bird_perch、parrot | 飛ぶ物と、枝にとまる鳥 |
| `car` | truck、racer | 腕と足が車輪 |
| `plane` | plane | 頭の骨がプロペラ |
| `round` | apple、blocks（積み木） | |
| `jelly`・`top` | jelly、top（コマ） | |

- `panda` はレッサーパンダです。ゲームの `panda`（パンダ）に当たるのは `giant_panda` です。
- 65体のうち、スキルの `examples/` にあるのは48体です。形は、2026-12-29 に48体すべてを作り直して比べ、44体が同じ、bear・fish・bird_fly・bird_perch は最大 2 mm の差でした。絵まで作り直して比べたのは cow と fox（同じ）、apple と bird_perch（差は平均で 255 段階の 1 未満）です。
- 残りの17体は `first17/` から、同じ物を作り直せます。`examples/` にも plane、jelly、top がありますが、形の違う別の手本です。
- バクとウーパールーパーは、お辞儀で後ろ足が少し浮きます。
