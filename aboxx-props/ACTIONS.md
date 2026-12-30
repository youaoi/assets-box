# 動きと状態の設定（action.json）

動きや状態のある家具・小物は、素材のフォルダに `action.json` を 1 つ置きます。カタログサイトは、それを読んで、その素材のページにボタンを出します。ファイルがなければ何も出ません。サイトのコードは直さなくて済みます。

## 例

ガチャの台（`gacha-block/action.json`）:

```json
{
  "actions": [
    {"name": "まわす", "clips": [{"name": "turn", "at": 0}, {"name": "roll", "at": 0.8}], "show": ["capsule"], "done": "カプセルが出ました"}
  ],
  "states": [
    {"name": "ふつう"},
    {"name": "売り切れ", "hide": ["Capsules"], "show": ["fuda"], "stop": "売り切れなので、まわせません"}
  ],
  "attach": {
    "capsule": {"id": "gacha-capsule", "to": "CapsuleSlot", "skins": ["gacha-capsule-aka", "gacha-capsule-ao"]},
    "fuda": {"id": "gacha-sold-out", "to": "Daishi", "at": [0, 0, 0.008], "tilt": 5.5}
  },
  "picture": {"part": "Daishi", "from": "gacha-daishi", "first": "shinkai"},
  "clear": ["Glass"],
  "view": [-24, 10],
  "front": [0, 7]
}
```

看板（動きが 1 つだけ。途中で押すと、止め絵へ飛ぶ）:

```json
{"actions": [{"name": "お祝い", "clips": [{"name": "celebrate", "at": 0}], "skip": true}]}
```

扉（押すと開き、もう一度押すと閉まる。額と鏡も並ぶ素材なので、動く間は扉に寄る）:

```json
{
  "actions": [
    {"name": "開ける", "clips": [{"name": "open", "at": 0}], "done": "もう一度押すと閉まります", "back": {"name": "閉める", "clips": [{"name": "close", "at": 0}]}, "focus": ["Casing", "Leaf"]}
  ],
  "view": [-24, 9]
}
```

灯り（動きはなく、状態だけ）:

```json
{"states": [{"name": "ついている"}, {"name": "消えている", "glow": 0}]}
```

## 書ける物

どれも省けます。ただし `actions` か `states` のどちらかは要ります。

| 名前 | 中身 |
|---|---|
| `actions` | 押すと動くボタン。3 つまで |
| `actions[].name` | ボタンの名前。8 字まで |
| `actions[].clips` | 再生する動き。`name` は glb の中の動きの名前、`at` は始まる秒。重ねて流せる |
| `actions[].show` | 動かしている間と、終わったあとに見せる、付ける物の名前 |
| `actions[].done` | 終わったときに出す短い文 |
| `actions[].skip` | `true` なら、動いている途中でもう一度押すと、最後の姿へ飛ぶ。書かなければ、途中で押しても何も起きない |
| `actions[].back` | 戻す動き。`name`・`clips`・`done` を書く。終わるとボタンがこの名前に替わり、次に押すと戻す動きが流れて、初めの姿に戻る。`skip`・`show` とは一緒に書けない |
| `actions[].focus` | 動かす間に寄って見せる部品の名前。離して並べた素材（`style.json` の `web_parts.at`）で、動く所が小さいときに書く。戻す動きがあれば、戻すまで寄ったままにする |
| `states` | 切り替えの選択肢。2 つ以上。初めの 1 つが、開いたときの姿 |
| `states[].hide` | 隠す部品の名前（glb の中の名前） |
| `states[].show` | 見せる、付ける物の名前 |
| `states[].glow` | 光る絵の強さ。0〜1 |
| `states[].stop` | この状態の間はボタンを押せなくする。その理由の文 |
| `attach` | 一緒に付ける別の素材。初めは隠れている。`id` は素材名、`to` は付ける先の部品か置き場、`at` は置き場からのずれ（m）、`tilt` は正面から見た傾き（度）、`skins` は動かすたびに順に替える色 |
| `picture` | 絵を差し替える面。`part` は部品の名前、`from` は絵のフォルダ（今は `gacha-daishi` だけ）、`first` は初めに貼る絵 |
| `clear` | 透明の板として描く部品 |
| `stage` | カプセルを開ける演出（`gacha-open-*`）だけに使う。`kinds` は見比べる演出の素材名、`capsule` はカプセルの素材名、`prizes` は景品のおもちゃ、`poses` は順に使うしぐさ。時刻と色は、同じフォルダの `<素材名>_timing.json` から読む。サイトは `site/assets/stage.js` で流す |
| `view` | 開いたときの向き（横・縦の度） |
| `front` | 動かすときに向き直る向き。正面から見る前提の動きにだけ書く |

動きは最後のコマで止まります。もう一度押すと、最初から流れます（`back` があれば、戻す動きが流れます）。

## 動きを入れる glb の決まり

- 動きの種類は、位置・回転・拡大の 3 つ。つなぎ方は `LINEAR` か `STEP`。
- 部品は親子にしてよい。
- **置いたままの姿が、開いたときに見える姿**になる。終わりが止め絵の動きは、置いたままの姿を止め絵にし、最後のコマもそれにそろえる。
- 置いたままの姿の拡大に 0 を使わない。初めに見せない物は、動きの最初のコマで拡大を 0 にする。
- 戻す動きは、行く動きの最後の姿から始め、置いたままの姿で終える。
- 動きを入れてよい素材と名前は、`style.json` の `animations_only_for` に書く。

## 直したあと

`action.json` を足したり直したりしたら、`python3 tools/refresh_meta.py <素材名>` で `web/` と `meta.json` のファイルの一覧を直し、同じコミットに入れます。無い動き・部品・素材の名前、決まりにない項目は、`tools/check_asset.py` が見つけます。
