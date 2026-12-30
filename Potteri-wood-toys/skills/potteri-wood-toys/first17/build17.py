"""はじめの17体を、元の形から作り直す。 python build17.py <出力先> <id>…
順番: 細かい形 build2/build3 → 1,400三角形の軽い版 light → 画素ごとの位置 pmap → 作家性版の絵 sakka17 → 骨と動き toys → 作家性版の GLB sakka_glb → 検査 check
途中のファイルは <出力先>/_work/ に残る。1体 数分。最後に、素材と同じ名前の8ファイルが <出力先>/ にそろう"""
import os, shutil, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); OLD = ('corgi', 'shark', 'duck')
IDS = OLD+('hippo', 'rhino', 'platypus', 'jelly', 'bat', 'panda', 'dino', 'angler', 'truck', 'racer', 'top', 'blocks', 'plane', 'robot')
def main(out, ids):
    out = os.path.abspath(out); W = os.path.join(out, '_work'); hi, lo = os.path.join(W, 'hi'), os.path.join(W, 'lo')
    for d in (hi, lo): os.makedirs(d, exist_ok=True)
    def py(script, *a, **env): subprocess.run([sys.executable, os.path.join(H, script), *a], check=True, cwd=W, env={**os.environ, **env})
    for n in ids:
        if n not in IDS: sys.exit(f'{n} は17体にありません。{" ".join(IDS)}')
        py('build2.py' if n in OLD else 'build3.py', n, 'full', TOYOUT=hi, ADJ=os.path.join(H, 'adj.json'), PLUMP='1')
        py('light.py', n, TOYOUT=lo, HI=hi)
        py('pmap.py', n, LO=lo); py('sakka17.py', n, LO=lo)
        py('toys.py', out, os.path.join(lo, n+'.blend')); py('sakka_glb.py', out, lo, out, n)
        for v in (n, n+'_sakka'):
            for e in ('_base.png', '_zone.png', '_iro.json'): shutil.copyfile(os.path.join(lo, v+e), os.path.join(out, v+e))
        sys.path.insert(0, os.path.join(H, '..', 'scripts')); import kenri; kenri.stamp(out, n)      # 著者名とライセンス
        py('check.py', os.path.join(out, n+'.glb'), os.path.join(out, n+'_sakka.glb'))
if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
