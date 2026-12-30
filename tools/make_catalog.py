#!/usr/bin/env python3
"""全素材の meta.json から catalog.md と、木のおもちゃの題材の一覧（スキルの references/daizai.md）、文書の中の件数（<!-- 自動: … --> で囲んだ所）を作り直す（手で直さない）。使い方: python3 tools/make_catalog.py"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import ROOT, botsu, metas, styles  # noqa: E402

KIND = {"fitting": "扉・額・鏡", "furniture": "家具", "lamp": "灯り", "rug": "敷物", "wall-art": "奥の壁の絵", "shelf-frame": "棚の枠", "toy-stand": "遊ぶ棚の台と駒", "gacha": "ガチャの台", "texture": "テクスチャ", "toy": "おもちゃ"}
rows, tot = [], 0
CATS = {}
for st in styles():
    with open(os.path.join(ROOT, st, "style.json"), encoding="utf-8") as f:
        CATS[st] = json.load(f).get("categories", {})
hits = {}
for dp, m in metas():
    rel = os.path.relpath(dp, ROOT)
    style = rel.split(os.sep)[0]
    tot += m["bytes"]
    cat = rel.split(os.sep)[2] if CATS[style] else ""
    if cat:
        hits.setdefault((style, cat), []).append(m)
    im = m["images"]
    keys = [k for k in ("albedo", "ao-roughness-metallic", "normal", "emission") if k in im]
    sizes = " / ".join(f"{k.split('-')[0]} {im[k]}" for k in keys) if keys else ", ".join(f"{k} {v}" for k, v in im.items())
    gen = m["generator"]["script"].replace("source/", "")
    if m["generator"].get("sculta_shape"):
        gen += "（形は " + m["generator"]["sculta_shape"].replace("source/", "") + "）"
    rows.append((style, rel.split(os.sep)[1], m, f"| [`{m['name']}`]({rel}/) | {m.get('title') or '—'} | {CATS[style].get(cat, '—')} | {style} | {KIND.get(m['kind'], m['kind'])} | {', '.join(m['rooms']) or '—'} | {m['slot']} | "
                 f"{m['triangles'] if m['triangles'] is not None else '—'} | {sizes} | {m['bytes'] / 1048576:.2f} | {m['created']} | `{gen}` | {m['app_status']} | "
                 f"{', '.join(m['adoption_cards']) or '—'} | {m['ledger']['row']} |"))
out = ["# 素材カタログ", "", "`tools/make_catalog.py` が各素材の `meta.json` から作る一覧です。**手で直さず、meta.json を直して作り直します。**",
       "「本体の台帳」は、ASOBI BOXX（仮）のアプリ本体の素材台帳の §5 の表の行番号です。画像の大きさは色（albedo）・AO/粗さ/金属（ao）・凹凸（normal）・発光（emission）の順です。",
       "", f"素材 {len(rows)} 件、合計 {tot / 1048576:.1f} MB（glb と画像。生成スクリプトは含まない）。", ""]
for st in styles():
    if CATS[st]:
        out += [f"## {st} の分け方", "", "| フォルダ | 中身 | 数 | MB | おもちゃ |", "|---|---|---|---|---|"]
        for c, label in CATS[st].items():
            g = hits.get((st, c), [])
            if not g:
                continue
            out.append(f"| [`toys/{c}/`]({st}/toys/{c}/) | {label} | {len(g)} | {sum(m['bytes'] for m in g) / 1048576:.1f} | {'、'.join(m.get('title') or m['name'] for m in g)} |")
        out.append("")
out += ["## 全部", "",
       "| 素材 | 名前 | 分け方 | スタイル | 種類 | 部屋 | 置き場 | 三角形 | 画像の大きさ | MB | 作った日 | 作り方（source/） | 本体での採用状況 | 採用カード | 本体の台帳 |",
       "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
out += [r[3] for r in rows]
out.append("")
with open(os.path.join(ROOT, "catalog.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(out))
print("catalog.md", len(rows), "件")

# ---- 文書の中の件数。README のスタイルの表と、STYLE.md のフォルダの表


def embed(path, key, lines):
    """path の <!-- 自動: key --> から <!-- /自動 --> までを書き換える。"""
    p = os.path.join(ROOT, path)
    with open(p, encoding="utf-8") as f:
        s = f.read()
    new, n = re.subn(rf"(<!-- 自動: {key} -->\n).*?(<!-- /自動 -->)", lambda k: k[1] + "\n".join(lines) + "\n" + k[2], s, flags=re.S)
    if n != 1:
        sys.exit(f"{path} に「<!-- 自動: {key} -->」と「<!-- /自動 -->」の組が 1 つ要ります（{n} 個）")
    with open(p, "w", encoding="utf-8") as f:
        f.write(new)


with open(os.path.join(ROOT, "site", "config.json"), encoding="utf-8") as f:
    LABEL = {x["dir"]: x for x in json.load(f)["styles"]}
num = {st: sum(r[0] == st for r in rows) for st in styles()}
order = [st for st in LABEL if num.get(st)] + [st for st in styles() if st not in LABEL]
embed("README.md", "スタイル", [f"全部で {len(rows)} 点です。", "", "| 種類 | 数 | 中身 |", "|---|---|---|"] + [
    f"| [{LABEL.get(st, {}).get('label', st)}]({st}/STYLE.md)<br>`{st}` | {num[st]} | {LABEL.get(st, {}).get('about', '')} |" for st in order])
for st in styles():
    if CATS[st]:
        embed(f"{st}/STYLE.md", "フォルダ", [f"全部で {num[st]} 体です。", "", "| フォルダ | 中身 | 数 |", "|---|---|---|"] + [
            f"| `{c}/` | {label} | {len(hits[(st, c)])} |" for c, label in CATS[st].items() if (st, c) in hits])

# ---- 木のおもちゃの題材の一覧。新しい体を計画するときに、かぶりを文字だけで確かめる
IRO = {"白木": "f4cfa3", "黄": "eaaa42", "橙": "e28e40", "赤": "cb6048", "桃": "d0a18b", "紫": "8f666a", "茶": "905a37", "こげ茶": "704732", "青": "7a8b9b", "水色": "b4bec2", "灰": "99a09e", "青緑": "8a9e92", "緑": "877e50", "深緑": "5d5a3a", "黄土": "c9a662", "墨": "5a5552", "黒": "3a3230", "白": "f2eadc"}


def iro(h):
    c = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    return min(IRO, key=lambda n: sum((a - int(IRO[n][i:i + 2], 16)) ** 2 for a, i in zip(c, (0, 2, 4))))


for st, cats in CATS.items():
    dest = os.path.join(ROOT, st, "skills", os.path.basename(st).lower(), "references", "daizai.md")
    if not cats or not os.path.isdir(os.path.dirname(dest)):
        continue
    text = ["# 入っている題材", "", "新しい体を考えるときに読む。`tools/make_catalog.py` が meta.json から作る（手で直さない）。1 行 = `ID|名前|型|ぽってりレベル|メイン・サブの色|特徴`。",
            "全部は読まず、近い分け方だけを見る: `grep -A40 '^## 妖怪' references/daizai.md`、名前なら `grep 'ねこ' references/daizai.md`。", ""]
    for c, label in cats.items():
        g = hits.get((st, c), [])
        if not g:
            continue
        text += [f"## {label}（{c}、{len(g)}）", ""]
        for m in g:
            with open(os.path.join(ROOT, st, "toys", c, m["name"], m["name"] + "_iro.json"), encoding="utf-8") as f:
                q = json.load(f)
            col = "・".join(dict.fromkeys(iro(q[k]) for k in ("main", "sub") if q.get(k)))
            text.append(f"{m['name']}|{m['title']}|{m['rig']}|{m.get('level') or '—'}|{col}|{m.get('tokucho') or '—'}")
        text.append("")
    with open(dest, "w", encoding="utf-8") as f:
        f.write("\n".join(text))
    print(os.path.relpath(dest, ROOT), sum(map(len, text)), "字")

    # ボツの一覧。同じ失敗を避けるために、計画のときに読む
    bad = botsu(st)
    text = ["# ボツにした題材と理由", "", "新しい体を考えるときに読む。`tools/make_catalog.py` が作る（手で直さない）。1 行 = `ID|名前|型|特徴|どこが悪いか|直すなら`。原因と良い所、設計データは `botsu/<テーマ>/<ID>/`。", ""]
    for c, label in cats.items():
        g = [m for dp, m in bad if os.path.basename(os.path.dirname(dp)) == c]
        if g:
            text += [f"## {label}（{c}、{len(g)}）", ""] + ["|".join(str(x).replace("|", "／").replace("\n", " ") for x in (m["name"], m["title"], m["rig"], m["tokucho"], m["botsu"]["warui"], m["botsu"]["naosu"])) for m in g] + [""]
    if not bad:
        text += ["まだない。", ""]
    with open(os.path.join(os.path.dirname(dest), "botsu.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(text))
    print("ボツ", len(bad), "件")
