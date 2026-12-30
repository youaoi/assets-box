# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""生成物に、著者名とライセンスを付ける。numpy も bpy も要らない。値は、このスキルの license.json だけに書く。
GLB: asset.copyright と asset.extras.license ／ _iro.json: license ／ フォルダ: <名前>_CREDITS.txt
t.build と build17.py が自動で呼ぶ。後から付け直すとき: python kenri.py <フォルダ> <名前>…
license.json の spdx か author が空なら、何も付けない"""
import json, os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
def info():
    J = json.load(open(os.path.join(HERE, '..', 'license.json'), encoding='utf-8')); return J if J.get('spdx') and J.get('author') else None
def line(J): return f"{J['style']} © {J['author']} / {J['name']} ({J['url']})"
def stamp_glb(f, J):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); rest = b[20+n:]
    j['asset']['copyright'] = line(J); j['asset'].setdefault('extras', {})['license'] = {k: J[k] for k in ('style', 'spdx', 'name', 'url', 'author', 'source')}
    t = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); t += b' '*(-len(t) % 4)
    open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 20+len(t)+len(rest))+struct.pack('<I4s', len(t), b'JSON')+t+rest)      # 形、絵、骨、動きの入った後ろの部分には触らない
def stamp(folder, name, credits=True, versions=('', '_sakka')):
    J = info()
    if not J: print('ライセンス未決: 著者名とライセンスは付けていません（license.json）'); return False
    for v in versions:
        g, i = (os.path.join(folder, name+v+e) for e in ('.glb', '_iro.json'))
        if os.path.exists(g): stamp_glb(g, J)
        if os.path.exists(i):
            d = json.load(open(i, encoding='utf-8')); d['license'] = {k: J[k] for k in ('spdx', 'url', 'author')}; json.dump(d, open(i, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    if credits: open(os.path.join(folder, name+'_CREDITS.txt'), 'w', encoding='utf-8').write(line(J)+'\n'+J['source']+'\n')
    return True
if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    for n in sys.argv[2:]: stamp(sys.argv[1], n)
