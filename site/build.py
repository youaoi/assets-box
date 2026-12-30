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
import sys
from urllib.parse import quote

SITE = os.path.dirname(os.path.abspath(__file__))
SHARE = os.path.join("..", ".github", "images", "share.jpg")     # 一覧を共有したときの絵。tools/narabi.py が作る
sys.path[:0] = [SITE, os.path.join(os.path.dirname(SITE), "tools")]
from _common import ROOT, botsu, metas, styles  # noqa: E402

FONT = "https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@500;700;800&display=swap"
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
            items.append({"id": m["name"], "rel": rel, "title": m["title"], "style": st["dir"], "group": g, "theme": names[g], "rig": m.get("rig"), "files": m["files"],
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
            t = {"id": m["name"], "rel": rel, "title": m["title"], "style": h["id"], "group": g, "theme": style["categories"][g], "rig": m["rig"], "files": m["files"], "limit": style["limits"]["triangles_max"],
                 "lic": h["lic"], "unit": None, "skins": {}, "rooms": [], "dir": "botsu", "botsu": b, "kijun": [lines.get(str(k), str(k)) for k in b.get("kijun", [])], "after": byid.get(b.get("saiyou") or m["name"])}
            if t["after"]:
                t["after"].setdefault("before", []).append(t)
            out.append(t)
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


def page(cfg, title, desc, body, up, v, image="", url="", scripts=(), cls="", wide=False):
    og = f'<meta property="og:image" content="{esc(image)}">\n' if image else ""
    og += '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n' if image and wide else ""
    og += f'<meta name="twitter:card" content="{"summary_large_image" if wide else "summary"}">\n' if image else ""
    # 前に選んだ並ぶ数を、描く前に当てる（保存が使えない環境では 3 個並びのまま）
    og += "<script>try{const n=localStorage.getItem('assets-box:cols');if(/^[2-5]$/.test(n))document.documentElement.dataset.n=n}catch{}</script>\n" if "list.js" in scripts else ""
    can = f'<link rel="canonical" href="{esc(url)}">\n<meta property="og:url" content="{esc(url)}">\n' if url else ""
    js = "".join(f'<script type="module" src="{up}assets/{s}?v={v}"></script>\n' for s in scripts)
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
{can}{og}<link rel="icon" href="{up}assets/icon.svg" type="image/svg+xml">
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
            f'<span>{esc(t["title"])}{sub}</span></a></li>')


def credit_line(lic):
    return f"{lic['style']} © {lic['author']} / {lic['name']} ({lic['url']})"


def lic_link(lic):
    return f'<a rel="license" href="{esc(lic["url"])}deed.ja">{esc(lic["name"])}</a>'


def footer(shelves):
    lics = {}
    for h in shelves:
        lics.setdefault((h["lic"]["name"], h["lic"]["author"]), h["lic"])
    rows = "".join(f"<li>© {esc(x['author'])} / {lic_link(x)}</li>" for x in lics.values())
    line = credit_line(shelves[0]["lic"])
    return f'<footer><ul>{rows}</ul><p>使うときは、著者名とライセンスを表示してください。書き方の例: <span class="eg">{esc(line)}</span></p></footer>'


def index_page(cfg, items, shelves, v, base, bad=0):
    def chip(kind, k, label, n, on, small=""):
        return f'<button type="button" data-{kind}="{k}" aria-pressed="{"true" if on else "false"}"><b>{esc(label)}</b> <small>{esc(small) + " " if small else ""}{n}</small></button>'
    tabs = chip("style", "", "すべて", len(items), True, "全部で")
    chips, secs, n = "", [], 0
    for h in shelves:
        gs = groups_of(items, h)
        mine = sum(len(g[2]) for g in gs)
        tabs += chip("style", h["id"], h["id"], mine, False, h["label"])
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
            body.append(f'<section data-theme="{g}" aria-labelledby="{sid}"><h3 id="{sid}">{esc(name)}</h3><ul class="shelf">{"".join(cards)}</ul></section>')
        secs.append(f'<div class="kind" data-style="{h["id"]}"><header><h2>{esc(h["label"])}</h2><p><a href="https://github.com/{cfg["repository"]}/tree/{cfg["branch"]}/{h["id"]}">{esc(h["id"])}</a> © {esc(h["lic"]["author"])} / {lic_link(h["lic"])}</p></header>{"".join(body)}</div>')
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
    return page(cfg, cfg["title"], cfg["lead"], body, "", v, base and base + f"assets/share.jpg?v={file_hash(SHARE)}", base, ["list.js"], wide=True)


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
    return page(cfg, f'ボツのカタログ | {cfg["title"]}', lead, body, "../", v, base and base + f"botsu/{bad[0]['id']}/thumb.webp", base and base + "botsu/", ["list.js"], "botsu")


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
    PART = {"albedo": "色の絵", "ao-roughness-metallic": "陰・粗さ・金属の絵", "normal": "凹凸の絵", "emission": "光る所の絵"}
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
    return data, segment("色ちがい", skins), facts, [(t["id"] + ".glb", "3Dモデル")], name, "材質の絵"


def segment(label, vers):
    seg = "".join(f'<button type="button" data-v="{k}" aria-pressed="{"true" if i == 0 else "false"}">{esc(name)}</button>' for i, (k, name) in enumerate(vers))
    return f'<section><h2>{label}</h2><div class="seg" id="ver">{seg}</div></section>' if len(vers) > 1 else ""


def item_page(cfg, t, items, shelf, words, v, base):
    d, up = t["data"], "../../"
    repo, br, q = cfg["repository"], cfg["branch"], f"?v={t['key']}"
    raw = lambda f: f"https://github.com/{repo}/raw/{br}/{t['rel']}/{f}"  # noqa: E731
    data, ctrl, facts, big, name, rest_label = prop_parts(t) if "form" in d else toy_parts(t, words)
    fl, size = t["files"], dims(t)
    note = "棚の画面に置いたときの大きさです。実物の寸法ではありません。" if t["unit"] == "px" else ""
    sized = f'<section><h2>大きさ</h2><ul class="size">{"".join(f"<li>{f"<b>{esc(n)}</b>" if n else ""}{esc(x)}</li>" for n, _s, x in size)}</ul>{f"<p>{note}</p>" if note else ""}</section>' if size else ""
    main_dl = "".join(f'<a class="dl" href="{esc(raw(f))}"><b>{lab}</b><span>{f.rsplit(".", 1)[1].upper()} {mb(fl[f])}</span></a>' for f, lab in big)
    rest = [f'<li><a href="{esc(raw(f))}">{esc(f)}</a> <span>{esc(name(f))}、{mb(fl[f])}</span></li>' for f in sorted(set(fl) - {f for f, _ in big})]
    more = f'<details><summary>{rest_label}（{len(rest)}個）</summary><ul class="rest">{"".join(rest)}</ul></details>' if rest else ""
    same = [x for x in items if x["style"] == t["style"] and x["group"] == t["group"]]
    i = same.index(t)
    near = [same[(i + k) % len(same)] for k in range(1, min(len(same), 7))]
    line = credit_line(t["lic"])
    bad = t.get("dir") == "botsu"
    url = f"{base}{'botsu' if bad else 'items'}/{t['id']}/" if base else ""
    one = len(groups_of(items, shelf)) < 2
    link = f'{up}?style={t["style"]}' + ("" if one else f'&amp;theme={t["group"]}')
    back = f'<a href="{up}?style={t["style"]}">{esc(shelf["label"])}の一覧</a>'
    before = "".join(f'<p><a href="{up}botsu/{x["id"]}/">ボツになった前の版（{esc(x["botsu"]["date"])}）</a></p>' for x in t.get("before", []))
    if bad:
        back, link = f'<a href="{up}botsu/">ボツのカタログ</a>', f'{up}botsu/?theme={t["group"]}'
    rooms = "".join(f'<a href="{up}?style={t["style"]}&amp;q={quote(r)}">{esc(r)}の部屋</a>' for r in t["rooms"])
    if data:
        stage = f"""<div class="stage" id="stage"><img class="poster" src="thumb.webp{q}" alt="{esc(t["title"])}" width="480" height="480">
<canvas id="cv" tabindex="0" role="img" aria-label="{esc(t["title"])}の3D。矢印キーで回し、＋と−のキーで拡大と縮小ができます"></canvas>
{'<p class="ruler" id="ruler" aria-hidden="true" hidden><i></i><span></span></p>' if t["unit"] else ""}
<p class="cap" id="cap" role="status">3Dを読み込んでいます</p>
<div class="zoom"><button type="button" id="zin" aria-label="拡大">＋</button><button type="button" id="zout" aria-label="縮小">−</button><button type="button" id="zre" aria-label="向きと大きさを戻す">戻す</button></div></div>"""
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
<p class="credit" id="credit">{esc(line)}</p><button type="button" id="copy">表記をコピー</button> <span id="said" role="status"></span></section>
<section><h2>ファイル</h2><div class="dls">{main_dl}</div>
{more}
<p><a href="https://github.com/{repo}/tree/{br}/{t["rel"]}">GitHub のフォルダを開く</a></p></section>
</div>
</main>
{f'<section class="near" aria-labelledby="near"><h2 id="near">{"ほかのボツ: " if bad else "ほかの"}{esc(t["theme"])}</h2><ul class="shelf">{"".join(card(x, up) for x in near)}</ul></section>' if near else ""}
{footer([shelf])}
<script type="application/json" id="data">{json.dumps(data, ensure_ascii=False).replace("<", chr(92) + "u003c")}</script>"""
    what = "、".join(f"{n}{x}" for n, _s, x in size) if size else f'三角形 {d["triangles"]:,}'
    desc = f'{shelf["label"]}「{t["title"]}」（{t["theme"]}）。{what}。{t["lic"]["name"]} © {t["lic"]["author"]}'
    return page(cfg, f'{t["title"]}{"（ボツ）" if bad else ""} | {cfg["title"]}', desc, body, up, v, url and url + "thumb.webp", url, ["item.js"], "botsu" if bad else "")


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


def small_thumbs(out, ts):
    """一覧用の小さい絵を作る（Pillow がある所だけ。ないときは、いつもの絵だけを使う）。"""
    try:
        from PIL import Image
    except ImportError:
        print("注意: Pillow がないので、一覧用の小さい絵を作りません（4・5 個並びの読み込みが重くなる）")
        return
    for t in ts:
        d = os.path.join(out, t.get("dir", "items"), t["id"])
        with Image.open(os.path.join(d, "thumb.webp")) as im:
            im.convert("RGBA").resize((SMALL, SMALL), Image.LANCZOS).save(os.path.join(d, "thumb_s.webp"), "webp", quality=80, alpha_quality=70, method=6)
        t["small"] = True


def fonts(out):
    """使う字だけのフォントを頼む形に、全ページの読み込み先を書き換える。字は毎回、出来上がったページと画面の言葉（js）から集めるので、素材が増えても欠けない。
    検索の欄に打つ、ほかの字は、端末の丸ゴシックで出る。"""
    pages, use = [], {chr(c) for c in range(32, 127)} | {"\u00a0", "\u3000"}
    for dp, _dn, fn in os.walk(out):
        pages += [os.path.join(dp, x) for x in fn if x.endswith(".html")]
        for x in fn:
            if x.endswith((".html", ".js")):
                use |= set(html.unescape(text(dp, x)))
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
    v, w = file_hash("assets/style.css", "assets/list.js", "assets/item.js"), words()
    for t in items + bad:
        t["data"] = load(ROOT, t["rel"], "web", "web.json")
        check_web(t)
        t["key"] = t["data"]["source"][:10]
        t["paper"] = paper(t["data"].get("tone") or next(iter(t["data"]["colors"].values()))["main"])
        dest = os.path.join(out, t.get("dir", "items"), t["id"])
        shutil.copytree(os.path.join(ROOT, t["rel"], "web"), dest, ignore=shutil.ignore_patterns("web.json"))
    small_thumbs(out, items + bad)
    base = a.base_url.rstrip("/") + "/" if a.base_url else ""
    for t in items + bad:
        with open(os.path.join(out, t.get("dir", "items"), t["id"], "index.html"), "w", encoding="utf-8") as f:
            f.write(item_page(cfg, t, bad if t.get("dir") else items, next(h for h in shelves if h["id"] == t["style"]), w, v, base))
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(index_page(cfg, items, shelves, v, base, len(bad)))
    if bad:
        with open(os.path.join(out, "botsu", "index.html"), "w", encoding="utf-8") as f:
            f.write(botsu_page(cfg, items, bad, shelves[:1], v, base))
    shutil.copytree(os.path.join(SITE, "assets"), os.path.join(out, "assets"))
    shutil.copy(os.path.join(SITE, SHARE), os.path.join(out, "assets"))
    fonts(out)
    with open(os.path.join(out, "catalog.json"), "w", encoding="utf-8") as f:
        json.dump({"license": {h["id"]: h["lic"] for h in shelves}, "styles": [{"id": h["id"], "label": h["label"], "groups": {g: name for g, name, _ in groups_of(items, h)}} for h in shelves],
                   "items": [{"id": t["id"], "title": t["title"], "style": t["style"], "group": t["group"], "path": t["rel"],
                              **{k: t["data"][k] for k in ("triangles", "bones", "clips", "texture", "colors", "parts") if k in t["data"]}} for t in items]},
                  f, ensure_ascii=False, separators=(",", ":"))
    size = files = 0
    for dp, _dn, fn in os.walk(out):
        files += len(fn)
        size += sum(os.path.getsize(os.path.join(dp, x)) for x in fn)
    print(f"{len(items)} 点" + (f"とボツ {len(bad)} 点" if bad else "") + f"、{files} ファイル、{size / 1e6:.1f} MB")
    if size > 900e6:
        sys.exit("サイトが 900 MB を超えました（GitHub Pages の上限は 1 GB）")


if __name__ == "__main__":
    main()
