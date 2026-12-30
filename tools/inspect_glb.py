#!/usr/bin/env python3
"""GLB の三角形数・部品の名前・画像の大きさを出す。使い方: python3 tools/inspect_glb.py <GLB…>"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_glb, triangles, embedded_images, png_size  # noqa: E402

for p in sys.argv[1:]:
    j, body = read_glb(p)
    imgs = embedded_images(j, body)
    parts = [n.get("name") for n in j.get("nodes", []) if "mesh" in n]
    sizes = {k: "%dx%d" % png_size(v) for k, v in imgs.items()}
    print(p, "三角形", triangles(j), "部品", parts, "画像", sizes)
