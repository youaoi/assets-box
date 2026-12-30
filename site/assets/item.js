// 素材 1 点のページ。3D は WebGL で直接描く（外のライブラリは使わない）。形と骨と動きは model.glb.gz
// 木のおもちゃ: 絵は base（木目と陰影）と zone（塗る場所の地図）。色の計算式は references/paint.md §2 と同じ
// ガチャの台: 本体・台紙・カプセル・透明の板を、分けて描く。「まわす」で、つまみの動きにカプセルの動きを重ねる（aboxx-props/GACHA.md）
// 家具・小物・ゲームの素材: 絵は albedo・arm（陰・粗さ・金属）・normal・emission。見え方の式は tools/web_props.py の look と同じ
const $ = s => document.querySelector(s), all = (s, r = document) => [...r.querySelectorAll(s)];
const D = JSON.parse($('#data').textContent);
const stage = $('#stage'), cv = $('#cv'), cap = $('#cap');
const PBR = !!D?.maps, S = { ver: D?.first, main: '', sub: '', yaw: D?.view[0], pitch: D?.view[1], zoom: 1 };
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

// ---- glb を読む ----
export function parseGlb(buf) {
  const v = new DataView(buf), n = v.getUint32(12, true);
  const j = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 20, n))), bin = 28 + n;
  const W = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
  const T = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
  const get = i => {
    const a = j.accessors[i], b = j.bufferViews[a.bufferView], C = T[a.componentType], w = W[a.type], size = C.BYTES_PER_ELEMENT;
    const from = bin + (b.byteOffset || 0) + (a.byteOffset || 0), step = b.byteStride || size * w;
    let r;
    if (step === size * w) r = new C(buf.slice(from, from + a.count * step));
    else { r = new C(a.count * w); for (let k = 0; k < a.count; k++) r.set(new C(buf.slice(from + k * step, from + k * step + size * w)), k * w); }
    return a.normalized ? Float32Array.from(r, x => x / (2 ** (size * 8 - (C.name.startsWith('Int') ? 1 : 0)) - 1)) : r;
  };
  const nodes = j.nodes.map(n => ({ name: n.name, t: n.translation || [0, 0, 0], r: n.rotation || [0, 0, 0, 1], s: n.scale || [1, 1, 1], kids: n.children || [], mesh: n.mesh, skin: n.skin }));
  const me = nodes.findIndex(n => n.mesh !== undefined), prims = j.meshes[nodes[me].mesh].primitives, at = prims[0].attributes;
  const skin = nodes[me].skin === undefined ? null : j.skins[nodes[me].skin];
  const clips = {};
  for (const a of j.animations || []) {
    const ch = a.channels.map(c => { const s = a.samplers[c.sampler]; return { node: c.target.node, path: c.target.path[0], time: get(s.input), val: get(s.output), step: s.interpolation === 'STEP' }; });
    clips[a.name] = { ch, len: Math.max(...ch.map(c => c.time[c.time.length - 1])) };
  }
  // 描く順の組（ガチャの台だけ、2 つ以上ある）。頂点は、どの組も同じ物を使う
  const part = prims.map(p => get(p.indices)), idx = new part[0].constructor(part.reduce((n, a) => n + a.length, 0)), layers = [];
  let from = 0;
  part.forEach((a, i) => { idx.set(a, from); layers.push({ name: j.materials?.[prims[i].material]?.name || 'main', from, count: a.length }); from += a.length; });
  return {
    layers, nodes, roots: j.scenes[j.scene || 0].nodes, me, clips, pos: get(at.POSITION), nor: get(at.NORMAL), uv: get(at.TEXCOORD_0), idx,
    joints: skin && skin.joints, inv: skin && get(skin.inverseBindMatrices), ji: skin && get(at.JOINTS_0), jw: skin && get(at.WEIGHTS_0),
  };
}

// カプセルを、台の置き場（CapsuleSlot）に付ける。台の動きが、置き場ごと動かす
export function join(m, c) {
  const slot = m.joints.findIndex(n => m.nodes[n].name === 'CapsuleSlot'), n = m.pos.length / 3, k = c.pos.length / 3;
  const cat = (a, b) => { const o = new a.constructor(a.length + b.length); o.set(a); o.set(b, a.length); return o; };
  const four = v => Uint8Array.from({ length: k * 4 }, (_, i) => i % 4 ? 0 : v);
  const wide = n + k > 65535 ? new Uint32Array(m.idx) : m.idx, capsule = { name: 'capsule', from: m.idx.length, count: c.idx.length };
  const at = m.layers.findIndex(l => l.name === 'glass');      // 透明の板は、いつも最後
  return { ...m, pos: cat(m.pos, c.pos), nor: cat(m.nor, c.nor), uv: cat(m.uv, c.uv), idx: cat(wide, c.idx.map(i => i + n)), ji: cat(m.ji, four(slot)), jw: cat(m.jw, four(1)),
    layers: at < 0 ? [...m.layers, capsule] : [...m.layers.slice(0, at), capsule, ...m.layers.slice(at)] };
}

// ---- 姿勢。4×4 の行列は列ごとに並べる ----
const mul = (a, b, o) => { for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3]; return o; };
const compose = (t, q, s) => {
  const [x, y, z, w] = q;
  return [(1 - 2 * (y * y + z * z)) * s[0], 2 * (x * y + z * w) * s[0], 2 * (x * z - y * w) * s[0], 0, 2 * (x * y - z * w) * s[1], (1 - 2 * (x * x + z * z)) * s[1], 2 * (y * z + x * w) * s[1], 0,
    2 * (x * z + y * w) * s[2], 2 * (y * z - x * w) * s[2], (1 - 2 * (x * x + y * y)) * s[2], 0, t[0], t[1], t[2], 1];
};
function sampleTrack(c, t) {
  const w = c.path === 'r' ? 4 : 3, T = c.time;
  let i = 0;
  while (i < T.length - 1 && T[i + 1] <= t) i++;
  const a = c.val.subarray(i * w, i * w + w);
  if (c.step || i === T.length - 1 || t <= T[0]) return a;
  const k = (t - T[i]) / (T[i + 1] - T[i]), b = c.val.subarray(i * w + w, i * w + 2 * w), o = new Float32Array(w);
  const sign = w === 4 && a[0] * b[0] + a[1] * b[1] + a[2] * b[2] + a[3] * b[3] < 0 ? -1 : 1;
  for (let q = 0; q < w; q++) o[q] = a[q] * (1 - k) + b[q] * k * sign;
  if (w === 4) { const l = Math.hypot(...o); for (let q = 0; q < 4; q++) o[q] /= l; }
  return o;
}
// ある瞬間の頂点と法線を P と N に書き、広がりを返す
export function pose(m, clip, t, P, N) {
  const loc = m.nodes.map(n => ({ t: n.t, r: n.r, s: n.s }));
  if (clip) for (const c of clip.ch) loc[c.node][c.path] = sampleTrack(c, t);
  const world = [], I = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
  const walk = (i, up) => { world[i] = mul(up, compose(loc[i].t, loc[i].r, loc[i].s), new Float32Array(16)); for (const k of m.nodes[i].kids) walk(k, world[i]); };
  for (const r of m.roots) walk(r, I);
  const B = m.joints ? m.joints.map((n, i) => mul(world[n], m.inv.subarray(i * 16, i * 16 + 16), new Float32Array(16))) : [world[m.me]];
  const box = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9], n = m.pos.length / 3;
  for (let v = 0; v < n; v++) {
    const a = v * 3, x = m.pos[a], y = m.pos[a + 1], z = m.pos[a + 2], X = m.nor[a], Y = m.nor[a + 1], Z = m.nor[a + 2];
    let px = 0, py = 0, pz = 0, nx = 0, ny = 0, nz = 0;
    for (let k = 0; k < 4; k++) {
      const w = m.joints ? m.jw[v * 4 + k] : k ? 0 : 1;
      if (!w) continue;
      const b = B[m.joints ? m.ji[v * 4 + k] : 0];
      px += w * (b[0] * x + b[4] * y + b[8] * z + b[12]); py += w * (b[1] * x + b[5] * y + b[9] * z + b[13]); pz += w * (b[2] * x + b[6] * y + b[10] * z + b[14]);
      nx += w * (b[0] * X + b[4] * Y + b[8] * Z); ny += w * (b[1] * X + b[5] * Y + b[9] * Z); nz += w * (b[2] * X + b[6] * Y + b[10] * Z);
    }
    P[a] = px; P[a + 1] = py; P[a + 2] = pz; N[a] = nx; N[a + 1] = ny; N[a + 2] = nz;
    if (px < box[0]) box[0] = px; if (py < box[1]) box[1] = py; if (pz < box[2]) box[2] = pz;
    if (px > box[3]) box[3] = px; if (py > box[4]) box[4] = py; if (pz > box[5]) box[5] = pz;
  }
  return box;
}

// ---- 絵 ----
export const VS = `attribute vec3 p,n;attribute vec2 uv;uniform mat4 M;varying vec2 u;varying vec3 v;void main(){u=uv;v=n;gl_Position=M*vec4(p,1.);}`;
export const FS = `#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
varying vec2 u;varying vec3 v;uniform sampler2D base,zone;uniform vec3 cMain,cSub,cWood,cFixed;uniform float scale;
void main(){vec3 z=texture2D(zone,u).rgb;
vec3 s=clamp(texture2D(base,u).rgb*scale*(z.r*cMain+z.g*cSub+z.b*cWood+max(0.,1.-z.r-z.g-z.b)*cFixed),0.,1.);
vec3 k=mix(s/12.92,pow((s+.055)/1.055,vec3(2.4)),step(.04045,s));
k*=.72+.42*max(0.,dot(normalize(gl_FrontFacing?v:-v),normalize(vec3(-.45,1.,.9))));
gl_FragColor=vec4(pow(clamp(k,0.,1.),vec3(1./2.2)),1.);}`;
export const PVS = `attribute vec3 p,n;attribute vec2 uv;uniform mat4 M;varying vec2 u;varying vec3 v,w;void main(){u=uv;v=n;w=p;gl_Position=M*vec4(p,1.);}`;
export const PFS = `#ifdef GL_OES_standard_derivatives
#extension GL_OES_standard_derivatives : enable
#endif
#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
varying vec2 u;varying vec3 v,w;uniform sampler2D albedo,arm,normal,emission;uniform vec3 eye;uniform float hasN,hasE,glass;
vec3 lin(vec3 s){return mix(s/12.92,pow((s+.055)/1.055,vec3(2.4)),step(.04045,s));}
void main(){vec3 a=lin(texture2D(albedo,u).rgb),k=texture2D(arm,u).rgb,n=normalize(v);float ao=k.r,r=k.g,m=k.b;
if(dot(n,eye)<0.)n=-n;
#ifdef GL_OES_standard_derivatives
if(hasN>.5){vec3 x=dFdx(w),y=dFdy(w);vec2 s=dFdx(u),t=dFdy(u);float d=s.x*t.y-t.x*s.y<0.?-1.:1.;
vec3 T=(x*t.y-y*s.y)*d,B=(x*t.x-y*s.x)*d,q=texture2D(normal,u).rgb*2.-1.;
T-=n*dot(T,n);B-=n*dot(B,n);T/=max(length(T),1e-9);B/=max(length(B),1e-9);n=normalize(T*q.x+B*q.y+n*max(q.z,.2));}
#endif
vec3 L=normalize(vec3(-.45,1.,.9)),h=normalize(L+eye);
float nl=clamp(dot(n,L),0.,1.),nv=clamp(dot(n,eye),.05,1.),nh=clamp(dot(n,h),0.,1.),r2=pow(max(r,.12),4.),e=nh*nh*(r2-1.)+1.;
vec3 f0=.04*(1.-m)+a*m,fr=f0+(max(vec3(1.-r),f0)-f0)*pow(1.-nv,5.);
if(glass>.5){gl_FragColor=vec4(clamp(.05+.42*pow(1.-nv,2.5)+.5*pow(nh,160.),0.,1.));return;}
float sky=.28+.72*clamp((2.*nv*n.y-eye.y+.25)/1.1,0.,1.);
vec3 c=a*(1.-m)*(ao*(.56+.16*n.y)+.5*nl)+min(r2/(e*e)/4.*f0*nl,vec3(1.5))+fr*sky*ao;
if(hasE>.5)c+=lin(texture2D(emission,u).rgb);
gl_FragColor=vec4(pow(clamp(c,0.,1.),vec3(1./2.2)),1.);}`;
const SVS = `attribute vec2 q;uniform mat4 M;uniform vec3 at;uniform vec2 r;varying vec2 c;void main(){c=q;gl_Position=M*vec4(at.x+q.x*r.x,at.y,at.z+q.y*r.y,1.);}`;
const SFS = `precision mediump float;varying vec2 c;uniform float a;void main(){float d=clamp(1.-length(c),0.,1.);gl_FragColor=vec4(.09,.16,.16,1.)*a*d*d*(3.-2.*d);}`;

let gl, prog, shade, buf, model, P, N, tex = {}, stand, home, view, raf = 0, now = null, turned = 0, want = null;
const program = (v, f) => {
  const p = gl.createProgram();
  for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); gl.attachShader(p, h); }
  gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error('shader');
  const loc = {};
  for (let i = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i--;) { const n = gl.getActiveUniform(p, i).name; loc[n] = gl.getUniformLocation(p, n); }
  for (let i = gl.getProgramParameter(p, gl.ACTIVE_ATTRIBUTES); i--;) { const n = gl.getActiveAttrib(p, i).name; loc[n] = gl.getAttribLocation(p, n); }
  return { p, loc };
};
function setup() {
  gl = cv.getContext('webgl', { antialias: true, alpha: true, premultipliedAlpha: true });
  if (!gl) throw new Error('webgl');
  if (model.idx instanceof Uint32Array && !gl.getExtension('OES_element_index_uint')) throw new Error('webgl');
  if (PBR) gl.getExtension('OES_standard_derivatives');
  prog = PBR ? program(PVS, PFS) : program(VS, FS); shade = program(SVS, SFS); tex = {}; buf = {};
  for (const k of ['p', 'n', 'uv', 'i', 'q']) buf[k] = gl.createBuffer();
  const put = (k, d, t = gl.ARRAY_BUFFER) => { gl.bindBuffer(t, buf[k]); gl.bufferData(t, d, gl.STATIC_DRAW); };
  put('uv', model.uv); put('i', model.idx, gl.ELEMENT_ARRAY_BUFFER); put('q', new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]));
  gl.enable(gl.DEPTH_TEST);
  if (D.capsule) {                                                 // 台紙の面の、陰・粗さ・金属（tools/web_props.py の look と同じ値）
    gl.bindTexture(gl.TEXTURE_2D, tex.flat = gl.createTexture());
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([255, 153, 0, 255]));
  }
}
const image = src => new Promise((ok, ng) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ng(new Error(src)); i.src = src; });
// 絵は、同じ物を 2 度読まない。1 枚を、何通りかの色で使い回すことがある
const papers = v => PBR ? [D.versions[v].albedo, ...Object.values(D.maps), D.versions[v].daishi].filter(Boolean) : [D.versions[v].base, D.versions[v].zone];
async function load(urls) {
  const mine = gl, left = urls.filter(u => !tex[u]), im = await Promise.all(left.map(image));
  if (mine !== gl) return;
  im.forEach((i, k) => {
    if (tex[left[k]]) return;
    const t = tex[left[k]] = gl.createTexture(), x = gl.getExtension('EXT_texture_filter_anisotropic');
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, i);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    for (const w of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, w, gl.CLAMP_TO_EDGE);
    if (x) gl.texParameterf(gl.TEXTURE_2D, x.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(4, gl.getParameter(x.MAX_TEXTURE_MAX_ANISOTROPY_EXT) || 1));
  });
}
const skin = v => load(papers(v));
// 台紙は大きいので、貼っている 1 枚だけを残す
function tidy() { for (const v of Object.values(D.versions)) if (v.daishi && v.daishi !== D.versions[S.ver].daishi && tex[v.daishi]) { gl.deleteTexture(tex[v.daishi]); delete tex[v.daishi]; } }
const rgb = h => [0, 2, 4].map(i => parseInt(h.substr(i, 2), 16) / 255);
export function colorsOf(c, main, sub) {
  const coat = h => { const a = rgb(c.under), b = rgb(h); return a.map((x, i) => x * (1 - c.cover) + b[i] * c.cover); };
  return { cMain: coat(main || c.main), cSub: coat(sub || c.sub || c.main), cWood: rgb(c.wood), cFixed: rgb(c.fixed) };
}

// 見る範囲。動く間は、跳ねても切れないように、その動きの広がりまで引く
const reach = (p, x, z) => { let r = 0; for (let i = 0; i < p.length; i += 3) r = Math.max(r, (p[i] - x) ** 2 + (p[i + 2] - z) ** 2); return Math.sqrt(r); };
const frame = (b, p) => { const x = (b[0] + b[3]) / 2, z = (b[2] + b[5]) / 2; return { r: Math.max(reach(p, x, z), .1), lo: b[1], hi: b[4], x, z }; };
const around = (clip, base) => {
  const f = { ...base }, p = new Float32Array(P.length), n = new Float32Array(N.length);
  for (let i = 0; i <= 14; i++) { const b = pose(model, clip, clip.len * i / 14, p, n); f.lo = Math.min(f.lo, b[1]); f.hi = Math.max(f.hi, b[4]); f.r = Math.max(f.r, reach(p, base.x, base.z)); }
  return f;
};
export function camera(f, S, aspect) {
  const y = S.yaw * Math.PI / 180, p = S.pitch * Math.PI / 180, cy = Math.cos(y), sy = Math.sin(y), cp = Math.cos(p), sp = Math.sin(p);
  const h = (f.hi - f.lo) / 2 * cp + f.r * Math.abs(sp), half = Math.max(h * 1.16, f.r * 1.1 / aspect) / S.zoom, mid = (f.hi + f.lo) / 2;
  const R = [cy, 0, -sy], U = [-sy * sp, cp, -cy * sp], F = [sy * cp, sp, cy * cp], c = [f.x, mid, f.z], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const a = 1 / (half * aspect), b = 1 / half, d = -.1, off = S.panY || 0;
  S.eye = F; S.unit = b;                              // 見る人の方向と、1.0 の長さが画面の高さの半分の何倍か
  return new Float32Array([R[0] * a, U[0] * b, F[0] * d, 0, R[1] * a, U[1] * b, F[1] * d, 0, R[2] * a, U[2] * b, F[2] * d, 0, -dot(R, c) * a - (S.panX || 0), -dot(U, c) * b - off, -dot(F, c) * d, 1]);
}
function draw(box = null) {
  if (!gl || papers(S.ver).some(u => !tex[u])) return;
  const dpr = Math.min(devicePixelRatio || 1, 2), w = Math.round(cv.clientWidth * dpr), h = Math.round(cv.clientHeight * dpr);
  if (!w || !h) return;
  if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
  gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  const M = camera(view, S, w / h);
  if (D.ground && S.pitch > 0) {                                  // 足元の影。跳ぶと薄くなる
    const b = box || stand, l = shade.loc, lift = Math.max(0, b[1] - stand[1]);
    gl.useProgram(shade.p); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false);
    gl.uniformMatrix4fv(l.M, false, M); gl.uniform3f(l.at, (b[0] + b[3]) / 2, stand[1], (b[2] + b[5]) / 2);
    const w = i => (stand[i + 3] - stand[i]) * .5 + home.r * .16, r = home.r * 1.05;   // 家具は、横長なら横長の影にする
    gl.uniform2f(l.r, PBR ? w(0) : r, PBR ? w(2) : r); gl.uniform1f(l.a, .55 / (1 + lift * 5));
    gl.bindBuffer(gl.ARRAY_BUFFER, buf.q); gl.enableVertexAttribArray(l.q); gl.vertexAttribPointer(l.q, 2, gl.FLOAT, false, 0, 0);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.disableVertexAttribArray(l.q); gl.depthMask(true); gl.disable(gl.BLEND);
  }
  const l = prog.loc, V = D.versions[S.ver], c = V.colors, slots = PBR ? ['albedo', ...Object.keys(D.maps)] : ['base', 'zone'];
  gl.useProgram(prog.p); gl.uniformMatrix4fv(l.M, false, M);
  if (PBR) { gl.uniform3fv(l.eye, S.eye); gl.uniform1f(l.hasN, +('normal' in D.maps)); gl.uniform1f(l.hasE, +('emission' in D.maps)); for (const k of ['normal', 'emission']) gl.uniform1i(l[k], 0); }
  else { gl.uniform1f(l.scale, c.scale); for (const [k, v] of Object.entries(colorsOf(c, S.main, S.sub))) gl.uniform3fv(l[k], v); }
  for (const [k, d, s] of [['p', P, 3], ['n', N, 3], ['uv', null, 2]]) {
    gl.bindBuffer(gl.ARRAY_BUFFER, buf[k]);
    if (d) gl.bufferData(gl.ARRAY_BUFFER, d, gl.DYNAMIC_DRAW);
    gl.enableVertexAttribArray(l[k]); gl.vertexAttribPointer(l[k], s, gl.FLOAT, false, 0, 0);
  }
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, buf.i);
  const own = PBR ? [V.albedo, ...Object.values(D.maps)] : [V.base, V.zone], wide = model.idx instanceof Uint32Array;
  for (const p of model.layers) {
    if (p.name === 'daishi' && !V.daishi || p.name === 'capsule' && !turned) continue;      // カプセルは、まわすまで台の中
    const clear = p.name === 'glass', use = p.name === 'daishi' ? [V.daishi, 'flat'] : p.name === 'capsule' ? [ball(turned), D.capsule.arm] : own;
    use.forEach((u, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, tex[u]); gl.uniform1i(l[slots[i]], i); });
    if (PBR) gl.uniform1f(l.glass, +clear);
    if (clear) { gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.enable(gl.CULL_FACE); gl.depthMask(false); }
    gl.drawElements(gl.TRIANGLES, p.count, wide ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT, p.from * model.idx.BYTES_PER_ELEMENT);
    if (clear) { gl.disable(gl.BLEND); gl.disable(gl.CULL_FACE); gl.depthMask(true); }
  }
  measure();
}
// 大きさの物差し。拡大しても合うように、切りのよい長さを選び直す
export const step = (px, top) => { const n = [1, 2, 5, 10, 20, 50, 100, 200, 500].filter(x => x * px <= top); return n[n.length - 1] || 1; };
function measure() {
  const r = $('#ruler');
  if (!r) return;
  const px = S.unit * cv.clientHeight / 200, n = step(px, Math.min(130, cv.clientWidth * .34));   // cm（棚の素材は px）
  r.hidden = false; r.firstElementChild.style.width = n * px + 'px'; r.lastElementChild.textContent = n >= 100 && D.unit === 'cm' ? `${n / 100} m` : `${n} ${D.unit}`;
}

// ---- 動き ----
const press = (sel, on) => all(sel + ' button').forEach(b => b.setAttribute('aria-pressed', on(b)));
function rest() { cancelAnimationFrame(raf); now = null; turned = 0; stand = pose(model, model.clips.stand, 0, P, N); home = view = frame(stand, P); if (D.capsule) home.lo -= (home.hi - home.lo) * .14; press('#moves', () => false); draw(); }
function play(k) {
  const clip = model.clips[k];
  if (!clip) return;
  rest();
  const wide = around(clip, home);
  now = k; press('#moves', b => b.dataset.k === k);
  let t0 = 0;
  const step = t => {
    t0 ||= t;
    const s = (t - t0) / 1000;
    if (s >= clip.len) return rest();
    const e = Math.min(1, s / .15, (clip.len - s) / .2), z = e * e * (3 - 2 * e);
    view = Object.fromEntries(Object.keys(home).map(q => [q, home[q] + (wide[q] - home[q]) * z]));
    draw(pose(model, clip, s, P, N));
    raf = requestAnimationFrame(step);
  };
  raf = requestAnimationFrame(step);
}

// ガチャの台。つまみが回り、0.8 秒おくれてカプセルが転がり出る。終わったら受け皿に残す
const LAG = .8, MAWASU = 'mawasu', ball = n => D.capsule.albedo[(n - 1) % D.capsule.albedo.length];
let times = 0;
function machine(c) {
  const { turn, roll } = model.clips;
  model = join(model, c);
  model.clips[MAWASU] = { len: Math.max(turn.len, LAG + roll.len), ch: [...turn.ch, ...roll.ch.map(c => ({ ...c, time: c.time.map(t => t + LAG) }))] };
}
function mawasu() {
  const clip = model.clips[MAWASU], b = $('#mawasu');
  if (now || !clip) return;                                       // 動いている間に押されても、そのまま続ける
  rest();
  now = MAWASU; turned = tex[ball(times + 1)] ? ++times : times;   // 次の色がまだ届いていなければ、前と同じ色
  b.setAttribute('aria-disabled', 'true'); cap.textContent = 'まわしています';
  // カプセルが壁を抜けて見えない、正面へ向き直る
  const from = { yaw: ((S.yaw + 180) % 360 + 360) % 360 - 180, pitch: S.pitch, zoom: S.zoom, panX: S.panX || 0, panY: S.panY || 0 }, to = { yaw: 0, pitch: 7, zoom: 1, panX: 0, panY: 0 };
  let t0 = 0;
  const step = t => {
    t0 ||= t;
    const s = Math.min(clip.len, (t - t0) / 1000), e = calm ? 1 : Math.min(1, s / .4), z = e * e * (3 - 2 * e);
    for (const q in to) S[q] = from[q] + (to[q] - from[q]) * z;
    draw(pose(model, clip, s, P, N));
    if (s < clip.len) { raf = requestAnimationFrame(step); return; }
    now = null; b.removeAttribute('aria-disabled'); cap.textContent = 'カプセルが出ました';
    load([ball(times + 1)]).catch(() => {});                      // 次の色を先に読む
  };
  raf = requestAnimationFrame(step);
}

// ---- 操作 ----
function paints() {
  const c = D.versions[S.ver].colors || {};
  for (const g of all('.paint')) {
    const z = g.dataset.zone;
    g.hidden = !c[z];
    for (const b of all('button', g)) b.setAttribute('aria-pressed', b.dataset.c === S[z]);
    if (c[z]) { $(`[data-own=${z}]`).style.background = '#' + c[z]; g.querySelector('input').value = '#' + (S[z] || c[z]); }
  }
  press('#ver', b => b.dataset.v === S.ver);
  if (!now) draw();
}
const zoomTo = z => { if (now === MAWASU) return; S.zoom = Math.max(.6, Math.min(5, z)); if (S.zoom <= 1) S.panX = S.panY = 0; if (!now) draw(); };
const spin = (dx, dy) => { if (now === MAWASU) return; S.yaw -= dx; S.pitch = Math.max(-80, Math.min(85, S.pitch + dy)); if (!now) draw(); };
function wire() {
  if ($('#moves')) $('#moves').onclick = e => { const b = e.target.closest('button'); if (b) play(b.dataset.k); };
  $('#zin').onclick = () => zoomTo(S.zoom * 1.4);
  $('#zout').onclick = () => zoomTo(S.zoom / 1.4);
  if ($('#mawasu')) $('#mawasu').onclick = mawasu;
  $('#zre').onclick = () => { if (now === MAWASU) return; Object.assign(S, { yaw: D.view[0], pitch: D.view[1], zoom: 1, panX: 0, panY: 0 }); if (!now) draw(); };
  if ($('#ver')) $('#ver').onclick = async e => {
    const b = e.target.closest('button');
    if (!b || b.dataset.v === (want || S.ver)) return;
    const v = want = b.dataset.v;
    cap.textContent = '絵を読み込んでいます';
    try {
      await skin(v);
      if (want !== v) return;                                      // 読んでいる間に、別の物が選ばれた
      S.ver = v; want = null; tidy(); cap.textContent = HOW; paints();
    } catch { if (want === v) { want = null; cap.textContent = '絵を読み込めませんでした。もう一度選んでください'; } }
  };
  for (const g of all('.paint')) {
    const z = g.dataset.zone;
    g.onclick = e => { const b = e.target.closest('button'); if (b) { S[z] = b.dataset.c; paints(); } };
    g.querySelector('input').oninput = e => { S[z] = e.target.value.slice(1); paints(); };
  }
  if ($('#rand')) $('#rand').onclick = () => {
    const c = all('.paint[data-zone=main] button').map(b => b.dataset.c).filter(Boolean), pick = () => c[Math.random() * c.length | 0];
    S.main = pick(); do S.sub = pick(); while (S.sub === S.main && c.length > 1);
    paints();
  };
  if ($('#reset')) $('#reset').onclick = () => { S.main = S.sub = ''; paints(); };
  // 1 本指（マウス）で回す。2 本指で拡大と縮小、そのまま動かすと見る場所がずれる
  const fin = new Map(), two = () => { const [a, b] = [...fin.values()]; return { d: Math.hypot(a[0] - b[0], a[1] - b[1]) || 1, x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2 }; };
  cv.onpointerdown = e => { if (e.pointerType === 'mouse' && e.button || fin.size > 1) return; fin.set(e.pointerId, [e.clientX, e.clientY]); try { cv.setPointerCapture(e.pointerId); } catch { /* 古い端末 */ } };
  cv.onpointermove = e => {
    const o = fin.get(e.pointerId), n = [e.clientX, e.clientY];
    if (!o) return;
    if (fin.size === 1) { fin.set(e.pointerId, n); spin((n[0] - o[0]) * .5, (n[1] - o[1]) * .5); return; }
    const a = two(); fin.set(e.pointerId, n); const b = two();
    if (S.zoom > 1 && cv.clientWidth && cv.clientHeight) { const m = S.zoom; S.panX = Math.max(-m, Math.min(m, (S.panX || 0) - (b.x - a.x) / cv.clientWidth * 2)); S.panY = Math.max(-m, Math.min(m, (S.panY || 0) + (b.y - a.y) / cv.clientHeight * 2)); }
    zoomTo(S.zoom * b.d / a.d);
  };
  cv.onpointerup = cv.onpointercancel = cv.onlostpointercapture = e => fin.delete(e.pointerId);
  for (const n of ['touchmove', 'gesturestart', 'gesturechange']) cv.addEventListener(n, e => { if (e.cancelable) e.preventDefault(); }, { passive: false });
  cv.addEventListener('wheel', e => { if (e.ctrlKey) { e.preventDefault(); zoomTo(S.zoom * Math.exp(-e.deltaY * .01)); } }, { passive: false });
  cv.onkeydown = e => {
    const d = { ArrowLeft: [15, 0], ArrowRight: [-15, 0], ArrowUp: [0, -10], ArrowDown: [0, 10] }[e.key];
    if (d) spin(...d); else if ('+;='.includes(e.key)) zoomTo(S.zoom * 1.4); else if (e.key === '-') zoomTo(S.zoom / 1.4); else return;
    e.preventDefault();
  };
  cv.addEventListener('webglcontextlost', e => { e.preventDefault(); cancelAnimationFrame(raf); stage.classList.remove('ready'); });
  cv.addEventListener('webglcontextrestored', async () => { setup(); await skin(S.ver); if (model.clips[MAWASU]) await load([ball(times + 1), D.capsule.arm]); rest(); $('#mawasu')?.removeAttribute('aria-disabled'); stage.classList.add('ready'); });
  new ResizeObserver(() => { if (!now) draw(); }).observe(stage);
}
const HOW = matchMedia('(pointer: coarse)').matches ? '1本指で回す、2本指を広げると拡大' : 'ドラッグで回す、＋と−で拡大';
const lock = on => all('.play button, .play input, .zoom button, #mawasu').forEach(b => { b.disabled = on; });

async function fetchGlb(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error('model');
  // 置き場所によっては、届いた時にもう展開されている。先頭の印で見分ける
  let b = await res.arrayBuffer();
  if (b.byteLength > 2 && new DataView(b).getUint16(0) === 0x1f8b) {
    if (typeof DecompressionStream !== 'function') throw new Error('webgl');   // 古い Safari など。絵だけを出す
    b = await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  }
  return parseGlb(b);
}
async function start() {
  paints(); lock(true);
  try {
    // カプセルだけ読めなかったときは、台はそのまま見せて、「まわす」を出さない
    const [m, c] = await Promise.all([fetchGlb(D.model), D.capsule && fetchGlb(D.capsule.model).catch(() => null)]);
    model = m;
    if (c && m.clips.turn && m.clips.roll) machine(c); else if ($('#mawasu')) $('#mawasu').hidden = true;
    P = new Float32Array(model.pos.length); N = new Float32Array(P.length);
    setup(); await Promise.all([skin(S.ver), c && load([ball(1), D.capsule.arm])]);
  } catch (e) {
    const no = e.message === 'webgl' || e.message === 'shader';
    cap.textContent = no ? 'この端末では3Dを表示できないので、絵を出しています' : '3Dを読み込めませんでした。ページを開き直してください';
    stage.dataset.state = 'error'; return;
  }
  wire(); lock(false); rest(); paints();
  stage.classList.add('ready'); stage.dataset.state = 'ready'; cap.textContent = HOW;
  if (!calm && model.clips.bow) setTimeout(() => { if (!now) play('bow'); }, 500);
}
if (D) start();        // 絵だけの素材には 3D がない
