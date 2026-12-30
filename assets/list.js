// 一覧の絞り込み。札は HTML に全部入っていて、ここでは見せる・隠すだけ。条件は URL に残す（戻っても同じ所から見られる）
const $ = s => document.querySelector(s), all = s => [...document.querySelectorAll(s)];
// ひらがなとカタカナ、大文字と小文字、全角と半角を区別しない
const norm = s => s.normalize('NFKC').toLowerCase().replace(/[ァ-ヶ]/g, c => String.fromCharCode(c.charCodeAt(0) - 96)).replace(/\s+/g, ' ').trim();
const kinds = all('.kind'), tabs = all('.tabs button'), rows = all('.chips[data-for]'), q = $('#q'), found = $('#found');
const cards = all('main .card').map(el => ({
  el, style: el.closest('.kind').dataset.style, theme: el.closest('section').dataset.theme, key: norm([el.querySelector('span').firstChild.data, el.dataset.id, el.dataset.key].join(' ')),
}));
let style = '', theme = '';
const row = () => rows.find(r => r.dataset.for === style);

function apply(save = true) {
  const w = norm(q.value).split(' ').filter(Boolean);
  let n = 0;
  for (const c of cards) {
    const hit = (style ? c.style === style : c.style !== 'gacha') && (!theme || c.theme === theme) && w.every(x => c.key.includes(x));
    c.el.hidden = !hit; n += hit;
  }
  for (const s of [...all('main section'), ...kinds]) s.hidden = !s.querySelector('.card:not([hidden])');
  for (const b of tabs) b.setAttribute('aria-pressed', b.dataset.style === style);
  for (const r of rows) r.hidden = r !== row();
  for (const b of row()?.children || []) b.setAttribute('aria-pressed', b.dataset.theme === theme);
  found.hidden = !w.length;
  found.textContent = n ? `${n}点見つかりました` : `「${q.value.trim()}」に合う素材はありません。別の言葉か、上の「すべて」で探してください`;
  if (!save) return;
  const u = new URL(location.href);
  for (const [k, v] of [['style', style], ['theme', theme], ['q', q.value.trim()]]) v ? u.searchParams.set(k, v) : u.searchParams.delete(k);
  history.replaceState(null, '', u);
}
function read() {
  const p = new URLSearchParams(location.search);
  q.value = p.get('q') || '';
  style = tabs.some(b => b.dataset.style === p.get('style')) ? p.get('style') : '';
  theme = [...row()?.children || []].some(b => b.dataset.theme === p.get('theme')) ? p.get('theme') : '';
  apply(false);
  show();
}
// 横に流れる列の中で、選んだボタンを見える所へ寄せる（ページの縦の位置は動かさない）
function show() {
  for (const b of all('.chips:not([hidden]) [aria-pressed=true]')) {
    const r = b.parentElement, a = b.getBoundingClientRect(), o = r.getBoundingClientRect();
    r.scrollLeft += a.left + a.width / 2 - o.left - o.width / 2;
  }
}
// 並ぶ数。選んだ数は端末に残す。切り替えても、画面の真ん中で見ていた体の高さは動かさない
const root = document.documentElement, imgs = all('main .card img');
let num = +root.dataset.n || 3, kept;
function mark() {
  for (const b of all('.cols button')) b.setAttribute('aria-pressed', +b.dataset.n === num);
  for (const i of imgs) if (!i.naturalWidth || num < 4) i.sizes = `(max-width: 560px) ${Math.round(96 / num)}vw, ${{ 2: 340, 3: 220, 4: 160, 5: 120 }[num]}px`;   // もう届いた絵は、小さくするためだけに取り直さない
}
function line(n) {
  const bar = $('.find').getBoundingClientRect(), y = el => { const r = el.getBoundingClientRect(); return r.top + r.width / 2; };
  let el = null;
  if (bar.top <= 0 && scrollY > 0) {
    const mid = (bar.bottom + innerHeight) / 2, far = c => Math.abs(y(c) - mid);
    el = kept && Math.abs(kept.y - scrollY) < 2 && !kept.el.hidden ? kept.el : cards.filter(c => !c.el.hidden).map(c => c.el).reduce((a, c) => a && far(a) <= far(c) ? a : c, null);
  }
  const was = el && y(el);
  root.dataset.n = num = n;
  mark();
  if (el) scrollBy({ top: y(el) - was, behavior: 'instant' });
  kept = el && { el, y: scrollY };
  try { localStorage.setItem('assets-box:cols', n); } catch { /* 保存できない環境では、この画面の間だけ効く */ }
}
mark();
q.addEventListener('input', () => apply());
$('.find').addEventListener('click', e => {
  const b = e.target.closest('button');
  if (!b) return;
  if (b.dataset.n) return line(+b.dataset.n);
  if (b.dataset.style === undefined) theme = b.dataset.theme;
  else if (b.dataset.style !== style) { style = b.dataset.style; theme = ''; }
  apply();
  show();
  // 絞り込んだら、結果の先頭から見せる
  const top = $('main').getBoundingClientRect().top + scrollY - $('.find').offsetHeight;
  if (scrollY > top) scrollTo(0, top);
});
addEventListener('pageshow', read);
read();
