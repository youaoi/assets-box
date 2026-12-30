#!/usr/bin/env python3
"""出力を toys/<id>/ へ写し、meta.json を作る。Web 表示用（web/）も一緒に作る（numpy と Pillow が要る）。リポジトリのいちばん上で:
python3 Potteri-wood-toys-lite/skills/potteri-wood-toys-lite/scripts/init_lite.py <出力フォルダ> <id> "<置き場の説明>" [<スクリプト名> "<引数>"]"""
import datetime, json, os, shutil, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.abspath(os.path.join(H, '..', '..', '..')); sys.path.insert(0, os.path.join(S, '..', 'tools'))
from _common import read_glb, triangles, embedded_images, png_size
src, n, slot = sys.argv[1:4]; script, args = sys.argv[4:6] if len(sys.argv) > 5 else (n+'.py', '<出力先>'); dst = os.path.join(S, 'toys', n); mp = os.path.join(dst, 'meta.json'); old = json.load(open(mp, encoding='utf-8')) if os.path.exists(mp) else {}
names = sorted([n+'.glb']+[n+v+e for v in ('', '_sakka') for e in ('_base.png', '_zone.png', '_iro.json')]); os.makedirs(dst, exist_ok=True)
for f in names: shutil.copyfile(os.path.join(src, f), os.path.join(dst, f))
j, body = read_glb(os.path.join(dst, n+'.glb')); size = lambda b: '%dx%d' % png_size(b); files = {f: os.path.getsize(os.path.join(dst, f)) for f in names}
images = {'glb': size(next(iter(embedded_images(j, body).values()))), **{f[len(n)+1:-4]: size(open(os.path.join(dst, f), 'rb').read(32)) for f in names if f.endswith('.png')}}
m = dict(name=n, title=old.get('title', ''), kind='toy', rooms=[], slot=slot, created=old.get('created', datetime.date.today().isoformat()),
         generator=dict(script=f'skills/potteri-wood-toys-lite/scripts/{script}', args=args, tool='bpy 5.3.1（Python 3.13）', written_by='AI（Claude）がスクリプトを書いた。形・画像はすべてスクリプトから出る'),
         rig='none', bones=0, clips=[], triangles=triangles(j), vertices=j['accessors'][0]['count'], images=images, parts=[x['name'] for x in j['nodes'] if 'mesh' in x], files=files, bytes=sum(files.values()),
         adoption_cards=old.get('adoption_cards', []), app_status=old.get('app_status', '未採用（保管のみ）'), app_paths=old.get('app_paths', []), ledger=old.get('ledger', dict(doc='本体の素材台帳', row=0)), origin='own')
open(mp, 'w', encoding='utf-8').write(json.dumps(m, ensure_ascii=False, indent=2)+'\n'); print('置いた:', n, m['triangles'], '三角形', m['bytes'], 'バイト')
sys.exit(subprocess.run([sys.executable, os.path.join(S, json.load(open(os.path.join(S, 'style.json'), encoding='utf-8'))['web']), dst]).returncode)
