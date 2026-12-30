// ガチャの開封の演出（gacha-open-*）を、カプセルと景品を付けて流す。item.js が、action.json に stage がある素材のときだけ読む
// 描く順: 暗幕 → 奥の光の板（奥から順に、重なりを調べずに塗る） → カプセルと景品 → 手前のきらめき。時刻と色は <素材名>_timing.json のまま
const FLAT_V = `attribute vec3 p;attribute vec2 uv;uniform mat4 M;varying vec2 u;void main(){u=uv;gl_Position=M*vec4(p,1.);}`;
const FLAT_F = `precision mediump float;varying vec2 u;uniform sampler2D albedo;void main(){gl_FragColor=vec4(texture2D(albedo,u).rgb,1.);}`;
const TOY_V = `attribute vec3 p,n;attribute vec2 uv;uniform mat4 M,W;uniform float grow;varying vec2 u;varying vec3 v,w,c;void main(){u=uv;vec4 q=W*vec4(p+n*grow,1.);w=q.xyz;v=mat3(W[0].xyz,W[1].xyz,W[2].xyz)*n;gl_Position=M*q;c=gl_Position.xyw;}`;
// mode 0 もとの色と光の色を境目（wipe）で分ける、1 影、2 ふち
const TOY_F = `#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
varying vec2 u;varying vec3 v,w,c;uniform sampler2D base,zone;uniform vec3 cMain,cSub,cWood,cFixed,eye,one,rim,wipe;uniform vec2 span;uniform float scale,mode,floorY;
void main(){vec3 n=normalize(gl_FrontFacing?v:-v);
if(mode>1.5){gl_FragColor=vec4(one,1.);return;}
if(mode>.5){if(w.y<floorY)discard;gl_FragColor=vec4(dot(n,eye)<.52?rim:one,1.);return;}
vec2 s=c.xy/c.z*span;if(dot(s,wipe.xy)<wipe.z){gl_FragColor=vec4(one,1.);return;}
vec3 z=texture2D(zone,u).rgb,a=clamp(texture2D(base,u).rgb*scale*(z.r*cMain+z.g*cSub+z.b*cWood+max(0.,1.-z.r-z.g-z.b)*cFixed),0.,1.);
vec3 k=mix(a/12.92,pow((a+.055)/1.055,vec3(2.4)),step(.04045,a));
k*=.72+.42*max(0.,dot(n,normalize(vec3(-.45,1.,.9))));
gl_FragColor=vec4(pow(clamp(k,0.,1.),vec3(1./2.2)),1.);}`;

export async function run({ D, ACT, cv, cap, stage, calm, fetchGlb, bones, pose, mul, compose, program, PVS, PFS, colorsOf }) {
  const $ = s => document.querySelector(s), all = s => [...document.querySelectorAll(s)], A = ACT.stage, act = ACT.actions[0], btn = $('#acts button');
  const rgb = h => [0, 2, 4].map(i => parseInt(h.substr(i, 2), 16) / 255), hold = x => new Float32Array(x), say = t => { cap.textContent = t; };
  const kinds = A.kinds, caps = Object.keys(A.capsule.albedo), prizes = A.prizes, lock = on => all('.play button, #acts button').forEach(b => { b.disabled = on; });
  let gl, flat, toy, shell, buf, tex, view = +(kinds.findIndex(k => k.first)), pick = -1, now = 0, next = 0, times = 0, t0 = 0, sec = 0, on = false, raf = 0;

  // ---- 読む ----
  const image = src => new Promise((ok, ng) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ng(new Error(src)); i.src = src; }), pics = {}, pic = u => pics[u] ||= image(u);
  function light(k, m) {                                            // 板を、奥・器の中・手前に分ける。奥は、奥から順に並べ直す
    k.m = m; k.P = hold(m.pos.length); k.N = hold(m.pos.length); k.slot = Object.fromEntries(m.nodes.map((n, i) => [n.name, i]));
    pose(m, null, 0, k.P, k.N);
    const F = eye, z = i => (k.P[i * 3 + 1] * F[1] + k.P[i * 3 + 2] * F[2]), g = { back: [], inner: [], front: [] };
    for (let i = 0; i < m.idx.length; i += 3) {
      const v = [m.idx[i], m.idx[i + 1], m.idx[i + 2]], n = m.nodes[m.joints[m.ji[v[0] * 4]]].name;
      g[n === 'Glow' ? 'inner' : n.startsWith('Star') ? 'front' : 'back'].push([(z(v[0]) + z(v[1]) + z(v[2])) / 3, v]);
    }
    g.back.sort((a, b) => a[0] - b[0]);
    k.part = {}; const idx = [];
    for (const n in g) { k.part[n] = [idx.length, g[n].length * 3]; g[n].forEach(x => idx.push(...x[1])); }
    k.idx = new Uint16Array(idx);
  }
  async function prize(x) {                                         // 大きさと向きは、立ち姿の外形から決める
    if (x.m) return x;
    const [m] = await Promise.all([fetchGlb(x.model), pic(x.base), pic(x.zone)]), R = A.timing[kinds[0].id].prize;
    x.P = hold(m.pos.length); x.N = hold(m.pos.length);
    const b = pose(m, m.clips.stand, 0, x.P, x.N), w = b[3] - b[0], h = b[4] - b[1], d = b[5] - b[2], y = d > R.turn_if_depth_over * w ? R.turn * Math.PI / 180 : 0, c = Math.cos(y), s = Math.sin(y);
    x.k = Math.min(R.max_height / h, R.max_width / (w * c + d * s), Math.sqrt(R.max_box / (h * (w * c + d * s))), R.max_depth / (d * c + w * s));
    x.fit = mul(compose([0, 0, 0], [0, Math.sin(y / 2), 0, Math.cos(y / 2)], [x.k, x.k, x.k]), compose([-(b[0] + b[3]) / 2, 0, -(b[2] + b[5]) / 2], [0, 0, 0, 1], [1, 1, 1]), hold(16));
    const sum = {}, key = i => [0, 1, 2].map(q => m.pos[i + q].toFixed(4)).join();                    // ふちのための、つながった法線
    for (let i = 0; i < m.pos.length; i += 3) { const a = sum[key(i)] ||= [0, 0, 0]; for (let q = 0; q < 3; q++) a[q] += m.nor[i + q]; }
    const nor = hold(m.nor.length); for (let i = 0; i < m.pos.length; i += 3) { const a = sum[key(i)], l = Math.hypot(...a) || 1; for (let q = 0; q < 3; q++) nor[i + q] = a[q] / l; }
    x.hull = { ...m, nor }; x.H = hold(m.pos.length); x.Q = hold(m.pos.length); x.m = m;
    return x;
  }

  // ---- 描く ----
  const cam = A.timing[kinds[0].id].camera, e = cam.look_down * Math.PI / 180, eye = [0, Math.sin(e), Math.cos(e)], back = [];
  const fit = r => Math.min(1, r * 2 / 1.7);                         // 横長なら、縦の画角は決まったまま。3 つ並べて縦長になる枠だけ、景品の幅が入るまで引く
  const camera = r => {
    const f = fit(r) / Math.tan(cam.fov * Math.PI / 360), a = 1, b = 30, d = cam.distance, U = [0, eye[2], -eye[1]];
    const V = [1, U[0], eye[0], 0, 0, U[1], eye[1], 0, 0, U[2], eye[2], 0, 0, 0, -d, 1], Pj = [f / r, 0, 0, 0, 0, f, 0, 0, 0, 0, (b + a) / (a - b), -1, 0, 0, 2 * a * b / (a - b), 0];
    return mul(Pj, V, hold(16));
  };
  function setup() {
    gl = cv.getContext('webgl', { antialias: true, alpha: true, premultipliedAlpha: true });
    if (!gl) throw new Error('webgl');
    [flat, toy, shell] = [[FLAT_V, FLAT_F], [TOY_V, TOY_F], [PVS, PFS]].map(x => program(...x, gl)); tex = {}; buf = {};
    for (const b of ['p', 'n', 'uv', 'i']) buf[b] = gl.createBuffer();
    gl.enable(gl.SCISSOR_TEST);
  }
  const use = (u, unit, loc) => {
    gl.activeTexture(gl.TEXTURE0 + unit);
    if (!tex[u]) {
      gl.bindTexture(gl.TEXTURE_2D, tex[u] = gl.createTexture()); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, u in got ? got[u] : null); gl.generateMipmap(gl.TEXTURE_2D);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, u.includes('gacha-open') ? gl.NEAREST : gl.LINEAR_MIPMAP_LINEAR);
      for (const w of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, w, gl.CLAMP_TO_EDGE);
    }
    gl.bindTexture(gl.TEXTURE_2D, tex[u]); gl.uniform1i(loc, unit);
  };
  const got = {}, ready = async list => { await Promise.all(list.map(async u => { got[u] = await pic(u); })); };
  const feed = (pr, o) => {
    for (const [k, s] of [['p', 3], ['n', 3], ['uv', 2]]) if (k in pr.loc) { gl.bindBuffer(gl.ARRAY_BUFFER, buf[k]); gl.bufferData(gl.ARRAY_BUFFER, o[k], gl.DYNAMIC_DRAW); gl.enableVertexAttribArray(pr.loc[k]); gl.vertexAttribPointer(pr.loc[k], s, gl.FLOAT, false, 0, 0); }
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, buf.i); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, o.i, gl.DYNAMIC_DRAW);
  };
  const off = pr => { for (const k of ['p', 'n', 'uv']) if (k in pr.loc) gl.disableVertexAttribArray(pr.loc[k]); };
  const along = (rows, t) => { let i = 0; while (i < rows.length - 1 && rows[i + 1][0] <= t) i++; if (i === rows.length - 1 || t <= rows[0][0]) return rows[i][1]; const [a, b] = [rows[i], rows[i + 1]]; return a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0]); };
  function one(k, x, y, w, h, t) {
    const T = A.timing[k.id], O = T.open, side = times % 2 ? '_b' : '', live = t < O.length, name = (live ? 'open' : 'idle') + side, at = live ? t : (t - O.length) % T.idle.length, clip = k.m.clips[name], W = bones(k.m, clip, at), M = camera(w / h), color = caps[times % caps.length], L = O.look, R = T.prize;
    gl.viewport(x, y, w, h); gl.scissor(x, y, w, h);
    const a = along(O.curtain, t), c = rgb(T.curtain_color); gl.clearColor(c[0] * a, c[1] * a, c[2] * a, a); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    pose(k.m, clip, at, k.P, k.N);
    const plates = n => { gl.useProgram(flat.p); feed(flat, { p: k.P, uv: k.m.uv, i: k.idx }); gl.uniformMatrix4fv(flat.loc.M, false, M); use(k.albedo[T.disc_of_capsule[color]], 0, flat.loc.albedo); gl.drawElements(gl.TRIANGLES, k.part[n][1], gl.UNSIGNED_SHORT, k.part[n][0] * 2); off(flat); };
    gl.disable(gl.DEPTH_TEST); plates('back'); gl.enable(gl.DEPTH_TEST);
    // カプセル
    const s = A.capsule, l = shell.loc; gl.useProgram(shell.p); gl.uniformMatrix4fv(l.M, false, M); gl.uniform3fv(l.eye, eye); gl.uniform1f(l.hasN, 0); gl.uniform1f(l.hasE, 0); gl.uniform1f(l.glass, 0);
    use(s.albedo[color], 0, l.albedo); use(s.arm, 1, l.arm); for (const q of ['normal', 'emission']) if (l[q]) gl.uniform1i(l[q], 0);
    for (const [half, slot] of [[s.lower, 'LowerSlot'], [s.upper, 'UpperSlot']]) {
      const B = W[k.slot[slot]], p = hold(half.p.length), n = hold(p.length); if (Math.hypot(B[0], B[1], B[2]) < 1) continue;
      for (let i = 0; i < p.length; i += 3) for (let r = 0; r < 3; r++) { p[i + r] = B[r] * half.p[i] + B[4 + r] * half.p[i + 1] + B[8 + r] * half.p[i + 2] + B[12 + r]; n[i + r] = B[r] * half.n[i] + B[4 + r] * half.n[i + 1] + B[8 + r] * half.n[i + 2]; }
      feed(shell, { p, n, uv: half.uv, i: half.i }); gl.drawElements(gl.TRIANGLES, half.i.length, gl.UNSIGNED_SHORT, 0);
    }
    off(shell); if (live && t < L.light[0] + .5) plates('inner');
    // 景品
    const g = prizes[now], S = W[k.slot.PrizeSlot], size = Math.hypot(S[0], S[1], S[2]);
    if (size > .02) {
      const j = t - L.joy, c = g.m.clips[A.poses[times % A.poses.length]], act_ = j > 0 && j < c.len, dark = L.shadow && t < L.shadow[1], q = toy.loc, V = mul(S, g.fit, hold(16)); pose(g.m, act_ ? c : g.m.clips.stand, act_ ? j : 0, g.P, g.N);
      const swell = 1 + 1.5 * (1 - Math.max(0, Math.min(1, (t - L.light[0]) / (L.wipe[1] + .1 - L.light[0]))));
      gl.useProgram(toy.p); gl.uniformMatrix4fv(q.M, false, M); gl.uniformMatrix4fv(q.W, false, V); gl.uniform3fv(q.eye, eye); gl.uniform2f(q.span, w / h / fit(w / h), 1 / fit(w / h));
      if (!dark) { pose(g.hull, act_ ? c : g.m.clips.stand, act_ ? j : 0, g.H, g.Q); feed(toy, { p: g.H, n: g.Q, uv: g.m.uv, i: g.m.idx }); gl.uniform1f(q.mode, 2); gl.uniform1f(q.grow, R.outline * swell / g.k); gl.uniform3fv(q.one, rgb(R.outline_color)); gl.enable(gl.CULL_FACE); gl.cullFace(gl.FRONT); gl.drawElements(gl.TRIANGLES, g.m.idx.length, gl.UNSIGNED_SHORT, 0); gl.disable(gl.CULL_FACE); }
      feed(toy, { p: g.P, n: g.N, uv: g.m.uv, i: g.m.idx }); gl.uniform1f(q.grow, 0); gl.uniform1f(q.mode, +dark); gl.uniform1f(q.floorY, R.shadow_floor_y); gl.uniform3fv(q.one, rgb(dark ? R.shadow_color : R.light_color)); gl.uniform3fv(q.rim, rgb(R.shadow_rim));
      gl.uniform3fv(q.wipe, [...R.wipe_dir, t < L.wipe[0] ? 9 : t > L.wipe[1] ? -9 : along([[L.wipe[0], R.wipe_from], [L.wipe[1], R.wipe_to]], t)]);
      use(g.base, 0, q.base); use(g.zone, 1, q.zone); gl.uniform1f(q.scale, g.colors.scale); for (const [n, v] of Object.entries(colorsOf(g.colors))) gl.uniform3fv(q[n], v);
      gl.drawElements(gl.TRIANGLES, g.m.idx.length, gl.UNSIGNED_SHORT, 0); off(toy);
    }
    gl.disable(gl.DEPTH_TEST); plates('front');
  }
  function draw() {
    const r = Math.min(devicePixelRatio || 1, 2), w = Math.round(cv.clientWidth * r), h = Math.round(cv.clientHeight * r);
    if (!gl || !w || !h) return;
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
    const list = view < kinds.length ? [kinds[view]] : kinds, n = list.length, gap = n > 1 ? Math.round(3 * r) : 0;
    gl.scissor(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    list.forEach((k, i) => { const a = Math.round((w + gap) * i / n), b = Math.round((w + gap) * (i + 1) / n) - gap; one(k, a, 0, b - a, h, sec); });
  }

  // ---- 流す ----
  const LONG = A.timing[kinds[0].id].open.length, press = (sel, f) => all(sel + ' button').forEach(b => b.setAttribute('aria-pressed', f(b)));
  const names = () => view < kinds.length ? '' : `左から ${kinds.map(k => k.name).join('、')}`;
  const HINT = '押すと、カプセルが開きます', came = () => prizes[now].title + 'が出ました';     // 名前は、景品の色が付くまで伏せておく
  const want = () => { const list = prizes.map((_, i) => i).filter(i => i !== now); return pick >= 0 ? pick : list[(times * 5 + 2) % list.length]; };
  const fetchPrize = async i => { const x = await prize(prizes[i]); await ready([x.base, x.zone]); return i; };
  const label = () => { btn.textContent = on ? 'とばす' : act.name; };
  function end() { on = false; sec = LONG; label(); say(names() || came()); next = want(); fetchPrize(next).catch(() => {}); loop(); }
  function loop() {
    cancelAnimationFrame(raf); t0 = 0;
    const from = sec, step = t => {
      t0 ||= t; sec = from + (t - t0) / 1000;
      if (on && sec >= LONG) { end(); return; }
      draw();
      if (on || !calm && sec < LONG + A.timing[kinds[0].id].idle.length * 2) raf = requestAnimationFrame(step);          // 止め絵のきらめきは、しばらくしたら止める
    };
    if (calm && !on) draw(); else raf = requestAnimationFrame(step);
  }
  function go() {
    if (on) { end(); return; }
    if (prizes[next].m && prizes[next].zone in got) now = next;     // まだ届いていなければ、同じ景品のまま
    times++; press('#prize', b => +b.dataset.i === pick); say(names() || 'カプセルが開きます');
    if (calm) { end(); return; }
    on = true; sec = 0; label(); loop();
  }
  lock(true);
  try {
    const [cm, ...ms] = await Promise.all([fetchGlb(A.capsule.model), ...kinds.map(k => fetchGlb(k.model))]);
    ms.forEach((m, i) => light(kinds[i], m));
    // ふたは、上の半分（合わせ目の面は、下向きの物）。原点は、奥のふちの蝶番
    const cut = up => { const i = []; for (let q = 0; q < cm.idx.length; q += 3) { const v = [0, 1, 2].map(r => cm.idx[q + r]); const y = v.reduce((n, r) => n + cm.pos[r * 3 + 1], 0); if ((Math.abs(y) < 3e-6 ? cm.nor[v[0] * 3 + 1] < 0 : y > 0) === up) i.push(...v); } const p = cm.pos.slice(); if (up) for (let q = 2; q < p.length; q += 3) p[q] += .036; return { p, n: cm.nor, uv: cm.uv, i: new Uint16Array(i) }; };
    A.capsule.lower = cut(false); A.capsule.upper = cut(true);
    setup();
    await Promise.all([ready([A.capsule.arm, ...Object.values(A.capsule.albedo), ...kinds.flatMap(k => Object.values(k.albedo))]), fetchPrize(now)]);
  } catch (e) {
    say(e.message === 'webgl' || e.message === 'shader' ? 'この端末では3Dを表示できないので、絵を出しています' : '3Dを読み込めませんでした。ページを開き直してください');
    stage.dataset.state = 'error'; return;
  }
  btn.onclick = go; cv.onclick = go;
  cv.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } };
  $('#ver').onclick = e => { const b = e.target.closest('button'); if (!b) return; view = b.dataset.v === '*' ? kinds.length : kinds.findIndex(k => k.id === b.dataset.v); press('#ver', x => x === b); if (!on) { say(names() || (times ? came() : HINT)); draw(); } };
  $('#prize').onclick = async e => {
    const b = e.target.closest('button'); if (!b) return;
    pick = +b.dataset.i; press('#prize', x => x === b); next = want();
    if (pick >= 0) { const mine = pick; if (!prizes[mine].m) say('景品を読み込んでいます'); try { await fetchPrize(mine); if (pick === mine) { next = mine; if (!on) go(); } } catch { say('景品を読み込めませんでした。もう一度選んでください'); } }
  };
  cv.addEventListener('webglcontextlost', e => { e.preventDefault(); cancelAnimationFrame(raf); gl = null; stage.classList.remove('ready'); });
  cv.addEventListener('webglcontextrestored', () => { setup(); draw(); stage.classList.add('ready'); });
  new ResizeObserver(() => { if (!on) draw(); }).observe(stage);
  lock(false); label(); sec = LONG; draw(); stage.classList.add('ready'); stage.dataset.state = 'ready'; say(HINT);
  next = want(); fetchPrize(next).catch(() => {});
}
