#!/usr/bin/env bash
# 組み立てたサイトを Chrome で開き、3D が描けたかを確かめて、画面を撮る（CI 用）。使い方: bash site/smoke.sh <サイトのフォルダ> <絵の置き場>
set -euo pipefail
site=$(cd "$1" && pwd); mkdir -p "$2"; shots=$(cd "$2" && pwd)
# 狭い画面は、幅 390 の枠の中に出して撮る（Chrome の窓は 500 より狭くできない）
for q in 'list ./' 'props ./?style=aboxx-props' 'toy items/bear/' 'prop items/zataku-table/'; do
  n=${q%% *}; p=${q#* }
  cat > "$site/_sp_$n.html" <<HTML
<!doctype html><meta charset="utf-8"><style>body{margin:0}iframe{border:0;width:390px;height:844px}</style><iframe src="$p"></iframe><script>
onload = () => setTimeout(() => {                     // はみ出しと、押しにくいボタンを数える
  const d = document.querySelector('iframe').contentDocument, over = d.documentElement.scrollWidth - 390;
  const small = [...d.querySelectorAll('button')].filter(b => b.offsetWidth && (b.offsetHeight < 44 || b.scrollWidth > b.offsetWidth + 1 || b.scrollHeight > b.offsetHeight + 1)).map(b => b.textContent.trim());
  const shelf = [...d.querySelectorAll('.shelf')].find(e => e.offsetWidth), cols = shelf ? getComputedStyle(shelf).gridTemplateColumns.split(' ').length : 0;
  const lost = [...d.querySelectorAll('.chips [aria-pressed=true]')].filter(b => b.offsetWidth && (b.getBoundingClientRect().left < 0 || b.getBoundingClientRect().right > 390)).length;   // 選んだのに画面の外にあるボタン
  document.body.dataset.sp = 'はみ出し' + over + 'px、狭いボタン' + small.length + '個' + small.slice(0, 5).join('/') + '、札' + cols + '列、見えない選択' + lost + '個';
}, 3000);
</script>
HTML
done
# 並ぶ数の切り替え: どの幅でも、押した数だけ並び、はみ出さず、開き直しても残る
cat > "$site/_sp_cols.html" <<'HTML'
<!doctype html><meta charset="utf-8"><style>body{margin:0}iframe{border:0;width:390px;height:844px}</style><iframe></iframe><script>
const f = document.querySelector('iframe'), wait = t => new Promise(r => setTimeout(r, t)), open = p => new Promise(r => { f.onload = r; f.src = p; }), bad = [];
(async () => {
  for (const p of ['./', './botsu/']) {
    await open(p); if (f.contentDocument.querySelector('.cols [aria-pressed=true]')?.dataset.n !== '3') bad.push(p + ' の初め');
    for (const w of [320, 360, 390, 430]) {
      f.style.width = w + 'px';
      for (const n of [2, 3, 4, 5]) {
        const d = f.contentDocument; d.querySelector(`.cols [data-n="${n}"]`).click(); await wait(20);
        const got = getComputedStyle(d.querySelector('.shelf')).gridTemplateColumns.split(' ').length, over = d.documentElement.scrollWidth - w;
        if (got !== n || over > 0) bad.push(`${p} 幅${w} ${n}個→${got}個 はみ出し${over}`);
      }
    }
    await open(p + '?again'); if (f.contentDocument.documentElement.dataset.n !== '5') bad.push(p + ' の開き直し');
    f.contentWindow.localStorage.clear();
  }
  document.body.dataset.sp = bad.length ? bad.join('、') : '並ぶ数よし';
})();
</script>
HTML
# 使う字だけのフォントが、全部の字のフォントと同じ形で、欠けがないか（1 字ずつ描いて比べる）
cat > "$site/_sp_font.html" <<'HTML'
<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@500;700;800&display=swap"><body><script type="module">
const say = s => { document.body.dataset.sp = s; };
try {
  const d = new DOMParser().parseFromString(await (await fetch('./')).text(), 'text/html'), href = d.querySelector('link[href*="text="]').getAttribute('href');
  const t = [...new URL(href).searchParams.get('text')], faces = [...(await (await fetch(href)).text()).matchAll(/font-weight: (\d+)[^}]*?url\(([^)]+)\)/g)];
  for (const [, weight, u] of faces) document.fonts.add(await new FontFace('Sub', `url(${u})`, { weight }).load());
  // 160px で描いて 4 分の 1 に縮めてから比べる（小さく描くと、縁の丸め方の差だけで違って見える。縮めても 18 点ほどの差は残る。字が欠けると数百点になる）
  const make = n => { const c = Object.assign(document.createElement('canvas'), { width: n, height: n }); return c.getContext('2d', { willReadFrequently: true }); }, x = make(256), y = make(64);
  const draw = (f, w, ch) => { x.clearRect(0, 0, 256, 256); x.font = `${w} 160px "${f}", monospace`; x.fillText(ch, 32, 184); y.clearRect(0, 0, 64, 64); y.drawImage(x.canvas, 0, 0, 64, 64); return [x.measureText(ch).width, y.getImageData(0, 0, 64, 64).data]; };
  const bad = [];
  for (const w of [500, 700, 800]) {
    const got = await document.fonts.load(`${w} 40px "M PLUS Rounded 1c"`, t.join('')); if (!got.length) throw new Error('全部の字のフォントが届かない');
    for (const ch of t) { const [a, p] = draw('M PLUS Rounded 1c', w, ch), [b, q] = draw('Sub', w, ch); let ink = 0; for (let i = 3; i < p.length; i += 4) ink += Math.abs(p[i] - q[i]) > 110; if (Math.abs(a - b) > .5 || ink > 40) bad.push([ink, ch, w, a - b]); }
  }
  say(faces.length === 3 && !bad.length ? `字の形よし（${t.length}種類）` : `字の形が違う ${bad.length}: ` + bad.sort((a, b) => b[0] - a[0]).slice(0, 20).map(b => b[1] + b[2] + ':' + b[0]).join(' ') + ' 幅が違う ' + bad.filter(b => Math.abs(b[3]) > .5).length);
  for (const [, ch, w] of bad.slice(0, 16)) document.body.insertAdjacentHTML('beforeend', `<span style="display:inline-block;margin:6px;font:${w} 64px/1 'M PLUS Rounded 1c',monospace">${ch}<i style="font-family:Sub,monospace;font-style:normal;color:#0f766e">${ch}</i></span>`);
} catch (e) { say('確かめられず ' + e.message); }
</script>
HTML
python3 -m http.server 8765 --bind 127.0.0.1 --directory "$site" >/dev/null 2>&1 & srv=$!
trap 'kill $srv; rm -f "$site"/_sp_*.html' EXIT
sleep 1
chrome() { timeout 90 google-chrome --headless=new --no-sandbox --hide-scrollbars --enable-unsafe-swiftshader --force-prefers-reduced-motion --virtual-time-budget=9000 "$@" 2>/dev/null; }
u=http://127.0.0.1:8765
chrome --window-size=1280,860 --screenshot="$shots/一覧_パソコン.png" "$u/"
chrome --window-size=1280,1000 --screenshot="$shots/体のページ_パソコン.png" "$u/items/bear/"
chrome --window-size=1280,860 --screenshot="$shots/一覧_小物_パソコン.png" "$u/?style=aboxx-props"
chrome --window-size=1280,1000 --screenshot="$shots/小物のページ_パソコン.png" "$u/items/zataku-table/"
chrome --window-size=500,844 --screenshot="$shots/一覧_スマホ.png" "$u/_sp_list.html"
for n in 2 3 4 5; do
  sed 's#<iframe src#<script>localStorage.setItem("assets-box:cols",'$n')</script><iframe src#' "$site/_sp_list.html" > "$site/_sp_n$n.html"
  chrome --window-size=500,844 --screenshot="$shots/一覧_スマホ_${n}個.png" "$u/_sp_n$n.html"
done
chrome --window-size=500,844 --screenshot="$shots/体のページ_スマホ.png" "$u/_sp_toy.html"
chrome --window-size=500,844 --screenshot="$shots/小物のページ_スマホ.png" "$u/_sp_prop.html"
# 絞り込み: 「くま」で探すと、くまが残り、全部は残らない
n=$(chrome --dump-dom "$u/?q=%E3%82%AF%E3%83%9E" | grep -o '<li class="card"[^>]*>' | grep -vc hidden || true)
total=$(grep -o '<li class="card"' "$site/index.html" | wc -l)
echo "「クマ」で $n / $total 点"; [ "$n" -ge 1 ] && [ "$n" -lt "$total" ]
# スタイルの切り替え: 小物だけが残る
n=$(chrome --dump-dom "$u/?style=aboxx-props" | grep -o '<li class="card"[^>]*>' | grep -vc hidden || true)
want=$(find "$(dirname "$0")/../aboxx-props" -name meta.json -not -path '*/source/*' | wc -l)
echo "小物だけにすると $n / $want 点"; [ "$n" -eq "$want" ]
for n in list props toy prop; do
  s=$(chrome --window-size=500,844 --dump-dom "$u/_sp_$n.html" | grep -o 'data-sp="[^"]*"' || true)
  echo "幅390の $n: $s"; case $s in *はみ出し0px、狭いボタン0個*見えない選択0個*) ;; *) exit 1 ;; esac
done
s=$(chrome --window-size=500,844 --dump-dom "$u/_sp_cols.html" | grep -o 'data-sp="[^"]*"' || true); echo "並ぶ数の切り替え: $s"; [ "$s" = 'data-sp="並ぶ数よし"' ]
chrome --window-size=900,500 --screenshot="$shots/字の比べ.png" "$u/_sp_font.html"      # 黒が全部の字、緑が使う字だけ
s=$(chrome --dump-dom "$u/_sp_font.html" | grep -o 'data-sp="[^"]*"' || true); echo "フォント: $s"; case $s in *違う*) exit 1 ;; esac      # Google に届かないときは知らせるだけ
# 共有したときの絵と、使う字だけのフォント
test -s "$site/assets/share.jpg"; grep -q 'fonts.googleapis.com[^"]*text=' "$site/index.html"; grep -q 'thumb_s.webp' "$site/index.html"
# ボツのカタログ（ボツがあるときだけ）
if [ -f "$site/botsu/index.html" ]; then
  chrome --window-size=1280,860 --screenshot="$shots/ボツの一覧_パソコン.png" "$u/botsu/"
  b=$(ls -d "$site"/botsu/*/ | head -1); b=$(basename "$b")
  chrome --window-size=1280,1000 --screenshot="$shots/ボツのページ_パソコン.png" "$u/botsu/$b/"
  s=$(chrome --dump-dom "$u/botsu/$b/" | grep -o 'data-state="[a-z]*"' || true); echo "ボツ $b の 3D: $s"; [ "$s" = 'data-state="ready"' ]
fi
for id in bear cpu_robot zataku-table toy-tile-tray stained-lamp; do
  s=$(chrome --dump-dom "$u/items/$id/" | grep -o 'data-state="[a-z]*"' || true)
  echo "$id の 3D: $s"; [ "$s" = 'data-state="ready"' ]
done

# 動きと状態（action.json）のある素材の全部: ボタンが出て、続けて押しても崩れず、終わりまで動く。止める状態では動かず、戻すと動く。ない素材には何も出ない
acts=$(cd "$(dirname "$0")/.." && python3 - <<'P'
import glob, json, os
print(json.dumps({p.split(os.sep)[-2]: json.load(open(p, encoding="utf-8")) for p in glob.glob("*/**/action.json", recursive=True)}, ensure_ascii=False))
P
)
cat > "$site/_sp_act.html" <<HTML
<!doctype html><meta charset="utf-8"><style>body{margin:0}iframe{border:0;width:390px;height:844px}</style><iframe></iframe><script>const ACTS = $acts;</script>
HTML
cat >> "$site/_sp_act.html" <<'HTML'
<script>
const f = document.querySelector('iframe'), wait = t => new Promise(r => setTimeout(r, t)), bad = [];
(async () => {
  for (const [id, a] of [[location.search.slice(1), ACTS[location.search.slice(1)] || {}]]) {
    await new Promise(r => { f.onload = r; f.src = './items/' + id + '/'; });
    // この確認は時計を早回しにするので、画面の描き直しを待つ動きも、同じ時計で進める
    f.contentWindow.requestAnimationFrame = g => f.contentWindow.setTimeout(() => g(f.contentWindow.performance.now()), 50);
    f.contentWindow.cancelAnimationFrame = f.contentWindow.clearTimeout;
    const d = f.contentDocument, until = async t => { for (let i = 0; i < 100 && !t(); i++) await wait(100); return t(); }, ng = t => bad.push(id + ' ' + t);
    if (!await until(() => d.getElementById('stage').dataset.state === 'ready')) { ng('始まらない'); continue; }
    const act = [...d.querySelectorAll('#acts button')].filter(b => !b.hidden), st = [...d.querySelectorAll('#states button')], cap = d.getElementById('cap'), off = b => b.getAttribute('aria-disabled') === 'true';
    if (act.length !== (a.actions || []).length || st.length !== (a.states || []).length) { ng('ボタンの数'); continue; }
    if (a.stage) {                                     // 開封の演出: この確認は「動きを減らす」設定で開くので、押すとすぐ止め絵になる。開け方と景品も替えられる
      const came = () => cap.textContent.endsWith('が出ました'), hit = q => d.querySelector(q);
      act[0].click(); if (!await until(came) || act[0].textContent !== a.actions[0].name) ng('止め絵にならない');
      const first = cap.textContent, prize = [...d.querySelectorAll('#prize button')].slice(1);
      if (prize.length !== a.stage.prizes.length) ng('景品の数');
      const other = prize.find(b => !first.startsWith(b.textContent)); other.click(); if (!await until(() => cap.textContent === other.textContent + 'が出ました')) ng('景品が替わらない');
      for (const b of d.querySelectorAll('#ver button')) { b.click(); if (!await until(() => b.getAttribute('aria-pressed') === 'true')) ng('開け方が替わらない'); }
      if (!cap.textContent.startsWith('左から')) ng('3つ並ばない');
      continue;
    }
    for (const [i, b] of act.entries()) {
      const x = a.actions[i], end = (n = x.name) => b.textContent === n && !off(b), away = x.back ? x.back.name : x.name;    // 行ったままの動き（扉）は、終わるとボタンが「戻す」名前になる
      b.click(); await wait(300);
      if (x.skip ? b.textContent !== 'とばす' : !off(b)) ng(x.name + ' 押しても動かない');
      if (x.skip) { b.click(); await wait(50); if (!end()) ng(x.name + ' 飛ばせない'); b.click(); } else { b.click(); b.click(); }
      if (d.querySelectorAll('#ver button').length > 1) { const to = d.querySelector('#ver [aria-pressed=false]'); to.click(); if (!await until(() => to.getAttribute('aria-pressed') === 'true')) ng('途中の貼り替え'); }
      if (!await until(() => end(away)) || x.done && cap.textContent !== x.done && !d.querySelector('#ver')) ng(x.name + ' 終わらない');
      b.click(); await wait(100); if (!await until(() => end())) ng(x.name + ' 2 回目');
    }
    for (const i of st.length ? [...st.keys(), 0] : []) {
      st[i].click(); if (!await until(() => st[i].getAttribute('aria-pressed') === 'true')) { ng(a.states[i].name + ' 替わらない'); continue; }
      const stop = a.states[i].stop;
      if (act.some(b => off(b) !== !!stop) || stop && cap.textContent !== stop) ng(a.states[i].name + ' ボタンの止まり方');
    }
  }
  document.body.dataset.sp = bad.length ? 'NG ' + bad.join('、') : 'よし';
})();
</script>
HTML
# 1 点ずつ別に開く。3 つずつ同時に
act1() { r=$(chrome --user-data-dir="$(mktemp -d)" --virtual-time-budget=40000 --dump-dom "$u/_sp_act.html?$1" | grep -o 'data-sp="[^"]*"' || true); echo "動きと状態 $1: ${r:-終わらなかった}"; [ "$r" = 'data-sp="よし"' ]; }
export -f act1 chrome; export u
python3 -c 'import json, sys; print("\n".join([*json.loads(sys.argv[1]), "zataku-table"]))' "$acts" | xargs -P 3 -I{} bash -c 'act1 {}'

# まとめて保存（zip）: まとめた物を、別の道具で開いて中身を比べる
z=$(mktemp -d)
node --input-type=module -e '
import { pack, crc32 } from "'"$PWD"'/site/assets/zip.js"; import fs from "fs";
const f = (name, b) => ({ name, size: b.length, crc: crc32(b), blob: new Blob([b]) });
fs.writeFileSync(process.argv[1], Buffer.from(await pack([f("a/台紙.txt", new TextEncoder().encode("忍びの里")), f("a/b/0.bin", new Uint8Array(70000).map((_, i) => i * 7)), f("a/kara", new Uint8Array(0))]).arrayBuffer()));' "$z/t.zip"
python3 - "$z/t.zip" <<'P'
import sys, zipfile
z = zipfile.ZipFile(sys.argv[1])
ok = z.testzip() is None and z.namelist() == ["a/台紙.txt", "a/b/0.bin", "a/kara"] and z.read("a/台紙.txt").decode() == "忍びの里" and z.read("a/b/0.bin") == bytes(i * 7 % 256 for i in range(70000))
print("zip のまとめ方", "よし" if ok else "NG")
sys.exit(not ok)
P

# コピーのボタン: どの種類のページでも、押すと枠の文がそのまま写り、押しやすい大きさで、文字に重ならない
cat > "$site/_sp_copy.html" <<'HTML'
<!doctype html><meta charset="utf-8"><style>body{margin:0}iframe{border:0;width:390px;height:844px}</style><iframe></iframe><script>
const f = document.querySelector('iframe'), wait = t => new Promise(r => setTimeout(r, t)), bad = []; let n = 0;
(async () => {
  for (const p of ['./', './botsu/', './items/bear/', './items/cpu_robot/', './items/zataku-table/', './items/toy-tile-tray/', './gacha/shinobi/', './botsu/shinobi_karakuri/']) {
    await new Promise(r => { f.onload = r; f.src = p; }); await wait(400);
    const w = f.contentWindow, d = w.document; let got;
    Object.defineProperty(w.navigator, 'clipboard', { value: { writeText: async t => { got = t; } } });
    d.querySelectorAll('details').forEach(e => { e.open = true; });
    const all = [...d.querySelectorAll('[data-copy]')]; if (!all.length) bad.push(p + ' ボタンがない');
    for (const b of all) {
      const pre = d.getElementById(b.dataset.copy); b.click(); await wait(50); n++;
      const r = b.getBoundingClientRect(), q = pre.getBoundingClientRect();
      if (got !== pre.textContent || /&(amp|quot|lt|gt);/.test(got) || (b.dataset.copy === 'cli' && got.split('\n').length !== 2) || b.dataset.state !== 'ok' || b.getAttribute('aria-label') !== 'コピーしました' || b.textContent.trim() || r.width < 44 || r.height < 44 || r.right > 390 || r.bottom > q.top + 1) bad.push(p + b.dataset.copy);
    }
  }
  document.body.dataset.sp = bad.length ? 'NG ' + bad.join('、') : 'コピーよし（' + n + 'か所）';
})();
</script>
HTML
s=$(chrome --virtual-time-budget=60000 --dump-dom "$u/_sp_copy.html" | grep -o 'data-sp="[^"]*"' || true); echo "コピー: $s"; case "$s" in *コピーよし*) ;; *) exit 1;; esac
