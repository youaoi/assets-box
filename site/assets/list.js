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
    const hit = (!style || c.style === style) && (!theme || c.theme === theme) && w.every(x => c.key.includes(x));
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
q.addEventListener('input', () => apply());
$('.find').addEventListener('click', e => {
  const b = e.target.closest('button');
  if (!b) return;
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
