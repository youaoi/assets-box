# 設計データの書き方

1カテゴリに JSON を1つ。`kata` で型を選ぶ（`kata.md`）。`sekkei/<カテゴリ>.json`。長さは mm（台紙の左上が 0,0、右下が 180,180）、色は6桁の16進。

## 全体の形

```json
{
 "category": "mijika",
 "hikari": "hiru",
 "daimei": {"gyo": [["身近な動物", 28, 80]], "f": "potta", "haba": 150, "y": 8, "iro": ["fff7dc", "ffd97a", "d2552e", "5a2c1c"]},
 "iro": {"sora": ["6fb4d8", "a9d6e6", "e8f3ea"], "yuka": "9db26a", "yuka_ue": "8fae5c", "fuda": ["5a3a26", "ffffff"], "maru": ["d2552e", "ffffff", "ffffff"]},
 "enkei": [["kumo"], ["mori", {"cols": ["8fb98a", "74a474"], "taka": 22, "hari": false}]],
 "kabe": ["renga", ["c98a6a", "bf7c5c", "d49a78"]],
 "dougu": [{"d": "saku", "x": 0, "z": -3.0, "n": 32}, {"d": "hana", "x": -2.95, "z": -1.45}]
}
```

## 必ず書く項目

| 項目 | 中身 |
|---|---|
| `category` | `Potteri-wood-toys/toys/` の下のフォルダ名。ここにいる体が全部のる |
| `hikari` | 光の組。`hiru` 昼、`yuu` 夕方、`yoru` 夜、`umi` 水の中、`neon` 店の明かり |
| `daimei.gyo` | 題名の行。`[文字, 字の大きさ, 行のまん中の x]`。1行か2行。11体以上のカテゴリは高さを取らないようにする |
| `daimei.iro` | 字の色4つ。`[上, 下, 内のふち, 外のふち]`。外のふちは空より暗く |
| `iro.sora` | 空の色。上から順に3つ |
| `iro.yuka`、`yuka_ue` | いちばん手前の床と、上の段の床 |
| `iro.fuda` | 名前の札。`[地, 字]` |
| `iro.maru` | 「全◯種」の丸。`[地, 字, ふち]`。白い字なら地は暗めに |
| `enkei` | 遠くの絵。奥から順に `[名前, {値}]` |
| `kabe` | 段の正面。`[種類, [色…]]`。種類は `ishi` 丸い石、`renga` れんが、`block` 切り石、`ita` 縦の板、`yoko` 横の板、`maruta` 丸太、`iwa` 岩、`kumo` 雲、`shima` しま、`tsumiki` 積み木、`mizo` 溝、`anp` スピーカー、`saibou` 丸い粒 |
| `dougu` | 小道具。下の表 |

## 書かなくてよい項目

| 項目 | 中身 |
|---|---|
| `daimei.f` | 字の形。`potta` `dela` `reggae` `rock`（`moji.md`） |
| `daimei.y`、`haba`、`okuri`、`aida`、`kana` | 上の余白、行の幅の上限、行送り、字の間、かなの大きさの割合 |
| `daimei.kata` | 字の並び。`hane` 交互に跳ねる（ふつう）、`yama` 山なり、`tani` 谷なり、`massugu` まっすぐ |
| `daimei.futosa`、`naga` | ふちの太さ、下への厚み |
| `tai` | 体ごとの上書き。`{"体のid": {"namae": "短い名前", "yaw": -46, "k": 0.9, "pose": ["joy", 0.2]}}` |
| `dan` | 段の数。書かなければ、10体まで2段、11体から3段 |
| `narabi` | 並びを自分で決めるとき。奥の段から、id の終わりの部分で書く |
| `seed` | 並びの探し直し |
| `fuchi`、`tare`、`fuchi_hikari` | 段の角の形（`maru` `kaku` `kumo`）、角から垂れるしずくの色、角の光の色 |
| `ichimatsu`、`tsuya` | 手前の床の市松の色2つ、床のつや（小さいほど光る） |
| `lamp`、`akarusa` | 明かりの小道具の強さ、全体の明るさ |

**書かない物**: 体の一覧、体の大きさ、「全◯種」の数と場所。どれもプログラムが決める。

## 情景のほかの型

題名の行は `[文字, 大きさの割合]` と書く。場所と大きさは、型が決めた枠いっぱいにプログラムが合わせる。小道具は `"mm": [横, 足もとの縦]` で置く。

どの型でも使える項目:

| 項目 | 中身 |
|---|---|
| `daimei.shitate` | 題名の仕立て。`futo` 縁を2重にした太い字、`hanko` べた塗りに固い影、`usui` 縁1つ |
| `daimei.yose`、`katamuki`、`box` | 行の寄せ（`naka` `hidari` `migi` `zure`）、かたむき（度）、題名の枠を自分で決めるとき `[左, 上, 右, 下]` |
| `fuda` | 名札の形。`maru` 丸い札、`kaku` 角の札、`fuchi` 縁つきの字、`moji` 字だけ |
| `maru_xy`、`maru_r` | 「全◯種」の丸の場所と大きさ。書かなければ、空いた所をさがす |
| `chihei`、`sora_y` | 遠くの絵の地平線の高さ、空の色が終わる高さ |
| `fuchidori`、`katai` | 体のまわりの縁 `[mm, 色]`、固い影 `[mm, 色]`（散らし、看板、輪） |

型ごとの項目:

| 型 | 項目 |
|---|---|
| 主役 | `shujinko` 主役の id の終わり（必ず書く）、`shu` 主役の `[横, 足もと, 幅, 高さ]` |
| 図鑑 | `iro.masu` 枠の色、`iro.waku` 枠のふち、`ookiku` 2つ分の枠に入れる体、`dai_h` 題名の高さ、`maru_dan` 丸を置く段 |
| 二段 | `ue` 上に立つ3体（必ず書く）、`iro.dai` 台座、`iro.obi` 題名の帯 `[地, 線]`、`iro.masu` 一覧の枠、`obi_y` `obi_h` 帯の場所 |
| 散らし | `roll` 体のかたむき（度） |
| 看板 | `migi` 左の帯の幅。題名の行は右から左へ読む |
| 集合写真 | `shashin` 白い紙 `shiro` か額 `gaku`、`tsukue` 写真の外の絵、`iro.tsukue` `iro.dai` `iro.waku` `iro.fuchi` `iro.teepu`、`kageri` 写真の四隅の暗さ、`iro.dan_fuchi` ひな壇のふち、`ue_y` 奥の段の高さ |
| カプセル | `kikai` ガチャの機械にする（true）か丸だけ（false）、`utsuwa` 入れ物（`kapuseru` `saibou`）、`iro.kapu` 入れ物の色、`iro.karada` `karada2` `fuchi` 機械の色、`ushiro` 後ろのカプセルの場所、`mado` 窓の下の端、`tsume` 段のつめ方（小さいほど大きい丸になる）、`oo` 丸の中の体の大きさ |
| 輪 | `kazari` 観覧車 `kanransha` か小枝 `eda`、`wa` 輪の `[横, 縦, 横の半径, 縦の半径]`、`waku` 体の枠、`iro.wa` `iro.kago` `iro.ha`、`zure` 始まりのずれ |
| 道 | `iro.michi` 道の `[面, ふち, 小石]`、`haba` 道の幅、`dan_y` 3段の足もと、`ue_x` 上の段の始まり、`enkin` 手前ほど大きくする割合、`masu_maru` 足もとの丸 |

## 小道具の置き方

`{"d": 名前, "x": 横, "z": 奥行き, "dan": 段, …値}`

- 長さの 1 は 30mm。`x` は左の端が -3、右の端が 3。体は -2.7 から 2.7 に並ぶので、小道具は 2.8 から外、または体より奥に置く
- `dan` 0 がいちばん手前。書かなければ、いちばん奥の段
- `z` は手前の段の体が 0.62、1段奥がそこから -1.55。奥の段の後ろは -2 から -4
- 空中につるす物は、`x` の代わりに `"mm": [横, 縦]` で台紙の上の場所を書く
- どれにも `y`（持ち上げ）、`yaw`（向き）、`roll`（かたむき）、`k`（大きさ）、`hanten`（左右に1つずつ）、`seed`（形のちがい）を足せる

| 名前 | 物 | 値（右は書かないときの値） |
|---|---|---|
| `take` | 竹 | h=5、r=0.085、col=7f9a4a |
| `chochin` | つるした提灯（明かり） | r=0.17、col=ffb347、pw=0.8、himo=3.0、akari=ffba62 |
| `ki_maru` | 丸い葉の木 | h=1.7、r=0.55、ha=6d8a4c、miki=7a5638、mi=なし |
| `ki_hari` | とがった木 | h=2.2、r=0.6、ha=4f7358、miki=7a5638、dan=3 |
| `acacia` | 平たい葉の木 | h=2.3、ha=7f8a3c、miki=6b4a34 |
| `ki_kare` | 枯れ木 | h=2.0、col=5a4a48 |
| `kinoko` | きのこ（akari で光る） | h=0.6、r=0.34、kasa=cb6048、ten=f3eadc、kuki=efe3cf、akari=なし |
| `hana` | 花 | h=0.5、r=0.17、col=e9a24a、shin=7a4a2a、n=7 |
| `kusa` | 草 | h=0.4、n=7、col=7f9a4a、haba=0.3 |
| `iwa` | 岩 | r=0.35、col=8a8a90、hh=0.7 |
| `kessho` | 結晶（akari で光る） | h=0.9、r=0.13、col=8fc4cc、n=5、akari=なし |
| `saku` | 白い柵 | n=7、h=0.8、w=0.17、col=f2eadc、aida=0.23 |
| `tetsusaku` | 鉄の柵 | n=9、h=1.0、col=4a4650、aida=0.2 |
| `kumo` | 雲 | w=1.2、col=fbf6ee |
| `torii` | 鳥居 | h=2.5、w=2.6、col=c2503a、kasa=3f3638 |
| `hitodama` | 人魂（明かり） | r=0.16、col=7fd0e8、pw=1.0 |
| `bohi` | 墓石 | h=0.8、w=0.55、col=9a98a4 |
| `rousoku` | ろうそく（明かり） | h=0.45、r=0.085、col=f1e4cc、hi=ffb347 |
| `hashira` | 石の柱（ore で折れた形） | h=1.8、r=0.2、col=d8b888、ore=false |
| `taimatsu` | たいまつ（明かり） | h=1.1、hi=ff9a3c |
| `supika` | スピーカー | w=0.8、h=1.2、col=3f3a44、kon=2a2630、ac=c4707e |
| `spot` | 照明 | r=0.2、col=3f3a44、hi=ffe0a0、muki=20 |
| `truss` | 舞台の骨組み | w=6.4、col=8a8894 |
| `koppu` | 飲み物のコップ | h=1.1、r=0.32、col=cb6048、col2=f3eadc、suto=f0c040 |
| `bin` | 光る瓶 | h=0.9、r=0.22、col=7fd06a、gara=4a3a5a、pw=0.5 |
| `sango` | サンゴ | h=1.0、col=d8707a、n=5 |
| `kaisou` | 海草 | h=1.6、col=4f8a6a、n=4 |
| `entotsu` | 海の底の煙突（明かり） | h=1.4、col=5c5660、hi=ff8a4a |
| `hata` | 三角の旗の列 | w=5.6、tare=0.45、n=11、cols=cb6048 eab054 7a9a8a f2eadc、k=1.0 |
| `denkyu` | 電球の列（kire で切れた球） | w=5.6、tare=0.4、n=13、cols=ffd27a、pw=1.1、r=0.06、kire= |
| `tento` | しま模様のテント | h=2.2、r=1.0、col=b9524a、col2=efe3cf |
| `tsumiki` | 積み木（kumi で組む） | kumi=…、s=0.42 |
| `wakusei` | 惑星 | r=0.4、col=d8955c、wa=なし |
| `kureta` | 月の穴 | r=0.3、col=8a84a0 |
| `kekkyu` | 赤い粒 | r=0.3、col=cb5a50、kata=20 0 25 |
| `hida` | ひだの柱 | h=1.0、r=0.2、n=4、col=d98a88 |
| `gama` | ガマの穂 | h=1.5、n=4 |
| `hasu` | ハスの葉（hana_ で花） | r=0.4、col=7f9a5a、hana_=なし |
| `subako` | 巣箱 | h=1.7、col=cf8a4a、yane=7a5a44 |
| `neon` | 光る管 | col=ff6a8a、r=0.03、pw=1.2、tomeru=true |
| `neon_maru` | 光る輪 | rx=1.0、ry=1.0、col=ff6a8a、r=0.03、pw=1.2 |
| `hoshi` | 星（akari で光る） | r=0.2、col=eab054、akari=なし |
| `tare` | 垂れるしずく | ws=0.3 0.55 0.2 0.45 0.35、col=8ac45a、aida=0.24、r=0.09、akari=なし |
| `tama` | 玉（shima でしま） | r=0.25、col=cb6048、shima=なし |
| `sekkan` | 段の台 | h=0.8、w=1.5、col=d9b27a、dan=3 |
| `fune` | 小舟 | col=b98a5a |

## 遠くの絵

| 名前 | 物 | 値（右は書かないときの値） |
|---|---|---|
| `hosha` | 放射のすじ | x=90、y=90、col=ffffff、al=0.3、n=20 |
| `ami` | 点の網（x y から r までで消える） | col=000000、al=0.2、ch=3.2、x=180、y=180、r=170 |
| `masume` | 方眼 | col=7aa0b0、al=0.35、ch=6 |
| `naname` | ななめのしま | col=ffffff、al=0.25、ch=16 |
| `ichimatsu` | 市松 | col=ffffff、al=0.25、ch=15 |
| `tobichiri` | 小さな星や丸や線 | cols、kinds（hoshi maru wa sen）、n=40、r=1.2 3.2 |
| `obi` | 四角い帯 | x0=0、x1=60、y0=-3、y1=183、col |
| `shimi` | 紙や地面のむら | col=000000、al=0.12、cell=300 |
| `hoshi` | 星空 | n=90、col=fff4d0、r=0.12 0.34、y1=なし |
| `maru` | 月か太陽 | x=90、y=42、r=34、col=ffe9ac、col2=f3cb74、hikari_=0.3、mura=0.55 |
| `yama` | 山なみ（togari で岩山） | cols=2b3a72 1f2b58、taka=20、togari=0 |
| `mori` | 森（hari=false で丸い木） | cols=6f8a78 56735f、taka=34、hari=true |
| `machi` | 夜の街 | cols=3a3560 2a2650、mado=ffd27a、taka=40、w=9 17 |
| `kosen` | 光のすじ | x=90、y=-30、col=bfe6f0、al=0.22、n=9、hiro=0.9 |
| `awa` | あわ | n=40、col=d8f2f6、r=0.6 2.6、al=0.5 |
| `suji` | 集まるすじ | x=90、y=60、a=e8b85a、al=0.5、n=32 |
| `mizutama` | 水玉 | col=ffffff、al=0.35、ch=11、r=1.7 |
| `tate` | 縦じま | col=ffffff、al=0.2、ch=12 |
| `kumo` | 雲 | ps=…、col=ffffff、al=0.8 |
| `suyari` | 横にたなびくかすみ | ps=…、col=c4cdf0、al=0.5 |
| `niji` | 虹 | x=90、y=なし、r=80、cols=cb6048 e8a04a efcf6a 8fae7a 7a9ab8、h=5.4、al=0.75 |
| `pyramid` | ピラミッド | ps=…、cols=d9a868 c48f54 |
| `kanransha` | 観覧車 | x=138、y=62、r=34、col=4a3f66、n=10、gon=b9524a c9954a 6a8a8a |
| `wakusei` | 惑星 | x=150、y=60、r=15、col=c87a5a、wa=なし、col2=a8604a |
| `saibou` | 丸い粒の集まり | n=26、col=e8a09a、col2=c9706c、r=5 12、al=0.55 |
| `kiri` | 地平線のもや | col=ffffff、al=0.5、h=36 |
| `kurage` | 暗い影 | x=90、y=44、rx=62、ry=34、col=0f2c4a、al=0.35、boke=8 |
| `ha` | 上から垂れる葉 | cols=55713f 6d8a4c、n=34、taka=26 |
