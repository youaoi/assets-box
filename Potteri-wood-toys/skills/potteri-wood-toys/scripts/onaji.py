"""通常版と作家性版で、絵のほか（形・UV・骨・動き）が同じか調べる。 python onaji.py bear.glb bear_sakka.glb"""
import json, struct, sys
def g(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); B = b[28+n:]; im = {i['bufferView'] for i in j['images']}
    data = [B[v.get('byteOffset', 0):v.get('byteOffset', 0)+v['byteLength']] for k, v in enumerate(j['bufferViews']) if k not in im]
    views = [None if k in im else {x: y for x, y in v.items() if x != 'byteOffset'} for k, v in enumerate(j['bufferViews'])]      # データの読み方。絵の大きさで変わる位置だけ除く
    return data, views, {k: j.get(k) for k in ('scene', 'scenes', 'nodes', 'meshes', 'accessors', 'skins', 'animations')}
same = g(sys.argv[1]) == g(sys.argv[2]); print('同じ' if same else '違う'); sys.exit(not same)
