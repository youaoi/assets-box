#!/usr/bin/env python3
"""保管内容の点検（標準ライブラリだけ。再生成はしない）。使い方: python3 tools/check.py [--only <素材のフォルダ>…]
--only は、①②③と著者名の表記を、渡した素材だけで見る（CI が、変わった素材だけを取り寄せて点検するとき）。ほかの項目はいつも全部を見る。
見る物: ①meta.json の files・bytes・triangles・images が実物と一致 ②同じ名前の PNG が GLB に埋め込まれた画像と同じ中身
        ③meta の generator.script がスタイルの中にある ④.import など Godot の生成物が入っていない
        ⑤個人情報・パス・秘密情報らしい文字が、文書・スクリプト・meta に無い
        ⑥スタイルごとの LICENSE と、著者名の表記。CC0 の物が混ざっていないか（自作の物は CC0 にしない。例外は source/vendor/ の外部コードだけ）。問題があれば終了コード 1。"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import ROOT, styles, metas, read_glb, triangles, embedded_images, png_size, asset_files  # noqa: E402

errs = []
only = {os.path.abspath(p) for p in sys.argv[2:]} if sys.argv[1:2] == ["--only"] else None
pick = lambda ms: [t for t in ms if only is None or t[0] in only]  # noqa: E731


def bad(msg):
    errs.append(msg)
    print("NG", msg)


n_assets = 0
seen = {}
for dp, m in metas():
    n_assets += 1
    rel = os.path.relpath(dp, ROOT)
    style = rel.split(os.sep)[0]
    if (style, m["name"]) in seen:
        bad(f"{rel}: 同じ名前の素材がもう 1 つある {seen[(style, m['name'])]}")
    seen[(style, m["name"])] = rel
    if only is not None and dp not in only:
        continue
    files = asset_files(dp)
    if set(files) != set(m["files"]):
        bad(f"{rel}: ファイルの一覧が違う {sorted(set(files) ^ set(m['files']))}")
    for fn, sz in m["files"].items():
        p = os.path.join(dp, fn)
        if not os.path.isfile(p) or os.path.getsize(p) != sz:
            bad(f"{rel}/{fn}: 大きさが meta と違う")
    if sum(m["files"].values()) != m["bytes"]:
        bad(f"{rel}: bytes の合計が違う")
    if m["generator"]["script"] and not os.path.isfile(os.path.join(ROOT, style, m["generator"]["script"])):
        bad(f"{rel}: 生成スクリプトがスタイルの中にない {m['generator']['script']}")
    glbs = [f for f in m["files"] if f.endswith(".glb")]
    for glb in glbs:
        j, body = read_glb(os.path.join(dp, glb))
        if triangles(j) != m["triangles"]:
            bad(f"{rel}: 三角形数が違う {triangles(j)} != {m['triangles']}")
        emb = embedded_images(j, body)
        stem = glb[:-4]
        for k, data in emb.items():
            side = os.path.join(dp, f"{stem}_{k}.png")
            if os.path.isfile(side):
                with open(side, "rb") as f:
                    if f.read() != data:
                        bad(f"{rel}: {stem}_{k}.png が GLB の埋め込みと違う")
    for fn in m["files"]:
        if fn.endswith(".png"):
            with open(os.path.join(dp, fn), "rb") as f:
                w, h = png_size(f.read(32))
            key = fn[:-4]
            key = key[len(m["name"]) + 1:] if key.startswith(m["name"] + "_") else key
            if m["images"].get(key) != f"{w}x{h}":
                bad(f"{rel}/{fn}: 画像の大きさが meta と違う {w}x{h}")

# 同梱した外部コード（vendor）が無改変か
import hashlib
for st in styles():
    for dp, dn, fn in os.walk(os.path.join(ROOT, st, "source", "vendor")):
        if "SHA256SUMS" in fn:
            with open(os.path.join(dp, "SHA256SUMS"), encoding="utf-8") as f:
                for line in f:
                    h, _, name = line.strip().partition("  ")
                    if not h:
                        continue
                    p = os.path.join(dp, name)
                    if not os.path.isfile(p) or hashlib.sha256(open(p, "rb").read()).hexdigest() != h:
                        bad(f"{os.path.relpath(p, ROOT)}: 配布元の版と SHA-256 が違う（vendor は無改変で置く）")

# スタイルごとのライセンス: LICENSE がある・全体の LICENSE は置かない・著者名の表示が要るスタイルは glb と iro に表記が入っている
import json
CC0 = re.compile(r"CC0|publicdomain/zero", re.I)
for n in ("LICENSE", "LICENSE.md", "LICENSE.txt"):
    if os.path.exists(os.path.join(ROOT, n)):
        bad(f"{n}: 全体のライセンスは置かない（スタイルごとに置く）")
for st in styles():
    with open(os.path.join(ROOT, st, "style.json"), encoding="utf-8") as f:
        lic = json.load(f).get("license")
    if not lic or not os.path.isfile(os.path.join(ROOT, st, "LICENSE")):
        bad(f"{st}: style.json の license か LICENSE がない")
        continue
    if not lic["attribution_required"]:
        bad(f"{st}: 著者名の表示が要らないライセンスになっている（どのスタイルも記名必須にする）")
        continue
    with open(os.path.join(ROOT, st, lic["values"]), encoding="utf-8") as f:
        val = json.load(f)
    if (val["spdx"], val["author"]) != (lic["spdx"], lic["author"]):
        bad(f"{st}: ライセンスか著者名が style.json と {lic['values']} で違う")
    line = f"{val['style']} © {val['author']} / {val['name']} ({val['url']})"
    for dp, m in pick(metas(st)):
        for fn in m["files"]:
            p = os.path.join(dp, fn)
            if fn.endswith(".glb"):
                j = read_glb(p)[0]
                if j["asset"].get("copyright") != line:
                    bad(f"{os.path.relpath(p, ROOT)}: 著者名とライセンスの表記がない（木のおもちゃは scripts/kenri.py、ほかは tools/stamp_license.py で付ける）")
                if CC0.search(json.dumps(j, ensure_ascii=False)):
                    bad(f"{os.path.relpath(p, ROOT)}: glb の中に CC0 の表記がある")
            if fn.endswith("_iro.json"):
                with open(p, encoding="utf-8") as f:
                    if json.load(f).get("license", {}).get("spdx") != lic["spdx"]:
                        bad(f"{os.path.relpath(p, ROOT)}: license がない")

# Blender を動かすスクリプトは GPL も選べる（Blender の公式の説明に合わせた）。先頭の表記の付け忘れを見る。vendor はほかの人の物なので除く
BPY = re.compile(r"^\s*(?:from|import)\s+(?:[\w.]+\s*,\s*)*(?:bpy|bmesh|mathutils|potteri|propkit|partkit)\b", re.M)
for st in styles():
    for dp, dn, fn in os.walk(os.path.join(ROOT, st)):
        dn[:] = [d for d in dn if d not in ("vendor", "toys", "botsu", "props")]
        for f in fn:
            if f.endswith(".py"):
                with open(os.path.join(dp, f), encoding="utf-8") as fh:
                    text = fh.read()
                if BPY.search(text) and "SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later" not in text[:300]:
                    bad(f"{os.path.relpath(os.path.join(dp, f), ROOT)}: Blender を動かすスクリプトの先頭に、SPDX の 2 行がない（ほかのスクリプトから写す）")
    if not os.path.isfile(os.path.join(ROOT, st, "LICENSE-GPL-3.0.txt")):
        bad(f"{st}: LICENSE-GPL-3.0.txt がない")

# CC0 の物が混ざっていないか。文書は説明で CC0 に触れるので、ライセンスを決めるファイルと meta.json だけを見る
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d != ".git" and not (d == "vendor" and os.path.basename(dp) == "source")]
    for f in fn:
        if re.search(r"licen[sc]e|copying|cc0", f, re.I) and f.endswith((".json", ".txt", ".md")) or f in ("LICENSE", "COPYING"):
            with open(os.path.join(dp, f), encoding="utf-8", errors="replace") as fh:
                text = fh.read()
            if CC0.search(text if f.endswith(".json") else text[:300]):
                bad(f"{os.path.relpath(os.path.join(dp, f), ROOT)}: CC0 のライセンスが置いてある（自作の物は CC0 にしない。外部の素材は置かない）")
for dp, m in metas():
    rel = os.path.relpath(dp, ROOT)
    own = {k: v for k, v in m.items() if k != "generator"} | {"generator": {k: v for k, v in m["generator"].items() if k != "base_code"}}
    if CC0.search(json.dumps(own, ensure_ascii=False)):
        bad(f"{rel}/meta.json: CC0 の表記がある")
    if m["origin"] != "own":
        bad(f"{rel}/meta.json: 自作（own）でない物が入っている {m['origin']!r}")
    with open(os.path.join(ROOT, rel.split(os.sep)[0], "style.json"), encoding="utf-8") as f:
        spdx = json.load(f)["license"]["spdx"]
    if not any(fn.endswith(".glb") for fn in m["files"]) and m.get("license", {}).get("spdx") != spdx:
        bad(f"{rel}/meta.json: 画像だけの素材に license がない（tools/stamp_license.py で付ける）")

# Godot の生成物・秘密らしい物
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d != ".git"]
    for f in fn:
        if f.endswith((".import", ".uid", ".env", ".pem", ".key", ".p12")) or f in (".DS_Store",):
            bad(f"入れない物: {os.path.relpath(os.path.join(dp, f), ROOT)}")

# 個人情報・パスらしい文字（文書・スクリプト・meta）
PAT = re.compile(r"(/Users/|/Volumes/|/home/|C:\\Users|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}|gho_|ghp_|github_pat_|sk-[A-Za-z0-9]{10,}|AKIA[0-9A-Z]{12,})")
OK_EMAIL = re.compile(r"@users\.noreply\.github\.com$")
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d != ".git"]
    for f in fn:
        if f.endswith((".md", ".py", ".json", ".sculta", ".txt", ".js", ".css", ".html", ".sh", ".yml", ".yaml", ".svg")) and os.path.join(dp, f) != os.path.abspath(__file__):
            with open(os.path.join(dp, f), encoding="utf-8", errors="replace") as fh:
                for i, line in enumerate(fh, 1):
                    for mt in PAT.finditer(line):
                        if OK_EMAIL.search(mt.group(0)):
                            continue
                        bad(f"{os.path.relpath(os.path.join(dp, f), ROOT)}:{i}: 個人情報・パスらしい文字 {mt.group(0)!r}")

print(f"素材 {n_assets} 件" + (f"のうち {len(only)} 件の中身を点検" if only is not None else "") + f"（スタイル {styles()}）、問題 {len(errs)} 件")
sys.exit(1 if errs else 0)
