# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0
"""設計データ（JSON）から、ゲーム内のガチャの台紙（情景の型）を作る。
  python3 daishi.py 設計.json… -o 出力 [--shitagaki]
カテゴリのフォルダにいる体を全部のせる（設計に体の一覧は書かない）。1つの設計から <id>.png（体の名前あり）、<id>_namae_nashi.png（なし）、<id>.json（のせた体の記録）が出る。
--shitagaki は 3D だけ粗く描く下書き（1枚10秒ほど）。最後に機械の検査をして、NG なら終了コード 1。"""
import kyotsu
from kyotsu import *
from kata import KATA, namae
A = argparse.ArgumentParser(); A.add_argument('sekkei', nargs='+'); A.add_argument('-o', default='out'); A.add_argument('--repo', default=os.environ.get('ASSETS_BOX', '.')); A.add_argument('--shitagaki', action='store_true'); A.add_argument('--spp', type=int, default=0)
def tsukuru(D, k):
    kt = D.get('kata', 'jokei')
    if kt not in KATA: raise SystemExit(f'型 {kt} はありません（{" ".join(KATA)}）')
    tashikameru(D); T = yomu(D); k.T = T; k.tai_all = T; k.info = ''; N = KATA[kt](D, k); k.tezawari(.012); k.info = kt+' '+k.info; nashi = k.c.copy()
    for t, x, y, mm in N: namae(D, k, t, x, y, mm)
    return nashi
# ---- 検査 ----
def kensa(D, k, im):
    ng, wa = [], []; ka = lambda a, b: max(0, min(a[2], b[2])-max(a[0], b[0]))*max(0, min(a[3], b[3])-max(a[1], b[1])); ar = lambda a: (a[2]-a[0])*(a[3]-a[1])
    if im.size != (HEN*PX,)*2: ng.append(f'大きさが {im.size}')
    iru = len(glob.glob(f"{O.repo}/Potteri-wood-toys/toys/{D['category']}/*/*_sakka.glb")); X = {t['no']: t for t in k.tai}; nm = [m for m in k.moji if m['kind'] == 'name']; ba = ''.join(m['t'] for m in k.moji if m['kind'] == 'badge')
    if not (iru == len(k.tai_all) == len(X) == len(nm)) or ba != f'全{iru}種': ng.append(f'数が合わない: フォルダ {iru} / 絵 {len(X)} / 名前 {len(nm)} / 丸「{ba}」')
    if [m['kind'] for m in k.moji if m['kind'] not in ('title', 'badge', 'name')]: ng.append('題名・全◯種・体の名前のほかに文字がある')
    hj = D.get('haji', HAJI)
    for w in k.waku:
        if min(w[1], w[2]) < hj-.05 or max(w[3], w[4]) > HEN-hj+.05: ng.append(f"「{w[0]}」の札か丸が端に近い {min(w[1], w[2], HEN-w[3], HEN-w[4]):.1f}mm < {hj}mm")
    for m in k.moji:
        b = m['box']
        if min(b[0], b[1]) < ANZEN-.01 or max(b[2], b[3]) > HEN-ANZEN+1.01: ng.append(f"文字が端に近い「{m['t'][:12]}」 {[round(float(v), 1) for v in b]}")
        if m['mm'] < MOJI-.001: ng.append(f"文字が小さい「{m['t'][:12]}」 {m['mm']:.2f}mm < {MOJI}")
        if m['cont'] < 3: ng.append(f"文字が背景に沈む「{m['t'][:12]}」 比 {m['cont']:.1f}")
        if m['kind'] != 'title' and k.dm[max(0, int(co(b[1]))):int(co(b[3])), max(0, int(co(b[0]))):int(co(b[2]))].mean() > .02: ng.append(f"題名に重なる「{m['t'][:10]}」")
    for i, a in enumerate(k.moji):
        for c in k.moji[i+1:]:
            if 'title' in (a['kind'], c['kind']): continue
            if ka(a['naka'], c['naka']) > .10*min(ar(a['naka']), ar(c['naka'])): ng.append(f"文字どうしが重なる「{a['t'][:10]}」と「{c['t'][:10]}」")
    for t in k.tai_all:
        n = t['no']
        if n not in X: ng.append(f"絵にいない: {t['name']}"); continue
        b = X[n]['box']; v = k.mieru[n]
        if min(b) < hj-.05 or max(b) > HEN-hj+.05: ng.append(f"{t['name']} が端に近い {min(b[0], b[1], HEN-b[2], HEN-b[3]):.1f}mm < {hj}mm")
        if max(b[3]-b[1], b[2]-b[0]) < 20: ng.append(f"{t['name']} が小さい {b[3]-b[1]:.0f}mm")
        if v < .86: ng.append(f"{t['name']} が隠れる（見えるのは {v:.0%}）")
        elif v < .95: wa.append(f"{t['name']} が少し隠れる（見えるのは {v:.0%}）")
    for n, x in X.items():                                     # 題名そのものが体にかかっていないか
        r = (k.dm & x['mask']).sum()/max(1, x['mask'].sum())
        if r > .004: ng.append(f"題名が {k.tai_all[n-1]['name']} にかぶる {r:.1%}")
    for m in k.moji:
        y0, y1, x0, x1 = (max(0, int(co(v))) for v in (m['box'][1], m['box'][3], m['box'][0], m['box'][2]))
        for n, x in X.items():
            if ka(m['box'], x['box']) > 0:
                r = x['mask'][y0:y1, x0:x1].mean()
                if r > (.42 if m.get('no') == n else .30): ng.append(f"文字「{m['t'][:10]}」が {k.tai_all[n-1]['name']} にかぶる {r:.0%}")
                elif r > .06: wa.append(f"文字「{m['t'][:10]}」が {k.tai_all[n-1]['name']} に触れる {r:.0%}")
    for n, x in X.items():                                     # 体の色が、すぐまわりの色と近すぎないか
        m = Image.fromarray(x['mask'][::4, ::4]); o = np.asarray(m.convert('L').filter(ImageFilter.MaxFilter(15))) > 0; w = np.asarray(m); al = np.any([q['mask'][::4, ::4] for q in X.values()], 0); c = k.shashin_c[::4, ::4]; f = (w & ~(np.asarray(m.convert('L').filter(ImageFilter.MinFilter(15))) > 0)); g = o & ~al
        if g.sum() > 50: d = np.linalg.norm((c[f].mean(0)-c[g].mean(0))*[1, 1.3, .8]); k.saiteki = min(getattr(k, 'saiteki', 9), d); (wa.append(f"{k.tai_all[n-1]['name']} の色が、まわりに沈む {d:.2f}") if d < .13 else None)
    return ng, wa
MEI = dict(shuyaku='主役', jokei='情景', zukan='図鑑', nidan='二段', chirashi='散らし', kanban='看板', shugo='集合写真', kapuseru='カプセル', wa='輪', michi='道')
def kiroku(D, k, f, ng, wa):
    """台紙の記録。namae は meta.json のとおりの名前、fuda は台紙の名札の字（短くした体だけ違う）"""
    e = {q['no'] for q in k.tai}; kt = D.get('kata', 'jokei')
    json.dump(dict(category=D['category'], daimei=''.join(g[0] for g in D['daimei']['gyo']), kata=kt, kata_mei=MEI[kt], kazu=len(e), omocha=[dict(id=t['id'], namae=t['sei'], fuda=t['name']) for t in k.tai_all if t['no'] in e], maru=''.join(m['t'] for m in k.moji if m['kind'] == 'badge'), px=HEN*PX, author='youaoi', license='CC-BY-SA-4.0', kensa=dict(ng=ng, chui=wa, shitagaki=O.shitagaki)), open(f, 'w'), ensure_ascii=False, indent=1)
if __name__ == '__main__':
    A.parse_args(namespace=kyotsu.O); os.makedirs(O.o, exist_ok=True); bad = 0
    for p in O.sekkei:
        t = time.time(); D = json.load(open(p)); k = Kami(); D['id'] = os.path.basename(p)[:-5]
        try: nashi = tsukuru(D, k)
        except SystemExit as e: print(f"{D['id']}: 設計を直す {e}"); bad += 1; continue
        im = k.shiage(f"{O.o}/{D['id']}.png"); Image.fromarray((np.clip(nashi, 0, 1)*255+.5).astype('u1')).save(f"{O.o}/{D['id']}_namae_nashi.png"); ng, wa = kensa(D, k, im); bad += len(ng)
        kiroku(D, k, f"{O.o}/{D['id']}.json", len(ng), len(wa))
        print(f"{D['id']}: {'NG '+str(len(ng)) if ng else 'OK'} / 注意 {len(wa)} / 体 {len(k.tai)} / {k.info} / {time.time()-t:.0f}秒"); [print('  NG', q) for q in ng]; [print('  注意', q) for q in wa]
    sys.exit(bad > 0)
