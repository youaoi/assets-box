"""GLB の中の画像を、Godot が取り出すのと同じ名前（<GLB の名前>_<画像の名前>.png）で横に置く。
`.import` を先に用意した素材では Godot が画像を取り出さないので、焼き直したときはこれを使う。使い方: python3 unpack_png.py <GLB…>"""
import json, struct, sys
for p in sys.argv[1:]:
    b = open(p, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j, body = json.loads(b[20:20 + n]), b[28 + n:]
    for im in j["images"]:
        v = j["bufferViews"][im["bufferView"]]
        o = v.get("byteOffset", 0)
        open("%s_%s.png" % (p[:-4], im["name"]), "wb").write(body[o:o + v["byteLength"]])
        print(p[:-4] + "_" + im["name"])
