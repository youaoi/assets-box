#!/usr/bin/env python3
"""glb に、著者名とライセンスを書き込む（標準ライブラリだけ）。値は <スタイル>/style.json の license.values が指す license.json だけに書く。
asset.copyright と asset.extras.license だけを変え、形と画像の入った後ろの部分（BIN）には触らない。init_meta.py が取り込みのときに自動で呼ぶ。
後から付け直すとき: python3 tools/stamp_license.py aboxx-game-kits（スタイルの全素材。meta.json の files・bytes も直す）
画像だけの素材は glb がないので、meta.json の license に書く。
木のおもちゃは、スキルの scripts/kenri.py が同じことをする。"""
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import ROOT, metas  # noqa: E402


def values(style):
    """著者名の表示が要るスタイルなら license.json の中身、要らないスタイルなら None"""
    with open(os.path.join(ROOT, style, "style.json"), encoding="utf-8") as f:
        lic = json.load(f)["license"]
    if not lic["attribution_required"]:
        return None
    with open(os.path.join(ROOT, style, lic["values"]), encoding="utf-8") as f:
        return json.load(f)


def stamped(b, v):
    """glb のバイト列に表記を付けて返す"""
    n = struct.unpack("<I", b[12:16])[0]
    j, rest = json.loads(b[20:20 + n]), b[20 + n:]
    j["asset"]["copyright"] = f"{v['style']} © {v['author']} / {v['name']} ({v['url']})"
    j["asset"].setdefault("extras", {})["license"] = {k: v[k] for k in ("style", "spdx", "name", "url", "author", "source")}
    t = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode()
    t += b" " * (-len(t) % 4)
    return struct.pack("<4sII", b"glTF", 2, 20 + len(t) + len(rest)) + struct.pack("<I4s", len(t), b"JSON") + t + rest


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    v = values(sys.argv[1])
    if not v:
        sys.exit(f"{sys.argv[1]} は著者名の表示が要らないスタイルです")
    for dp, m in metas(sys.argv[1]):
        for fn in m["files"]:
            if fn.endswith(".glb"):
                p = os.path.join(dp, fn)
                with open(p, "rb") as f:
                    b = stamped(f.read(), v)
                with open(p, "wb") as f:
                    f.write(b)
                m["files"][fn] = len(b)
        if not any(fn.endswith(".glb") for fn in m["files"]):
            m["license"] = {k: v[k] for k in ("style", "spdx", "name", "url", "author", "source")}
        m["bytes"] = sum(m["files"].values())
        with open(os.path.join(dp, "meta.json"), "w", encoding="utf-8") as f:
            f.write(json.dumps(m, ensure_ascii=False, indent=2) + "\n")
        print("付けた:", m["name"])
