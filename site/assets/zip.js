// 台紙のページの「まとめて保存」。押したときに GitHub からファイルを取り寄せ、この画面の中で zip にまとめる（サイトに zip は置かない。外のライブラリも使わない）
// 圧縮はしない（中身の PNG と GLB は、もう縮んでいる）。1 つでも取れないか大きさが違えば、zip は渡さない
const T = new Uint32Array(256).map((_, i) => { for (let k = 0; k < 8; k++) i = i & 1 ? 0xedb88320 ^ i >>> 1 : i >>> 1; return i; });
export function crc32(b) { let c = -1; for (let i = 0; i < b.length; i++) c = T[(c ^ b[i]) & 255] ^ c >>> 8; return (c ^ -1) >>> 0; }

// [{name, blob, size, crc}] を、圧縮なしの zip にする。名前は UTF-8
export function pack(files, when = new Date()) {
  const t = when.getHours() << 11 | when.getMinutes() << 5 | when.getSeconds() >> 1, d = when.getFullYear() - 1980 << 9 | when.getMonth() + 1 << 5 | when.getDate();
  const out = [], list = []; let at = 0, len = 0;
  for (const f of files) {
    const n = new TextEncoder().encode(f.name), h = new DataView(new ArrayBuffer(30)), c = new DataView(new ArrayBuffer(46));
    const both = (v, o) => { v.setUint16(o, 20, true); v.setUint16(o + 2, 0x800, true); v.setUint16(o + 6, t, true); v.setUint16(o + 8, d, true); v.setUint32(o + 10, f.crc, true); v.setUint32(o + 14, f.size, true); v.setUint32(o + 18, f.size, true); v.setUint16(o + 22, n.length, true); };
    h.setUint32(0, 0x04034b50, true); both(h, 4);
    c.setUint32(0, 0x02014b50, true); c.setUint16(4, 20, true); both(c, 6); c.setUint32(42, at, true);
    out.push(h, n, f.blob); list.push(c, n);
    at += 30 + n.length + f.size; len += 46 + n.length;
  }
  const e = new DataView(new ArrayBuffer(22));
  e.setUint32(0, 0x06054b50, true); e.setUint16(8, files.length, true); e.setUint16(10, files.length, true); e.setUint32(12, len, true); e.setUint32(16, at, true);
  return new Blob([...out, ...list, e], { type: 'application/zip' });
}

// files は [[取り寄せる場所, 大きさ, zip の中の名前]…]。have には取れた物をためておき、やり直すときに使い回す
export async function gather(base, files, have, signal, tell) {
  const wait = files.filter(f => !have.has(f[0])); let size = files.reduce((a, f) => a + (have.has(f[0]) ? f[1] : 0), 0);
  tell(size);
  const one = async () => {
    for (let f; !signal.aborted && (f = wait.shift());) {
      for (let k = 0; ; k++) {
        try {
          const r = await fetch(base + f[0], { signal }); if (!r.ok) throw new Error(r.status);
          const b = new Uint8Array(await r.arrayBuffer()); if (b.length !== f[1]) throw new Error('大きさが違う');
          have.set(f[0], { size: b.length, crc: crc32(b), blob: new Blob([b]) }); size += b.length; if (!signal.aborted) tell(size); break;
        } catch (e) { if (signal.aborted || k > 1) throw e; await new Promise(r => setTimeout(r, 800 * (k + 1))); }
      }
    }
  };
  await Promise.all([one(), one(), one(), one()]);
  signal.throwIfAborted?.();
  return files.map(f => ({ name: f[2], ...have.get(f[0]) }));
}

const $ = s => document.querySelector(s), src = globalThis.document && $('#zipdata');
if (src) {
  const D = JSON.parse(src.textContent), have = new Map(), box = $('#zip'), say = $('#zipsay'), bar = $('#zipbar'), stop = $('#zipstop'), save = $('#zipsave'), go = [...document.querySelectorAll('[data-zip]')];
  const mb = n => (n / 1048576).toFixed(0);
  let ctl, url, quit;
  const show = state => { box.dataset.state = state; for (const b of go) b.disabled = state === 'work'; bar.hidden = stop.hidden = state !== 'work'; save.hidden = state !== 'done'; };
  const run = async kind => {
    const files = D.files.filter(f => kind === 'all' || !f[3]).map(f => [f[0], f[1], D.name + '/' + f[2]]), all = files.reduce((a, f) => a + f[1], 0);
    ctl = new AbortController(); quit = false; show('work'); bar.max = all; if (url) URL.revokeObjectURL(url);
    try {
      const got = await gather(D.base, files, have, ctl.signal, n => { bar.value = n; say.textContent = `ファイルを集めています。${mb(n)} / ${mb(all)} MB`; });
      const t = new TextEncoder().encode(D.readme);
      const zip = pack([{ name: D.name + '/README.txt', size: t.length, crc: crc32(t), blob: new Blob([t]) }, ...got]);
      save.href = url = URL.createObjectURL(zip); save.download = `${D.name}_${kind}.zip`; have.clear();
      show('done'); say.textContent = `まとまりました（${files.length + 1}個、${mb(zip.size)} MB）。保存が始まらないときは、下のボタンを押してください`;
      save.click();
    } catch {
      ctl.abort();             // 1 つ取れなかったら、残りも止める。取れた分は have に残る
      show(quit ? 'idle' : 'fail');
      say.textContent = quit ? 'やめました。もう一度押すと、続きから集めます' : '取れないファイルがあったので、zipは作っていません。もう一度押すと、続きから集めます';
    }
  };
  for (const b of go) b.onclick = () => run(b.dataset.zip);
  stop.onclick = () => { quit = true; ctl.abort(); };
  show('idle');
}
