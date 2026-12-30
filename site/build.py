#!/usr/bin/env python3
"""素材のカタログサイトを作る。使い方: python3 site/build.py --out <出力フォルダ（リポジトリの外）>
元にするのは、素材の実物と、すでにある記録だけ。サイト用の一覧は別に持たない。
  名前・置き場     … 素材の meta.json          分け方の名前と順・三角形の上限 … スタイルの style.json
  絵・形・数えた値 … 素材の web/（表示用の軽い版。スタイルの style.json の web に書いた道具が、取り込みのときに作る） ライセンスと著者名             … style.json の license.values（license.json）
  動きと骨タイプの日本語名 … references/rig.md  色替えの12色                   … references/paint.md の §7
素材が増えると、一覧にも素材のページにも自動で増える。載せるスタイルと題名は site/config.json で決める（書き方は site/README.md）。
  --only a,b           指定した素材だけを作る（確認用）"""
import argparse
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
from urllib.parse import quote, urlsplit

SITE = os.path.dirname(os.path.abspath(__file__))
SHARE = os.path.join("..", ".github", "images", "share.jpg")     # 一覧を共有したときの絵。tools/narabi.py が作る
sys.path[:0] = [SITE, os.path.join(os.path.dirname(SITE), "tools")]
from _common import ROOT, botsu, metas, styles  # noqa: E402
import action  # noqa: E402
from gacha import KARUI, PX, WEB, daishi  # noqa: E402

FONT = "https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@500;700;800&display=swap"
SHORT = "素材カタログ"      # ホーム画面と、共有したときの題名に付ける短い名前
ICONS = ["icon.svg", "favicon.ico", "icon-180.png", "icon-192.png", "icon-512.png", "icon-mask-512.png"]      # tools/icons.py が作る
GROUND, GROUND_BOTSU = "#efede8", "#dddcd8"       # 地の色。assets/style.css の --ground と同じ
SMALL = 288        # 一覧の小さい絵の幅。4・5 個並びのスマホは、こちらで足りる
VERSIONS = [("_sakka", "作家性版"), ("", "通常版")]     # 先頭が既定（ゲームで使う方）
SKILL_REF = os.path.join(ROOT, "Potteri-wood-toys", "skills", "potteri-wood-toys", "references")
esc = html.escape


def load(*p):
    with open(os.path.join(*p), encoding="utf-8") as f:
        return json.load(f)


def text(*p):
    with open(os.path.join(*p), encoding="utf-8") as f:
        return f.read()


def file_hash(*names):
    h = hashlib.sha256()
    for n in names:
        with open(os.path.join(SITE, n), "rb") as f:
            h.update(f.read())
    return h.hexdigest()[:12]


def collect(cfg):
    """載せる素材とスタイルの一覧。順番は config の styles → 分け方（style.json の categories か、config の groups）→ 名前。"""
    items, shelves = [], []
    for st in cfg["styles"]:
        style = load(ROOT, st["dir"], "style.json")
        lic = load(ROOT, st["dir"], style["license"]["values"])
        cats, groups = style.get("categories"), st.get("groups") or {}
        names = cats or groups                                  # categories はフォルダ、groups は meta.json の kind で分ける。"" は「分けない」
        shelf = {"id": st["dir"], "label": st["label"], "lic": lic, "names": names}
        for dp, m in metas(st["dir"]):
            rel = os.path.relpath(dp, ROOT).replace(os.sep, "/")
            g = rel.split("/")[2] if cats else "" if "" in groups else m["kind"]
            if g not in names:
                sys.exit(f"{rel}: 分け方 {g!r} の日本語名がありません。{st['dir']}/style.json の categories か、site/config.json の groups に足してください")
            items.append({"id": m["name"], "rel": rel, "title": m["title"], "tokucho": m.get("tokucho", ""), "style": st["dir"], "group": g, "theme": names[g], "rig": m.get("rig"), "files": m["files"],
                          "limit": style["limits"]["triangles_max"], "lic": lic, "unit": st.get("unit"), "skins": m.get("skins") or {}, "rooms": [(st.get("rooms") or {}).get(r, r) for r in m["rooms"]]})
        shelves.append(shelf)
    seen = {}
    for t in items:
        if not re.fullmatch(r"[a-z0-9_-]+", t["id"]) or not re.fullmatch(r"[a-z0-9_-]*", t["group"]):
            sys.exit(f"{t['rel']}: ID か分け方に使えない文字があります（英小文字・数字・_ - だけ）: {t['id']!r} {t['group']!r}")
        if t["id"] in seen:
            sys.exit(f"ID が重なっています: {t['rel']} と {seen[t['id']]}")
        seen[t["id"]] = t["rel"]
    order = {(h["id"], g): (i, k) for i, h in enumerate(shelves) for k, g in enumerate(h["names"])}
    items.sort(key=lambda t: (order[t["style"], t["group"]], t["rel"].split("/")[-1] if t["unit"] else t["rel"]))
    for n in sorted(set(styles()) - {h["id"] for h in shelves}):
        print(f"注意: スタイル {n} は載せていません。載せるときは site/config.json の styles に足してください")
    return items, shelves


def collect_botsu(cfg, items, shelves):
    """ボツの一覧。全体の一覧・件数・catalog.json には入れない。直して採用した体（同じ ID か、saiyou に書いた ID）と互いにつなぐ。"""
    out, byid = [], {t["id"]: t for t in items}
    lines = dict(re.findall(r"^(\d+)\. (.+)$", text(SKILL_REF, "kansa.md"), re.M))      # 1 枚で見るときの線
    for h in shelves:
        style = load(ROOT, h["id"], "style.json")
        for dp, m in botsu(h["id"]):
            rel = os.path.relpath(dp, ROOT).replace(os.sep, "/")
            g, b = rel.split("/")[2], m["botsu"]
            if not re.fullmatch(r"[a-z0-9_]+", m["name"]) or g not in style["categories"]:
                sys.exit(f"{rel}: ID か分け方が決まりに外れています")
            t = {"id": m["name"], "rel": rel, "title": m["title"], "tokucho": m.get("tokucho", ""), "style": h["id"], "group": g, "theme": style["categories"][g], "rig": m["rig"], "files": m["files"], "limit": style["limits"]["triangles_max"],
                 "lic": h["lic"], "unit": None, "skins": {}, "rooms": [], "dir": "botsu", "botsu": b, "kijun": [lines.get(str(k), str(k)) for k in b.get("kijun", [])], "after": byid.get(b.get("saiyou") or m["name"])}
            if t["after"]:
                t["after"].setdefault("before", []).append(t)
            out.append(t)
    return out


def collect_gacha(items, shelves):
    """ガチャの台紙の一覧。素材の件数と catalog.json には入れない。台紙のないテーマは、何も出ないだけ。"""
    out, byid = [], {t["id"]: t for t in items}
    for h in shelves:
        for c, d, ng, _note in daishi(h["id"]):
            if ng:
                sys.exit(f"{h['id']}/gacha-daishi/{c}: " + "、".join(ng))
            g = {"id": c, "title": h["names"][c], "rel": f"{h['id']}/gacha-daishi", "style": h["id"], "tai": [byid[x] for x in d["tai"] if x in byid], "maru": d["maru"], "bytes": d["bytes"], "key": d["png"][:10], "lic": h["lic"]}
            out.append(g)
            for t in items:
                if t["style"] == h["id"] and t["group"] == c:
                    t["gacha"] = g
    return out


def groups_of(items, h):
    """スタイルの中で、素材がある分け方だけを (id, 名前, 素材) で返す。"""
    out = [(g, name, [t for t in items if t["style"] == h["id"] and t["group"] == g]) for g, name in h["names"].items()]
    return [x for x in out if x[2]]


# ---- 見た目 ----

def mix(a, b, k):
    return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - k) + int(b[i:i + 2], 16) * k):02x}" for i in (0, 2, 4))


def paper(main):
    """札の地の色。体のメインの色を淡くする。白い体は地に溶けるので、灰みの緑に置く。"""
    luma = sum(int(main[i:i + 2], 16) * w for i, w in ((0, .3), (2, .59), (4, .11))) / 255
    return mix(main, "cfd9d6" if luma > .8 else "f4f3ef", .72)


def mb(n):
    return f"{n / 1048576:.1f}\u00a0MB" if n >= 1000 * 1024 else f"{max(1, round(n / 1024))}\u00a0KB"


def page(cfg, title, desc, body, up, v, base="", path="", image=None, scripts=(), cls="", share="", index=True):
    """1 ページ分の HTML。path は base からの場所、image は (base からの場所, 幅, 高さ, 代わりの文)、share は共有したときの題名（なければ title）。"""
    m = lambda k, val, a="property": f'<meta {a}="{k}" content="{esc(str(val))}">'  # noqa: E731
    og = [m("og:type", "website"), m("og:site_name", cfg["title"]), m("og:locale", "ja_JP"), m("og:title", share or title), m("og:description", desc)]
    if base and image:
        og += [f'<link rel="canonical" href="{esc(base + path)}">', m("og:url", base + path)]
        src, w, h, alt = image
        og += [m("og:image", base + src), m("og:image:width", w), m("og:image:height", h), m("og:image:alt", alt), m("twitter:card", "summary_large_image" if w > h else "summary", "name")]
    if not index:
        og.append(m("robots", "noindex", "name"))
    if "list.js" in scripts:        # 前に選んだ並ぶ数を、描く前に当てる（保存が使えない環境では 3 個並びのまま）
        og.append("<script>try{const n=localStorage.getItem('assets-box:cols');if(/^[2-5]$/.test(n))document.documentElement.dataset.n=n}catch{}</script>")
    js = "".join(f'<script type="module" src="{up}assets/{s}?v={v}"></script>\n' for s in scripts)
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{chr(10).join(og)}
<meta name="theme-color" content="{GROUND_BOTSU if cls == "botsu" else GROUND}">
<link rel="icon" href="{up}assets/favicon.ico?v={v}" sizes="32x32">
<link rel="icon" href="{up}assets/icon.svg?v={v}" type="image/svg+xml" sizes="any">
<link rel="apple-touch-icon" href="{up}assets/icon-180.png?v={v}">
<link rel="manifest" href="{up}manifest.webmanifest">
<meta name="apple-mobile-web-app-title" content="{esc(SHORT)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{esc(FONT)}">
<link rel="stylesheet" href="{up}assets/style.css?v={v}">
{js}</head>
<body{f' class="{cls}"' if cls else ""}>
{body}
</body>
</html>
"""


def size_words(size, unit):
    """[幅, 高さ, 奥行き] を、(短い書き方, 長い書き方) にする。平たい物は厚みを省く。cm は実物の寸法、px は棚の画面での大きさ（1 = 100px）。"""
    w, h, d = (max(1, round(v * 100)) for v in size)
    if h < .03 * max(w, d):
        axis = [("幅", w), ("奥行き", d)]
    elif d < .06 * max(w, h):
        axis = [("幅", w), ("高さ", h)]
    else:
        axis = [("幅", w), ("奥行き", d), ("高さ", h)]
    return "×".join(str(v) for _n, v in axis) + f"\u00a0{unit}", "、".join(f"{n} {v}" for n, v in axis) + f" {unit}"


def dims(t):
    """大きさ: [(部品の名前, 短い, 長い)]。木のおもちゃは、置く所で大きさが変わるので書かない。"""
    return [(p["name"], *size_words(p["size"], t["unit"])) for p in t["data"].get("parts", [])] if t["unit"] else []


def cols():
    """並ぶ数の切り替え。スマホの幅では選んだ数がそのまま並び、広い画面では絵の大きさが変わる（style.css の --n と --w）。"""
    out = ""
    for n in range(2, 6):
        s = (26 - (n - 1) * 2) / n
        dots = "".join(f'<rect x="{i * (s + 2):.1f}" y="{y}" width="{s:.1f}" height="8" rx="1.5"/>' for y in (0, 10) for i in range(n))
        out += f'<button type="button" data-n="{n}" aria-pressed="{"true" if n == 3 else "false"}" aria-label="{n}個並び"><b>{n}</b><svg viewBox="0 0 26 18" preserveAspectRatio="xMidYMin slice" aria-hidden="true">{dots}</svg></button>'
    return f'<div class="cols" role="group" aria-label="並べる数">{out}</div>'


def ku(s):
    """文の切れ目で折り返す。1 文が入らない幅では、読点の後ろで折り返す。"""
    box = lambda x: f'<span class="ku">{x}</span>'  # noqa: E731
    return "".join(box("".join(box(esc(k)) for k in re.findall("[^、]+、?", b))) for b in re.findall("[^。]+。?", s))


def badge(t):
    """一覧の絵の角の印。押すと動く物は三角、状態を切り替えられるだけの物は切り替えの形。"""
    if not t.get("act"):
        return ""
    moves = "actions" in t["act"]
    d = '<path d="M9 6.5v11l9-5.500z" fill="currentColor" stroke="none"/>' if moves else '<rect x="3.500" y="7.500" width="17" height="9" rx="4.500"/><circle cx="16" cy="12" r="1.800" fill="currentColor"/>'
    return f'<b class="act"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">{d}</svg><i class="hide">{"動きあり" if moves else "状態の切り替えあり"}</i></b>'


def card(t, up, eager=False):
    size = dims(t)
    sub = f'<small>{esc(size[0][1])}</small>' if len(size) == 1 else ""
    key = " ".join([t["theme"], *t["rooms"]])
    at = t.get("dir", "items")
    if at == "botsu":
        sub, key = f'<small class="why">{esc(t["botsu"]["warui"])}</small>', " ".join([key, *t["botsu"].get("kensa", []), *t["kijun"], *(t["botsu"][k] for k in ("warui", "genin", "naosu", "yoi"))])
    src = f'{up}{at}/{t["id"]}/thumb'
    small = f' srcset="{src}_s.webp?v={t["key"]} {SMALL}w, {src}.webp?v={t["key"]} 480w" sizes="(max-width: 560px) 32vw, 220px"' if t.get("small") else ""
    return (f'<li class="card" data-id="{t["id"]}" data-key="{esc(key)}"><a href="{up}{at}/{t["id"]}/" style="--paper:{t["paper"]}">'
            f'<img src="{up}{at}/{t["id"]}/thumb.webp?v={t["key"]}"{small} alt="" width="480" height="480"{"" if eager else " loading=lazy"} decoding="async">'
            f'{badge(t)}<span>{esc(t["title"])}{sub}</span></a></li>')


def mini(g, up):
    """見出しの横に置く、台紙の小さい絵。"""
    return f'<a class="mini" href="{up}gacha/{g["id"]}/" aria-label="{esc(g["title"])}のガチャの台紙"><img src="{up}gacha/{g["id"]}/{"mini" if g.get("small") else "l"}.webp?v={g["key"]}" alt="" width="168" height="168" loading="lazy" decoding="async"><span><i>ガチャの</i>台紙</span></a>'


def gacha_card(g, up):
    src, q = f'{up}gacha/{g["id"]}/', f'?v={g["key"]}'
    small = f' srcset="{src}s.webp{q} 360w, {src}m.webp{q} 720w, {src}l.webp{q} {WEB}w" sizes="(max-width: 560px) 32vw, 220px"' if g.get("small") else ""
    return (f'<li class="card dai" data-id="{g["id"]}" data-key="{esc(" ".join(["ガチャ 台紙", *(t["title"] for t in g["tai"])]))}"><a href="{src}"><img src="{src}{"s" if g.get("small") else "l"}.webp{q}"{small} alt="" width="360" height="360" loading=lazy decoding="async">'
            f'<span>{esc(g["title"])}<small>{esc(g["maru"])}</small></span></a></li>')


def credit_line(lic):
    return f"{lic['style']} © {lic['author']} / {lic['name']} ({lic['url']})"


def lic_link(lic):
    return f'<a rel="license" href="{esc(lic["url"])}deed.ja">{esc(lic["name"])}</a>'


# 保存のボタンに添える絵（自作。飾りなので読み上げない）。下向きの矢印が、受け皿に入る形。線の太さと大きさは、下のコピーの絵とそろえる
SAVE = ('<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M12 4v10.5M7.5 10.5L12 15l4.5-4.5M4 15.5v2A2.5 2.5 0 0 0 6.5 20h11a2.5 2.5 0 0 0 2.5-2.5v-2"/></svg>')
# コピーのボタンの絵（自作）。重なった 2 枚の四角、できたときのチェック、できなかったときの「！」。どれを出すかは css が決める
COPY = ('<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<g class="i0"><rect x="9" y="9" width="11" height="11" rx="2.5"/><path d="M5.5 15A1.5 1.5 0 0 1 4 13.5v-7A2.5 2.5 0 0 1 6.5 4h7A1.5 1.5 0 0 1 15 5.5"/></g>'
        '<path class="i1" d="M5 12.5l4.7 4.7L19.5 7"/><path class="i2" d="M12 5v8.5M12 18.5v.01"/></svg>')


def snippet(what, label, text_):
    """コピーして使う文の枠。右上にコピーのボタンが付く（assets/copy.js）。"""
    return (f'<div class="snip"><p><b>{esc(label)}</b><button type="button" data-copy="{what}" aria-label="{esc(label)}をコピー" title="コピー">{COPY}</button><span class="said" role="status"></span></p>'
            f'<pre id="{what}">{esc(text_)}</pre></div>')


def footer(shelves, eg=True):
    lics = {}
    for h in shelves:
        lics.setdefault((h["lic"]["name"], h["lic"]["author"]), h["lic"])
    rows = "".join(f"<li>© {esc(x['author'])} / {lic_link(x)}</li>" for x in lics.values())
    more = f'<p>{"素材ごとの1行は、それぞれの素材のページにあります。" if len(shelves) > 1 else ""}</p>' + snippet("credit", f"{shelves[0]['label']}の表記", credit_line(shelves[0]["lic"])) if eg else ""
    return f'<footer><ul>{rows}</ul><p>使うときは、著者名とライセンスを表示してください。</p>{more.replace("<p></p>", "")}</footer>'


def index_page(cfg, items, shelves, v, base, bad=0, gacha=()):
    def chip(kind, k, label, n, on, small=""):
        return f'<button type="button" data-{kind}="{k}" aria-pressed="{"true" if on else "false"}"><b>{esc(label)}</b> <small>{esc(small) + " " if small else ""}{n}</small></button>'
    tabs = chip("style", "", "すべて", len(items), True, "全部で")
    chips, secs, n = "", [], 0
    for h in shelves:
        gs = groups_of(items, h)
        mine = sum(len(g[2]) for g in gs)
        tabs += chip("style", h["id"], h["id"], mine, False, h["label"])
        if any(g["style"] == h["id"] for g in gacha):
            tabs += chip("style", "gacha", "ガチャの台紙", f"{sum(g['style'] == h['id'] for g in gacha)}枚", False)
        if len(gs) > 1:
            chips += f'<div class="chips" role="group" aria-label="{esc(h["label"])}の分け方" data-for="{h["id"]}" hidden>' + chip("theme", "", "すべて", mine, True) + "".join(
                chip("theme", g, name, len(ts), False) for g, name, ts in gs) + "</div>"
        body = []
        for g, name, ts in gs:
            cards = []
            for t in ts:
                cards.append(card(t, "", eager=n < 8))
                n += 1
            sid = f'h-{h["id"]}-{g}'
            body.append(f'<section data-theme="{g}" aria-labelledby="{sid}"><div class="sec"><h3 id="{sid}">{esc(name)}</h3>{mini(ts[0]["gacha"], "") if ts[0].get("gacha") else ""}</div><ul class="shelf">{"".join(cards)}</ul></section>')
        secs.append(f'<div class="kind" data-style="{h["id"]}"><header><h2>{esc(h["label"])}</h2><p><a href="https://github.com/{cfg["repository"]}/tree/{cfg["branch"]}/{h["id"]}">{esc(h["id"])}</a> © {esc(h["lic"]["author"])} / {lic_link(h["lic"])}</p></header>{"".join(body)}</div>')
    if gacha:       # 「すべて」には出さず、ボタンを押したときだけ出す
        secs.append(f'<div class="kind" data-style="gacha" hidden><header><h2>ガチャの台紙</h2><p>木のおもちゃを、テーマごとに1枚にまとめた正方形の絵です。© {esc(gacha[0]["lic"]["author"])} / {lic_link(gacha[0]["lic"])}</p></header>'
                    f'<section data-theme="" aria-label="ガチャの台紙"><ul class="shelf dais">{"".join(gacha_card(g, "") for g in gacha)}</ul></section></div>')
    body = f"""<header class="top">
<h1>{esc(cfg["title"])}</h1>
<p>{ku(cfg["lead"])}</p>
{f'<p><a href="botsu/">ボツのカタログ（{bad}点）</a></p>' if bad else ""}
</header>
<search class="find">
<div class="chips tabs" role="group" aria-label="スタイル">{tabs}</div>
<div class="look"><label class="q"><span class="hide">名前や種類で探す</span><input type="search" id="q" placeholder="名前や種類で探す" autocomplete="off" enterkeyhint="search"></label>{cols()}</div>
{chips}
</search>
<main>
<p id="found" class="found" role="status" hidden></p>
{chr(10).join(secs)}
</main>
{footer(shelves)}"""
    return page(cfg, cfg["title"], cfg["lead"], body, "", v, base, "", (f"assets/share.jpg?v={file_hash(SHARE)}", 1200, 630, f"木のおもちゃ11体の並びと、「{cfg['title']}」の題名"), ["list.js", "copy.js"])


def botsu_page(cfg, items, bad, shelves, v, base):
    """ボツだけのカタログ。絞り込みは全体の一覧と同じ list.js（スタイルの切り替えがない形）。"""
    themes = list(dict.fromkeys((t["group"], t["theme"]) for t in bad))
    chip = lambda k, label, n, on: f'<button type="button" data-theme="{k}" aria-pressed="{"true" if on else "false"}"><b>{esc(label)}</b> <small>{n}</small></button>'  # noqa: E731
    chips = chip("", "すべて", len(bad), True) + "".join(chip(g, name, sum(t["group"] == g for t in bad), False) for g, name in themes)
    secs = "".join(f'<section data-theme="{g}" aria-labelledby="h-{g}"><h3 id="h-{g}">{esc(name)}</h3><ul class="shelf">{"".join(card(t, "../") for t in bad if t["group"] == g)}</ul></section>' for g, name in themes)
    lead = "採用しなかった体と、その理由です。直して使えるように、設計データも残しています。"
    body = f"""<div class="bar"><a href="../">素材カタログ（{len(items)}点）</a></div>
<header class="top">
<h1>ボツのカタログ</h1>
<p>{ku(lead)}</p>
</header>
<search class="find">
<div class="look"><label class="q"><span class="hide">名前や理由で探す</span><input type="search" id="q" placeholder="名前や理由で探す" autocomplete="off" enterkeyhint="search"></label>{cols()}</div>
<div class="chips" role="group" aria-label="テーマ" data-for="">{chips}</div>
</search>
<main>
<p id="found" class="found" role="status" hidden></p>
<div class="kind" data-style="">{secs}</div>
</main>
{footer(shelves)}"""
    img = (f"botsu/share.jpg?v={bad[0]['key']}", 1200, 630, "ボツになった木のおもちゃの並び") if bad[0].get("share") else (f"botsu/{bad[0]['id']}/thumb.webp", 480, 480, bad[0]["title"])
    return page(cfg, f'ボツのカタログ｜{cfg["title"]}', lead, body, "../", v, base, "botsu/", img, ["list.js", "copy.js"], "botsu", f"ボツのカタログ｜{SHORT}", index=False)


def why_section(t):
    """ボツの理由。書き方は tools/botsu.py。"""
    b = t["botsu"]
    hit = "".join(f"<li>{esc(x)}</li>" for x in [*t["kijun"], *(f"機械の検査で落ちた: {x}" for x in b.get("kensa", []))])
    rows = "".join(f"<dt>{label}</dt><dd>{esc(b[k])}</dd>" for k, label in (("warui", "どこが悪いか"), ("genin", "原因"), ("naosu", "直すなら"), ("yoi", "そのまま使える所")))
    after = f'<p class="link"><a href="../../items/{t["after"]["id"]}/">直して採用した「{esc(t["after"]["title"])}」を見る</a></p>' if t["after"] else ""
    return f'<section class="whybox"><h2>ボツの理由<small>{esc(b["date"])}</small></h2><dl>{rows}</dl><h3>当たった基準</h3><ul>{hit}</ul>{after}</section>'


def swatches(z, label, colors, paints):
    if not any(c.get(z) for c in colors.values()):
        return ""
    b = f'<button type="button" data-c="" aria-pressed="true"><i data-own="{z}"></i>もとの色</button>' + "".join(
        f'<button type="button" data-c="{h}" aria-pressed="false"><i style="background:#{h}"></i>{esc(n)}</button>' for n, h in paints)
    return (f'<div class="paint" data-zone="{z}" role="group" aria-labelledby="p-{z}"><h3 id="p-{z}">{label}</h3><div class="sw">{b}</div>'
            f'<label class="free"><input type="color" value="#{next(iter(colors.values())).get(z, "888888")}">好きな色で試す</label></div>')


def toy_parts(t, words):
    """木のおもちゃ: 仕上げ・動き・色を替えられる。(3D に渡す値, 操作, つくり, 主なファイル, ほかのファイルの名前)"""
    d, q, fl = t["data"], f"?v={t['key']}", t["files"]
    vers = [(k, label) for k, label in VERSIONS if k in d["colors"]]
    moves = [c for c in words["moves"] if c in d["clips"]] + [c for c in d["clips"] if c not in words["moves"] and c != "stand"]
    data = {"model": "model.glb.gz" + q, "view": [38, 9], "ground": True, "first": vers[0][0],
            "versions": {k: {"base": f"base{k}.webp{q}", "zone": f"zone{k}.webp{q}", "colors": d["colors"][k]} for k, _ in vers}}
    mv = "".join(f'<button type="button" data-k="{c}" aria-pressed="false">{esc(words["moves"].get(c, c))}</button>' for c in moves)
    ctrl = segment("仕上げ", vers) + (f'<section><h2>動き</h2><div class="moves" id="moves">{mv}</div></section>' if moves else "") + (
        f'<section><h2>色</h2>{swatches("main", "メイン", d["colors"], words["paints"])}{swatches("sub", "サブ", d["colors"], words["paints"])}'
        '<div class="two"><button type="button" id="rand">おまかせ</button><button type="button" id="reset">もとの色に戻す</button></div></section>')
    rig = words["rigs"].get(t["rig"], "") if d["bones"] else ""
    facts = [("三角形", f'{d["triangles"]:,}<small>上限 {t["limit"]:,}</small>'),
             ("骨", f'{d["bones"]}<small>{esc(rig)}</small>' if d["bones"] else "なし"),
             ("動き", f'{len(d["clips"])}<small>立ち姿を含む</small>' if d["clips"] else "なし"),
             ("絵の大きさ", f'{d["texture"]}<small>px 四方</small>')]
    glbs = [(f"{t['id']}{k}.glb", label) for k, label in vers if f"{t['id']}{k}.glb" in fl]
    big = [(f, label if len(glbs) > 1 else "3Dモデル") for f, label in glbs]
    PART = {"base": "木目と陰影の絵", "zone": "塗る場所の地図", "iro": "元の色の値"}

    def name(f):
        kind = re.sub(r"\.\w+$", "", f).split("_")[-1]
        return ("作家性版" if "_sakka" in f else "通常版") + "の" + PART.get(kind, kind)
    if "sekkei.json" in fl:
        big.append(("sekkei.json", "設計データ"))
    return data, ctrl, facts, big, name, "色替えに使う絵と値"


def prop_parts(t):
    """家具・小物・ゲームの素材: 大きさを見せる。色ちがいは、ある物だけ。"""
    d, q, fl = t["data"], f"?v={t['key']}", t["files"]
    PART = {"albedo": "色の絵", "ao-roughness-metallic": "陰・粗さ・金属の絵", "normal": "凹凸の絵", "emission": "光る所の絵", "flat": "2D の絵", "still": "2D の止め絵", "2d": "2D の部品の位置", "timing": "時刻と色の表", "mihon": "見本の絵", "action.json": "動きと状態の設定",
            **{f"{k}{i}": f"2D の部品（{v}{i}）" for k, v in (("ball", "玉"), ("star", "星"), ("streamer", "紙テープ")) for i in range(1, 10)}}
    skins = [(s, t["skins"].get(s, s)) for s in d.get("skins", [])]

    def name(f):
        own, kind = f.rsplit(".", 1)[0].rsplit("_", 1) if "_" in f else ("", f)
        return PART.get(kind, kind) + (f"（{t['skins'][own]}）" if own in t["skins"] else "")
    tex = d["texture"].split("x")
    facts = [("絵の大きさ", f'{tex[0] if tex[0] == tex[1] else "×".join(tex)}<small>{"px 四方" if tex[0] == tex[1] else "px"}</small>')]
    if d["form"] == "image":
        return None, "", facts, [(f, "絵") for f in fl], name, ""
    data = {"model": "model.glb.gz" + q, "view": d["view"], "ground": d["ground"], "first": "", "unit": t["unit"], "maps": {k: f"{k}.webp{q}" for k in d["maps"]},
            "versions": {s: {"albedo": f"albedo{'-' + s if s else ''}.webp{q}"} for s, _ in skins}}
    facts.insert(0, ("三角形", f'{d["triangles"]:,}<small>上限 {t["limit"]:,}</small>'))
    if t.get("act"):
        ctrl = act_parts(t, data, skins)
        if d.get("moves"):
            facts.insert(1, ("動き", f'{len(d["moves"])}<small>{esc("・".join(x["name"] for a in t["act"]["actions"] for x in (a, a.get("back")) if x))}</small>'))
        return data, ctrl, facts, [(t["id"] + ".glb", "3Dモデル")], name, "材質の絵と設定" if "action.json" in fl else "材質の絵"
    return data, segment("色ちがい", skins), facts, [(t["id"] + ".glb", "3Dモデル")], name, "材質の絵"


def act_parts(t, data, skins):
    """動きと状態の設定（action.json）を 3D に渡す値に足し、切り替えの操作を返す。動きのボタンは、3D の枠の中に出す（item_page）。"""
    act, q = t["act"], f"?v={t['key']}"
    if "stage" in act:
        return stage_parts(t, data)
    out = {k: act[k] for k in ("actions", "states", "clear", "front") if k in act}
    if "attach" in act:
        out["attach"] = {}
        for k, a in act["attach"].items():
            x = t["with"][a["id"]]
            at, xq = f"../{x['id']}/", f"?v={x['key']}"
            out["attach"][k] = {**{c: a[c] for c in ("to", "at", "tilt") if c in a}, "model": f"{at}model.glb.gz{xq}", "arm": f"{at}arm.webp{xq}",
                                "albedo": [f"{at}albedo{'-' + s if s else ''}.webp{xq}" for s in a.get("skins", [""])]}
    ctrl = ""
    if "states" in act:
        ctrl = '<section><h2>状態</h2><div class="seg" id="states">' + "".join(f'<button type="button" data-i="{i}" aria-pressed="{"false" if i else "true"}">{esc(x["name"])}</button>' for i, x in enumerate(act["states"])) + "</div></section>"
    data["act"] = out
    if "picture" not in act:
        return ctrl + segment("色ちがい", skins)
    # 差し替える絵: 選べる絵の一覧は、台紙。同じシリーズの色ちがいがあれば、本体の色も替える
    out["picture"] = {"part": act["picture"]["part"]}
    own = {g["id"]: f"{t['id']}-{g['id'].replace('_', '-')}" for g in t["pics"]}
    ids, first = dict(skins), act["picture"]["first"]
    data["first"], colored = first, any(s in ids for s in own.values())
    data["versions"] = {g["id"]: {"albedo": f"albedo{'-' + own[g['id']] if own[g['id']] in ids else ''}.webp{q}", "pic": f"../../gacha/{g['id']}/l.webp?v={g['key']}"} for g in t["pics"]}
    return ctrl + segment("シリーズ", [(g["id"], g["title"]) for g in t["pics"]], first, "選ぶと、台紙と本体の色が替わります。" if colored else "選ぶと、台紙が替わります。本体の色は1つです。")


def stage_parts(t, data):
    """開封の演出（action.json の stage）: 開け方の 3 つと、カプセルと、景品のおもちゃを、1 つの枠で流す（assets/stage.js）。"""
    st = t["act"]["stage"]
    kinds, cap, prizes = [t["with"][x] for x in st["kinds"]], t["with"][st["capsule"]], [t["with"][x] for x in st["prizes"]]
    at = lambda x, f: f"../{x['id']}/{f}?v={x['key']}"  # noqa: E731
    skin = lambda x: {s[len(x["id"]) + 1:]: at(x, f"albedo-{s}.webp") for s in x["data"]["skins"] if s}  # noqa: E731
    names = {x["id"]: x["title"].split("（")[-1].rstrip("）") for x in kinds}
    data["act"] = {"actions": t["act"]["actions"], "stage": {
        "js": f"../../assets/stage.js?v={file_hash('assets/stage.js')}", "poses": st["poses"], "timing": {x["id"]: load(ROOT, x["rel"], x["id"] + "_timing.json") for x in kinds},
        "kinds": [{"id": x["id"], "name": names[x["id"]], "first": x is t, "model": at(x, "model.glb.gz"), "albedo": skin(x)} for x in kinds],
        "capsule": {"model": at(cap, "model.glb.gz"), "arm": at(cap, "arm.webp"), "albedo": skin(cap)},
        "prizes": [{"title": x["title"], "model": at(x, "model.glb.gz"), "base": at(x, "base_sakka.webp"), "zone": at(x, "zone_sakka.webp"), "colors": x["data"]["colors"]["_sakka"]} for x in prizes]}}
    pick = "".join(f'<button type="button" data-i="{i}" aria-pressed="{"false" if i + 1 else "true"}">{esc(n)}</button>' for i, n in enumerate(["おまかせ"] + [x["title"] for x in prizes], -1))
    return (segment("開け方", [(k, n) for k, n in names.items()] + [("*", "3つ並べて")], t["id"], "開く時刻は3つとも同じです。")
            + f'<section><h2>景品</h2><p>おまかせは、開けるたびに替わります。カプセルの色、光の回る向き、景品のしぐさも順に替わります。</p><div class="seg" id="prize">{pick}</div></section>')


def segment(label, vers, first=None, note=""):
    first = first or (vers[0][0] if vers else "")
    seg = "".join(f'<button type="button" data-v="{k}" aria-pressed="{"true" if k == first else "false"}">{esc(name)}</button>' for k, name in vers)
    return f'<section><h2>{label}</h2>{f"<p>{note}</p>" if note else ""}<div class="seg" id="ver">{seg}</div></section>' if len(vers) > 1 else ""


ZOOM = '''<div class="zoom"><button type="button" id="zin" aria-label="拡大">＋</button><button type="button" id="zout" aria-label="縮小">−</button><button type="button" id="zre" aria-label="向きと大きさを戻す">戻す</button></div>'''


def item_page(cfg, t, items, shelf, words, v, base):
    d, up = t["data"], "../../"
    repo, br, q = cfg["repository"], cfg["branch"], f"?v={t['key']}"
    acts = "".join(f'<button type="button" data-i="{i}">{esc(a["name"])}</button>' for i, a in enumerate(t.get("act", {}).get("actions", [])))
    raw = lambda f: f"https://github.com/{repo}/raw/{br}/{t['rel']}/{f}"  # noqa: E731
    data, ctrl, facts, big, name, rest_label = prop_parts(t) if "form" in d else toy_parts(t, words)
    fl, size = t["files"], dims(t)
    note = "棚の画面に置いたときの大きさです。実物の寸法ではありません。" if t["unit"] == "px" else ""
    sized = f'<section><h2>大きさ</h2><ul class="size">{"".join(f"<li>{f"<b>{esc(n)}</b>" if n else ""}{esc(x)}</li>" for n, _s, x in size)}</ul>{f"<p>{note}</p>" if note else ""}</section>' if size else ""
    main_dl = "".join(f'<a class="dl sv" href="{esc(raw(f))}">{SAVE}<b>{lab}</b><span>{f.rsplit(".", 1)[1].upper()} {mb(fl[f])}</span></a>' for f, lab in big)
    rest = [f'<li><a href="{esc(raw(f))}">{esc(f)}</a> <span>{esc(name(f))}、{mb(fl[f])}</span></li>' for f in sorted(set(fl) - {f for f, _ in big})]
    more = f'<details><summary>{rest_label}（{len(rest)}個）</summary><ul class="rest">{"".join(rest)}</ul></details>' if rest else ""
    same = [x for x in items if x["style"] == t["style"] and x["group"] == t["group"]]
    i = same.index(t)
    near = [same[(i + k) % len(same)] for k in range(1, min(len(same), 7))]
    line = credit_line(t["lic"])
    bad = t.get("dir") == "botsu"
    path = f"{'botsu' if bad else 'items'}/{t['id']}/"
    one = len(groups_of(items, shelf)) < 2
    link = f'{up}?style={t["style"]}' + ("" if one else f'&amp;theme={t["group"]}')
    back = f'<a href="{up}?style={t["style"]}">{esc(shelf["label"])}の一覧</a>'
    before = "".join(f'<p><a href="{up}botsu/{x["id"]}/">ボツになった前の版（{esc(x["botsu"]["date"])}）</a></p>' for x in t.get("before", []))
    if bad:
        back, link = f'<a href="{up}botsu/">ボツのカタログ</a>', f'{up}botsu/?theme={t["group"]}'
    rooms = "".join(f'<a href="{up}?style={t["style"]}&amp;q={quote(r)}">{esc(r)}の部屋</a>' for r in t["rooms"])
    if data:
        show = "stage" in t.get("act", {})
        stage = f"""<div class="stage{" acts" if acts else ""}{" show" if show else ""}" id="stage"><img class="poster" src="thumb.webp{q}" alt="{esc(t["title"])}" width="480" height="480">
<canvas id="cv" tabindex="0" role="img" aria-label="{esc(t["title"])}の3D。{"押すか Enter キーで、カプセルが開きます" if show else "矢印キーで回し、＋と−のキーで拡大と縮小ができます"}"></canvas>
{'<p class="ruler" id="ruler" aria-hidden="true" hidden><i></i><span></span></p>' if t["unit"] and not show else ""}
<p class="cap" id="cap" role="status">3Dを読み込んでいます</p>
{'' if show else ZOOM}{f'<div class="actbar" id="acts">{acts}</div>' if acts else ""}</div>"""
    else:
        stage = f'<div class="stage flat"><img src="image.webp{q}" alt="{esc(t["title"])}"></div>'
    body = f"""<header class="bar">{back}</header>
<main class="item" style="--paper:{t["paper"]}">
{stage}
<div class="panel">
<div class="name">{'<p><b class="stamp">ボツ</b></p>' if bad else ""}<h1>{esc(t["title"])}</h1><p><a href="{link}">{esc(t["theme"])}</a>{rooms} <code>{t["id"]}</code></p>{before}</div>
{why_section(t) if bad else ""}
{sized}
<div class="play">
{ctrl}
</div>
<section><h2>つくり</h2><dl class="facts">{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in facts)}</dl></section>
<section><h2>ライセンス</h2><p>{lic_link(t["lic"])}、著者名は {esc(t["lic"]["author"])} です。使うときは次の1行を表示してください。色や形を変えたときは、「一部改変」と書き添えれば十分です。</p>
{snippet("credit", "表記", line)}</section>
<section><h2>ファイル</h2><div class="dls">{main_dl}</div>
{more}
<p><a href="https://github.com/{repo}/tree/{br}/{t["rel"]}">GitHub のフォルダを開く</a></p>
{"" if bad or t.get("gacha") else cli_part(cfg, same, items)}</section>
</div>
</main>
{f'<section class="near" aria-labelledby="near"><div class="sec"><h2 id="near">{"ほかのボツ: " if bad else "ほかの"}{esc(t["theme"])}</h2>{mini(t["gacha"], up) if t.get("gacha") else ""}</div><ul class="shelf">{"".join(card(x, up) for x in near)}</ul></section>' if near else ""}
{footer([shelf], False)}
<script type="application/json" id="data">{json.dumps(data, ensure_ascii=False).replace("<", chr(92) + "u003c")}</script>"""
    what = t["tokucho"].rstrip("。") or "大きさは" + "、".join(f"{n}{x}" for n, _s, x in size) if t["tokucho"] or size else ""
    todo = "採用しなかった理由も載せています。" if bad else "動きと色替えを試して、そのままダウンロードできます。" if data and "form" not in d and len(d["clips"]) > 1 else f"「{t['act']['actions'][0]['name']}」を押すと、動きを見られます。" if t.get("act", {}).get("actions") else "3Dで回して見て、そのままダウンロードできます。" if data else "そのままダウンロードできます。"
    desc = f'{shelf["label"]}「{t["title"]}」（{t["theme"]}）。{what + "。" if what else ""}{todo}{t["lic"]["name"]} © {t["lic"]["author"]}'
    name = t["title"] + ("（ボツ）" if bad else "")
    img = (f"{path}share.jpg{q}", 1200, 630, f'{t["title"]}の絵') if t.get("share") else (f"{path}thumb.webp{q}", 480, 480, f'{t["title"]}の絵')
    return page(cfg, f'{name}｜{cfg["title"]}', desc, body, up, v, base, path, img, ["item.js", "copy.js"], "botsu" if bad else "", f"{name}｜{SHORT}", index=not bad)


def git(*a):
    r = subprocess.run(["git", "-C", ROOT, "-c", "core.quotepath=off", *a], capture_output=True, text=True)
    return r.stdout.strip() if not r.returncode else ""


def disk(p):
    """web/ と meta.json の大きさ（png と glb は、置いていない CI でも同じ数になるように、記録から数える）。"""
    return sum(os.path.getsize(os.path.join(dp, f)) for dp, _dn, fn in os.walk(os.path.join(ROOT, p)) for f in fn if not f.endswith((".glb", ".png")))


def cli_part(cfg, ts, items, g=None):
    """そのカテゴリだけを、履歴なしで取るコマンド。1 つのフォルダにまとまっているカテゴリはフォルダを、色ごとのフォルダに散っているカテゴリ（家具など）は素材を 1 つずつ書く。"""
    folder, style = os.path.dirname(ts[0]["rel"]), ts[0]["style"]
    whole = {t["id"] for t in items if os.path.dirname(t["rel"]) == folder} == {t["id"] for t in ts}
    name = ts[0]["group"] if not whole else style if os.path.basename(folder) == "toys" else os.path.basename(folder)
    paths = [folder] if whole else [t["rel"] for t in ts]
    end = ([f'"{g["rel"]}/**/{g["id"]}.*"'] if g else []) + [f'"{style}/LICENSE*"']
    cmd = f"git clone --depth 1 --filter=blob:none --sparse https://github.com/{cfg['repository']}.git {name}\ngit -C {name} sparse-checkout set --no-cone {' '.join(paths + end)}"
    size = sum(sum(t["files"].values()) + disk(t["rel"]) for t in ts) + (g["bytes"] + os.path.getsize(os.path.join(ROOT, g["rel"], KARUI, g["id"] + ".webp")) if g else 0)
    text_ = f"""<p>「{esc(ts[0]["theme"])}」の{len(ts)}{"体" if style.startswith("Potteri") else "点"}{"と台紙" if g else ""}だけを、履歴なしで <code>{esc(name)}</code> フォルダに取ります。約{max(1, round(size / 1048576))}&nbsp;MB。Git 2.35 以上が要ります。中の <code>.git</code> は、消しても使えます。</p>
{snippet("cli", "コマンド", cmd)}"""
    return f'<section><h2>コマンドで取る</h2>{text_}</section>' if g else f'<details><summary>このカテゴリをコマンドで取る（{len(ts)}{"体" if style.startswith("Potteri") else "点"}）</summary>{text_}</details>'


def zip_part(cfg, g):
    """台紙のページの「まとめて保存」。zip は置かず、中身の一覧だけを書く（まとめるのは assets/zip.js）。
    取り寄せ先は、組み立てたときのコミットに固定する。あとから main が変わっても、大きさの合わない物や新旧の混ざった物にならない。"""
    lic = f"{g['style']}/LICENSE"
    karui = f"{g['rel']}/{KARUI}/{g['id']}.webp"
    files = [[f"{g['rel']}/{g['id']}.png", g["bytes"], f"{g['id']}.png"], [karui, os.path.getsize(os.path.join(ROOT, karui)), f"{g['id']}_{KARUI}.webp"], [lic, os.path.getsize(os.path.join(ROOT, lic)), "LICENSE.txt"]]
    for t in g["tai"]:
        sakka = any("_sakka" in f for f in t["files"])
        files += [[f"{t['rel']}/{f}", n, f"{t['id']}/{f}", *([1] if sakka and "_sakka" not in f else [])] for f, n in sorted(t["files"].items())]
    known = set(git("ls-files", g["style"]).splitlines())
    lost = [f[0] for f in files if known and f[0] not in known and not os.path.isfile(os.path.join(ROOT, f[0]))]
    if lost:
        sys.exit(f"gacha/{g['id']}: zip に入れるファイルがありません: {lost[:5]}")
    readme = "\r\n".join([f"{g['title']}（ガチャの台紙 {g['maru']}）", "", f"{g['id']}.png  台紙（{PX}×{PX}）", f"{g['id']}_{KARUI}.webp  ゲームに入れる軽い台紙（{WEB}×{WEB}）", *(f"{t['id']}/  {t['title']}" for t in g["tai"]), "",
                          "ファイルの種類", "  _sakka が付く物  作家性版（縫い目などの飾り付き）。付かない物は通常版", "  .glb  3Dモデル（絵、骨、16の動き入り）。これだけで使えます", "  _base.png・_zone.png・_iro.json  色を替えるときに使う絵と値", "",
                          "使うときの表記", "  " + credit_line(g["lic"]), "  色や形を変えたときは、「一部改変」と書き添えてください。くわしくは LICENSE.txt", "", f"https://github.com/{cfg['repository']}", ""])
    data = {"base": f"https://raw.githubusercontent.com/{cfg['repository']}/{git('rev-parse', 'HEAD') or cfg['branch']}/", "name": f"gacha_{g['id']}", "readme": readme, "files": files}
    size = lambda every: sum(f[1] for f in files if every or len(f) < 4)  # noqa: E731
    about = lambda n: f"約{n / 1048576:.0f}\u00a0MB"  # noqa: E731
    return f"""<section id="zip" class="zip" data-state="idle"><h2>まとめて保存</h2>
<p>台紙と、載っているおもちゃ{len(g["tai"])}体のファイルを、1つの zip にまとめます。</p>
<div class="dls"><button type="button" class="dl sv" data-zip="sakka">{SAVE}<b>作家性版だけ</b><span>ゲームで使う分<br>{about(size(False))}</span></button><button type="button" class="dl sv" data-zip="all">{SAVE}<b>全部</b><span>通常版も入る<br>{about(size(True))}</span></button></div>
<p id="zipsay" role="status"></p>
<progress id="zipbar" aria-label="集めた量" hidden></progress>
<button type="button" id="zipstop" hidden>やめる</button>
<a id="zipsave" class="dl sv" hidden>{SAVE}<b>zipを保存</b></a>
<noscript><p>まとめて保存するには、JavaScript が要ります。</p></noscript>
<script type="application/json" id="zipdata">{json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", chr(92) + "u003c")}</script></section>"""


def gacha_page(cfg, g, gacha, shelf, v, base):
    """台紙 1 枚のページ。大きく見て、保存して、載っているおもちゃへ行ける。"""
    up, q, path = "../../", f"?v={g['key']}", f"gacha/{g['id']}/"
    repo, br, n = cfg["repository"], cfg["branch"], len(g["tai"])
    near = [x for x in gacha if x is not g and x["style"] == g["style"]]
    i = [x for x in gacha if x["style"] == g["style"]].index(g)
    near = near[i:] + near[:i]
    body = f"""<header class="bar"><a href="{up}?style=gacha">ガチャの台紙の一覧</a></header>
<main class="item gacha">
<div class="sheet"><img src="l.webp{q}" alt="{esc(g["title"])}のガチャの台紙。{esc("、".join(t["title"] for t in g["tai"]))}が載っています" width="{WEB}" height="{WEB}"></div>
<div class="panel">
<div class="name"><h1>{esc(g["title"])}</h1><p>ガチャの台紙 {esc(g["maru"])}</p></div>
<section><h2>ファイル</h2><div class="dls"><a class="dl sv" href="https://github.com/{repo}/raw/{br}/{g["rel"]}/{g["id"]}.png">{SAVE}<b>台紙を保存</b><span>PNG {PX}×{PX}、{mb(g["bytes"])}</span></a></div></section>
{zip_part(cfg, g)}
{cli_part(cfg, g["tai"], g["tai"], g)}
<section><h2>ライセンス</h2><p>{lic_link(g["lic"])}、著者名は {esc(g["lic"]["author"])} です。使うときは次の1行を表示してください。</p>
{snippet("credit", "表記", credit_line(g["lic"]))}</section>
</div>
</main>
<section class="near" aria-labelledby="on"><h2 id="on">載っているおもちゃ（{n}体）</h2><ul class="shelf">{"".join(card(t, up) for t in g["tai"])}</ul></section>
{f'<section class="near" aria-labelledby="near"><h2 id="near">ほかの台紙</h2><ul class="shelf dais">{"".join(gacha_card(x, up) for x in near[:6])}</ul></section>' if near else ""}
{footer([shelf], False)}"""
    img = (f"{path}share.jpg{q}", 1200, 630, f'{g["title"]}のガチャの台紙') if g.get("small") else (f"{path}l.webp{q}", WEB, WEB, f'{g["title"]}のガチャの台紙')
    desc = f'木のおもちゃ「{g["title"]}」{g["maru"]}を1枚にまとめた、正方形のガチャの台紙です。{"、".join(t["title"] for t in g["tai"][:5])}など。{g["lic"]["name"]} © {g["lic"]["author"]}'
    return page(cfg, f'{g["title"]}のガチャの台紙｜{cfg["title"]}', desc, body, up, v, base, path, img, ["zip.js", "copy.js"], share=f'{g["title"]}のガチャの台紙｜{SHORT}')


def lost_page(cfg, v, base, has):
    """404 のページ。どの深さの場所でも出るので、絵やリンクは公開先の先頭から書く。"""
    top = urlsplit(base).path or "/"
    pic = f'<p><img src="{top}items/{has}/thumb.webp" alt="" width="240" height="240"></p>' if has else ""
    body = f"""<main class="lost">
{pic}
<h1>ページが見つかりません</h1>
<p>{ku("場所が変わったか、なくなったようです。")}</p>
<p><a class="dl" href="{top}">素材カタログを開く</a></p>
</main>"""
    return page(cfg, f'ページが見つかりません｜{cfg["title"]}', "このページは見つかりませんでした。素材カタログから探してください。", body, top, v, index=False)


def outside(out, cfg, items, base, gacha=()):
    """ホーム画面用の名札（manifest）、サイトマップ、robots.txt。ボツのカタログは検索に出さないので、サイトマップにも入れない。"""
    icons = [{"src": f"assets/icon-{n}.png", "sizes": f"{n}x{n}", "type": "image/png", "purpose": "any"} for n in (192, 512)] + [{"src": "assets/icon-mask-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]
    with open(os.path.join(out, "manifest.webmanifest"), "w", encoding="utf-8") as f:       # 場所は、このファイルから見た書き方。/assets-box/ の下でもずれない
        json.dump({"name": cfg["title"], "short_name": SHORT, "description": cfg["lead"], "lang": "ja", "id": "./", "start_url": "./", "scope": "./", "display": "minimal-ui",
                   "background_color": GROUND, "theme_color": GROUND, "icons": icons}, f, ensure_ascii=False, indent=1)
    if base:
        with open(os.path.join(out, "sitemap.xml"), "w", encoding="utf-8") as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                    + "".join(f"<url><loc>{esc(base + p)}</loc></url>\n" for p in [""] + [f"items/{t['id']}/" for t in items] + [f"gacha/{g['id']}/" for g in gacha]) + "</urlset>\n")
        with open(os.path.join(out, "robots.txt"), "w", encoding="utf-8") as f:
            f.write(f"User-agent: *\nAllow: /\nSitemap: {base}sitemap.xml\n")


def check_pages(out, items, base, gacha=()):
    """全ページで、題名・説明・共有の絵がそろい、絵とアイコンが実在するかを見る。外れたら組み立てを止める。"""
    bad, seen = [], {}
    need = ["og:type", "og:site_name", "og:locale", "og:title", "og:description"] + (["og:url", "og:image", "og:image:width", "og:image:height", "og:image:alt", "twitter:card"] if base else [])
    here = lambda u: os.path.join(out, *u[len(base):].split("?")[0].split("/"))  # noqa: E731
    try:
        from PIL import Image
    except ImportError:
        Image = None
    for dp, _dn, fn in os.walk(out):
        for x in fn:
            if not x.endswith(".html"):
                continue
            s, rel = text(dp, x), os.path.relpath(os.path.join(dp, x), out).replace(os.sep, "/")
            meta = {k: html.unescape(val) for k, val in re.findall(r'<meta (?:property|name)="([^"]+)" content="([^"]*)">', s)}
            title = html.unescape(re.search(r"<title>(.*?)</title>", s).group(1))
            if title in seen:
                bad.append(f"{rel}: 題名が {seen[title]} と同じ")
            seen[title] = rel
            bad += [f"{rel}: {k} がない" for k in ["description"] + (need if rel != "404.html" else []) if not meta.get(k)]
            if ("noindex" in meta.get("robots", "")) != (rel == "404.html" or rel.startswith("botsu/")):
                bad.append(f"{rel}: 検索に出すかどうかが決まりと違う")
            if base and rel != "404.html" and meta.get("og:image"):
                p = here(meta["og:image"])
                if not meta["og:image"].startswith(base) or not os.path.isfile(p):
                    bad.append(f"{rel}: 共有の絵が実在しない {meta['og:image']}")
                elif Image:
                    with Image.open(p) as im:
                        if [str(n) for n in im.size] != [meta["og:image:width"], meta["og:image:height"]]:
                            bad.append(f"{rel}: 共有の絵の大きさが {im.size} で、書いた値と違う")
                if meta["og:url"] + "index.html" != base + rel:
                    bad.append(f"{rel}: og:url が場所と違う {meta['og:url']}")
            pres, btns = re.findall(r'<pre id="([^"]+)"', s), re.findall(r'data-copy="([^"]+)"', s)     # コピーして使う文の枠には、必ずボタンが付く
            if s.count("<pre") != len(pres) or sorted(pres) != sorted(btns) or len(set(pres)) != len(pres) or (pres and "copy.js" not in s) or s.count(COPY) != len(btns) or re.search(r"<button[^>]*data-copy[^>]*>[^<]", s) or "https://creativecommons.org/licenses/by-sa/4.0/)" in re.sub(r"<pre.*?</pre>|<script.*?</script>", "", s, flags=re.S):
                bad.append(f"{rel}: コピーして使う文に、コピーのボタンがない")
            if len(re.findall(r'<(?:a|button)[^>]*(?:class="dl[^>]*/raw/|data-zip=|id="zipsave")[^>]*>', s)) != s.count(SAVE) or s.count(SAVE) != s.count('class="dl sv"'):
                bad.append(f"{rel}: 保存のボタンに、保存の絵がない")
    for g in gacha:             # 台紙から載っている体へ、体と見出しから台紙へ、互いにつながっているか
        s = text(out, "gacha", g["id"], "index.html")
        bad += [f"gacha/{g['id']}: {t['id']} へのリンクがない" for t in g["tai"] if f'href="../../items/{t["id"]}/"' not in s]
        bad += [f"gacha/{g['id']}/{n} がない" for n in ("l.webp", *(("s.webp", "m.webp", "mini.webp", "share.jpg") if g.get("small") else ())) if not os.path.isfile(os.path.join(out, "gacha", g["id"], n))]
        bad += [f"一覧から gacha/{g['id']} へのリンクが足りない" for _ in [0] if text(out, "index.html").count(f'href="gacha/{g["id"]}/"') != 2]
    bad += [f"assets/{n} がない" for n in ICONS if not os.path.isfile(os.path.join(out, "assets", n))]
    bad += [f"manifest の {i['src']} がない" for i in load(out, "manifest.webmanifest")["icons"] if not os.path.isfile(os.path.join(out, i["src"]))]
    if base and text(out, "sitemap.xml").count("<loc>") != len(items) + len(gacha) + 1:
        bad.append("サイトマップの件数が違う")
    if bad:
        sys.exit("ページの点検で外れた所があります:\n  " + "\n  ".join(bad[:20]))
    print(f"ページの点検 {len(seen)} 件、題名・説明・共有の絵・アイコンよし")


def web_key(d):
    """web/ の中身の印。元のファイルが同じでも、変換の仕方が変われば、アドレスも変わる（古い控えが使われない）。"""
    h = hashlib.sha256()
    for f in sorted(os.listdir(d)):
        with open(os.path.join(d, f), "rb") as fh:
            h.update(hashlib.sha256(fh.read()).digest())
    return h.hexdigest()[:10]


def check_web(t):
    """web.json の値は、そのまま HTML と JS に入る。形が外れた物は、組み立てを止める。"""
    d, hexc = t["data"], re.compile(r"[0-9a-f]{6}")
    if "form" in d:
        ids = d.get("skins", []) + d.get("maps", [])
        good = d["form"] in ("pbr", "image") and hexc.fullmatch(d["tone"]) and isinstance(d["triangles"], int) and re.fullmatch(r"\d+x\d+", d["texture"]) and re.fullmatch(r"[0-9a-f]+", d["source"]) \
            and all(re.fullmatch(r"[a-z0-9_-]*", x) for x in ids) and all(isinstance(x, (int, float)) for x in d.get("view", [])) and isinstance(d.get("ground", True), bool) \
            and all(isinstance(x, (int, float)) for p in d.get("parts", []) for x in p["size"])
        return None if good else sys.exit(f"{t['rel']}/web/web.json: 値の形が決まりに外れています")
    ok = all(re.fullmatch(r"\w+", c) for c in d["clips"]) and d["colors"]
    for c in d["colors"].values():
        ok = ok and all(hexc.fullmatch(c[k]) for k in ("main", "sub", "wood", "fixed", "under") if k in c and c[k]) \
            and all(isinstance(c[k], (int, float)) for k in ("scale", "cover") if k in c)
    ok = ok and all(isinstance(d[k], int) for k in ("triangles", "bones", "texture")) and re.fullmatch(r"[0-9a-f]+", d["source"])
    if not ok:
        sys.exit(f"{t['rel']}/web/web.json: 値の形が決まりに外れています（動き・色・数・source）")


def pictures(out, ts, gacha=()):
    """一覧用の小さい絵と、共有したときに出る横長の絵（share.jpg）を作る（Pillow がある所だけ。ないときは、いつもの絵を使う）。"""
    try:
        from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
    except ImportError:
        print("注意: Pillow がないので、一覧用の小さい絵と、共有用の横長の絵を作りません")
        return

    def share(dest, ims, paper, botsu):
        """1200×630 のまん中に並べる。1 体なら、正方形に切られても全身が残る大きさにする。"""
        im = Image.new("RGB", (1200, 630), paper)
        for k, i in enumerate(ims):
            i = i.crop(i.getbbox())
            z = min(600 / i.width, 510 / i.height, 1.3) if len(ims) == 1 else min(270 / i.width, 300 / i.height)
            i = i.resize((round(i.width * z), round(i.height * z)), Image.LANCZOS)
            im.paste(i, (round(600 + (k - (len(ims) - 1) / 2) * 286 - i.width / 2), 325 - i.height // 2 if len(ims) == 1 else 480 - i.height), i)
        if botsu:                   # ボツのカタログの上に付く、斜めのしま
            d = ImageDraw.Draw(im)
            d.rectangle((0, 0, 1200, 26), fill="#9a3b2c")
            for x in range(-60, 1240, 60):
                d.polygon([(x, 26), (x + 26, 0), (x + 56, 0), (x + 30, 26)], fill="#f1d7cf")
        im.save(dest, "jpeg", quality=84, optimize=True, progressive=True)
    for g in gacha:
        d = os.path.join(out, "gacha", g["id"])
        im = Image.open(os.path.join(d, "l.webp")).convert("RGB")
        for n, px, q in (("m", 720, 78), ("s", 360, 76), ("mini", 168, 76)):
            im.resize((px, px), Image.LANCZOS).save(os.path.join(d, n + ".webp"), "webp", quality=q, method=6)
        # 共有の絵: 台紙を切らずにまん中へ置き、左右は台紙をぼかして暗くした物で埋める
        back = ImageEnhance.Brightness(im.crop((0, im.width * 19 // 80, im.width, im.width * 61 // 80)).resize((1200, 630)).filter(ImageFilter.GaussianBlur(28))).enhance(.7)
        back.paste(im.resize((630, 630), Image.LANCZOS), (285, 0))
        back.save(os.path.join(d, "share.jpg"), "jpeg", quality=84, optimize=True, progressive=True)
        g["small"] = True
    bad = [t for t in ts if t.get("dir")]
    load_ = lambda t: Image.open(os.path.join(out, t.get("dir", "items"), t["id"], "thumb.webp")).convert("RGBA")  # noqa: E731
    if bad:
        share(os.path.join(out, "botsu", "share.jpg"), [load_(t) for t in bad[:4]], GROUND_BOTSU, True)
    for t in ts:
        d = os.path.join(out, t.get("dir", "items"), t["id"])
        im = load_(t)
        im.resize((SMALL, SMALL), Image.LANCZOS).save(os.path.join(d, "thumb_s.webp"), "webp", quality=80, alpha_quality=70, method=6)
        share(os.path.join(d, "share.jpg"), [im], t["paper"], bool(t.get("dir")))
        t["small"] = t["share"] = True


def fonts(out):
    """使う字だけのフォントを頼む形に、全ページの読み込み先を書き換える。字は毎回、出来上がったページと画面の言葉（js）から集めるので、素材が増えても欠けない。
    検索の欄に打つ、ほかの字は、端末の丸ゴシックで出る。"""
    pages, use = [], {chr(c) for c in range(32, 127)} | {"\u00a0", "\u3000"}
    for dp, _dn, fn in os.walk(out):
        pages += [os.path.join(dp, x) for x in fn if x.endswith(".html")]
        for x in fn:
            if x.endswith((".html", ".js")):
                s = text(dp, x)
                use |= set(s if x.endswith(".js") else html.unescape("".join(re.findall(r'placeholder="([^"]*)"', s)) + re.sub(r"<[^>]+>", "", s.split("<body", 1)[1])))    # 画面に出る字だけ
    use = "".join(sorted(c for c in use if c >= " "))
    url = FONT + "&text=" + quote(use, safe="")
    if len(url) > 15000:           # Google が 15,394 字の URL まで返すのを確かめた（2026-12-30）
        print("注意: 使う字が多くて 1 回で頼めないので、フォントは全部の字を読む形にします")
        return
    for p in pages:
        s = text(p)
        with open(p, "w", encoding="utf-8") as f:
            f.write(s.replace(f'href="{esc(FONT)}"', f'href="{esc(url)}"'))
    print(f"フォントの字 {len(use)} 種類")


def words():
    """画面の言葉は、スキルの表から読む（同じ物を 2 か所に持たない）。表が読めなければ止める。"""
    rig, paint = text(SKILL_REF, "rig.md"), text(SKILL_REF, "paint.md")
    w = {"moves": {k: re.sub(r"（.*?）", "", n).strip() for k, n in re.findall(r"\| `(\w+)` \| ([^|]+?) (?=\|)", rig)},
         "rigs": dict(re.findall(r"^\| `(\w+)` (\S+) \|", rig, re.M)),
         "paints": [(n, h) for _i, n, h in sorted(((int(i), n, h) for i, n, h in re.findall(r"\| (\d+) \| (\S+) \| ([0-9a-f]{6}) (?=\|)", paint)))]}
    if len(w["moves"]) < 10 or len(w["paints"]) < 6 or not w["rigs"]:
        sys.exit(f"references/rig.md か paint.md の表が読めません（動き {len(w['moves'])}、骨タイプ {len(w['rigs'])}、色 {len(w['paints'])}）")
    first = ["joy", "bow", "wave"]
    w["moves"] = {k: w["moves"][k] for k in first + [k for k in w["moves"] if k not in first] if k in w["moves"]}
    return w


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="")
    ap.add_argument("--base-url", default="", help="公開先の URL。共有したときの絵と正規の URL に使う")
    a = ap.parse_args()
    cfg = load(SITE, "config.json")
    items, shelves = collect(cfg)
    bad = collect_botsu(cfg, items, shelves)
    gacha = [] if a.only else collect_gacha(items, shelves)
    if a.only:
        items = [t for t in items if t["id"] in a.only.split(",")]
    shelves = [h for h in shelves if any(t["style"] == h["id"] for t in items)]
    lost = [t["rel"] for t in items + bad if not os.path.isfile(os.path.join(ROOT, t["rel"], "web", "web.json"))]
    if lost:
        sys.exit("表示用（web/）がない素材があります。python3 tools/refresh_meta.py で作れます: " + " ".join(lost))
    out = os.path.abspath(a.out)
    if (out + os.sep).startswith(ROOT + os.sep):
        sys.exit("--out はリポジトリの外にしてください")
    if os.path.isdir(out) and os.listdir(out) and not os.path.isfile(os.path.join(out, "catalog.json")):
        sys.exit(f"{out} は、このサイトの出力フォルダではないようです（空のフォルダを指定してください）")
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(os.path.join(out, "items"))
    if bad:
        os.makedirs(os.path.join(out, "botsu"))
    v, w = file_hash("assets/style.css", "assets/list.js", "assets/item.js", "assets/stage.js", "assets/zip.js", "assets/copy.js", *("assets/" + n for n in ICONS)), words()
    for t in items + bad:
        t["data"] = load(ROOT, t["rel"], "web", "web.json")
        check_web(t)
        t["key"] = web_key(os.path.join(ROOT, t["rel"], "web"))
        t["paper"] = paper(t["data"].get("tone") or next(iter(t["data"]["colors"].values()))["main"])
        dest = os.path.join(out, t.get("dir", "items"), t["id"])
        shutil.copytree(os.path.join(ROOT, t["rel"], "web"), dest, ignore=shutil.ignore_patterns("web.json"))
    byid = {t["id"]: t for t in items}
    for t in items:
        act = action.read(os.path.join(ROOT, t["rel"])) if "form" in t["data"] else {}
        st = act.get("stage", {})
        need = [a["id"] for a in act.get("attach", {}).values()] + st.get("kinds", []) + ([st["capsule"]] if st else []) + st.get("prizes", [])
        if act and all(x in byid for x in need) and (gacha or "picture" not in act):      # 一部だけを組み立てるときは、相手がそろった素材にだけ付ける
            t["act"], t["with"], t["pics"] = act, {x: byid[x] for x in need}, gacha
        if st:
            t["unit"] = ""                                         # 画面いっぱいの光の板なので、実物の寸法はない
    for g in gacha:
        os.makedirs(os.path.join(out, "gacha", g["id"]))
        shutil.copy(os.path.join(ROOT, g["rel"], KARUI, g["id"] + ".webp"), os.path.join(out, "gacha", g["id"], "l.webp"))
    pictures(out, items + bad, gacha)
    base = a.base_url.rstrip("/") + "/" if a.base_url else ""
    for t in items + bad:
        with open(os.path.join(out, t.get("dir", "items"), t["id"], "index.html"), "w", encoding="utf-8") as f:
            f.write(item_page(cfg, t, bad if t.get("dir") else items, next(h for h in shelves if h["id"] == t["style"]), w, v, base))
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(index_page(cfg, items, shelves, v, base, len(bad), gacha))
    for g in gacha:
        with open(os.path.join(out, "gacha", g["id"], "index.html"), "w", encoding="utf-8") as f:
            f.write(gacha_page(cfg, g, gacha, next(h for h in shelves if h["id"] == g["style"]), v, base))
    if bad:
        with open(os.path.join(out, "botsu", "index.html"), "w", encoding="utf-8") as f:
            f.write(botsu_page(cfg, items, bad, shelves[:1], v, base))
    shutil.copytree(os.path.join(SITE, "assets"), os.path.join(out, "assets"))
    shutil.copy(os.path.join(SITE, SHARE), os.path.join(out, "assets"))
    with open(os.path.join(out, "404.html"), "w", encoding="utf-8") as f:
        f.write(lost_page(cfg, v, base, next((t["id"] for t in items if t["id"] == "hakaba_obake"), "")))
    outside(out, cfg, items, base, gacha)
    fonts(out)
    check_pages(out, items, base, gacha)
    with open(os.path.join(out, "catalog.json"), "w", encoding="utf-8") as f:
        json.dump({"license": {h["id"]: h["lic"] for h in shelves}, "styles": [{"id": h["id"], "label": h["label"], "groups": {g: name for g, name, _ in groups_of(items, h)}} for h in shelves],
                   "items": [{"id": t["id"], "title": t["title"], "style": t["style"], "group": t["group"], "path": t["rel"],
                              **{k: t["data"][k] for k in ("triangles", "bones", "clips", "texture", "colors", "parts") if k in t["data"]}} for t in items]},
                  f, ensure_ascii=False, separators=(",", ":"))
    size = files = 0
    for dp, _dn, fn in os.walk(out):
        files += len(fn)
        size += sum(os.path.getsize(os.path.join(dp, x)) for x in fn)
    print(f"{len(items)} 点" + (f"とボツ {len(bad)} 点" if bad else "") + (f"、台紙 {len(gacha)} 枚" if gacha else "") + f"、{files} ファイル、{size / 1e6:.1f} MB")
    if size > 900e6:
        sys.exit("サイトが 900 MB を超えました（GitHub Pages の上限は 1 GB）")


if __name__ == "__main__":
    main()
