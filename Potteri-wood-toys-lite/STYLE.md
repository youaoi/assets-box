# スタイル Potteri-wood-toys-lite

低性能の端末で、描画と動きの負担を軽くするための木のおもちゃです。見た目は [`Potteri-wood-toys`](../Potteri-wood-toys/STYLE.md) と、その[見本シート](../Potteri-wood-toys/skills/potteri-wood-toys/references/style_sheet.md)に合わせ、形と絵だけを軽くしています。骨と動きはなく、動かすときはアプリ側で体全体を動かします。機械の検査の決まりは [`style.json`](style.json)、作り方は [`SKILL.md`](skills/potteri-wood-toys-lite/SKILL.md) にあります。

## 1体のファイル（`toys/<id>/`）

| ファイル | 中身 |
|---|---|
| `<id>.glb` | 形と、通常版の元の色の絵1枚（256px）。1メッシュ・1材質・骨なし |
| `<id>_base.png`・`<id>_zone.png`・`<id>_iro.json` | 通常版の色替え用。塗る場所の地図は R=メイン、G=サブ（アクセント）、B=木地、黒=固定 |
| `<id>_sakka_base.png`・`_sakka_zone.png`・`_sakka_iro.json` | 作家性版の色替え用。GLB は通常版と同じ物を使う |
| `web/` | カタログサイト用の軽い版。上のファイルから自動で作る（`scripts/init_lite.py` が一緒に作る）。手で直さない |

base と zone は、必ず同じ版どうしで組にします。計算式は [`paint.md`](../Potteri-wood-toys/skills/potteri-wood-toys/references/paint.md) と同じです。

## 決まり

- 600 三角形以下、絵は 256px 以下、原点は足元の中心、+Y が上、正面は +Z（GLB）。縁取りはモデルに入れない。
- アクセントは暗い灰茶色（545052）。赤・青・緑・黄のどれをメインにしても境目が分かるように選びました。

## 入っている物

| id | 使い道 |
|---|---|
| `cpu_robot` | CPU（コンピューター）の席に立つロボット。全員がこの1体を共有し、席ごとに色だけ変える。人間のプレイヤーは選べない |
| `cpu_robot_kantan` | 強さ「簡単」。にっこり顔。頭のアンテナの玉が白木、胸の棒が1本 |
| `cpu_robot_futsuu` | 強さ「普通」。落ち着いた顔、胸の棒が2本 |
| `cpu_robot_tsuyoi` | 強さ「強い」。太い眉、額に帯、胸の棒が3本 |
| `cpu_robot_saikyou` | 強さ「最強」。目のない黒い顔と王冠、胸の棒が4本 |

強さの4種類は、形と UV が `cpu_robot` と完全に同じで、絵だけが違います。アプリに読み込む GLB は1つでよく、強さは base と zone の組を差し替えて表します。