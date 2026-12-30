"""動きと状態の設定（action.json）の点検。書き方は aboxx-props/ACTIONS.md。tools/check_asset.py と site/build.py が使う。"""
import json
import os

PICTURES = {"gacha-daishi": "Potteri-wood-toys/gacha-daishi/1024"}    # 差し替える絵の置き場。台紙の軽い絵は tools/gacha.py が作る
num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)  # noqa: E731
nums = lambda n: lambda x: isinstance(x, list) and len(x) == n and all(map(num, x))  # noqa: E731
word = lambda top: lambda x: isinstance(x, str) and 0 < len(x) <= top and x.isprintable()  # noqa: E731
words = lambda x: isinstance(x, list) and bool(x) and all(map(word(60), x))  # noqa: E731
rows = lambda x: isinstance(x, list) and bool(x) and all(isinstance(y, dict) for y in x)  # noqa: E731
SHAPE = {     # 項目: (値の形, 要るか)
    "": {"actions": (rows, 0), "states": (rows, 0), "attach": (lambda x: isinstance(x, dict) and all(isinstance(y, dict) for y in x.values()), 0), "picture": (lambda x: isinstance(x, dict), 0),
         "clear": (words, 0), "view": (nums(2), 0), "front": (nums(2), 0), "stage": (lambda x: isinstance(x, dict), 0)},
    "actions": {"name": (word(8), 1), "clips": (rows, 1), "show": (words, 0), "done": (word(20), 0), "skip": (lambda x: isinstance(x, bool), 0), "back": (lambda x: isinstance(x, dict), 0), "focus": (words, 0)},
    "back": {"name": (word(8), 1), "clips": (rows, 1), "done": (word(20), 0)},
    "clips": {"name": (word(60), 1), "at": (lambda x: num(x) and 0 <= x <= 60, 1)},
    "states": {"name": (word(8), 1), "hide": (words, 0), "show": (words, 0), "glow": (lambda x: num(x) and 0 <= x <= 1, 0), "stop": (word(20), 0)},
    "attach": {"id": (word(60), 1), "to": (word(60), 1), "at": (nums(3), 0), "tilt": (num, 0), "skins": (words, 0)},
    "stage": {"kinds": (words, 1), "capsule": (word(60), 1), "prizes": (words, 1), "poses": (words, 1)},
    "picture": {"part": (word(60), 1), "from": (lambda x: x in PICTURES, 1), "first": (word(60), 1)},
}


def read(dp):
    """設定。ファイルがなければ空。"""
    p = os.path.join(dp, "action.json")
    if not os.path.isfile(p):
        return {}
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def problems(dp, root, j, meta_of):
    """間違いの一覧。j は glb の中身、meta_of(素材名) は、その素材の meta.json（なければ None）。CI は変わった素材の絵とモデルしか取り寄せないので、相手は meta.json の一覧で見る。"""
    try:
        act = read(dp)
    except ValueError as e:
        return [f"action.json が読めない: {e}"]
    if not os.path.isfile(os.path.join(dp, "action.json")):
        return []
    out = []

    def shape(x, kind, at):
        out.extend(f"{at}: 決まりにない項目 {k}" for k in x if k not in SHAPE[kind])
        for k, (ok, need) in SHAPE[kind].items():
            if k in x and not ok(x[k]):
                out.append(f"{at}: {k} の値の形が違う")
            elif need and k not in x:
                out.append(f"{at}: {k} がない")
    if not isinstance(act, dict):
        return ["action.json: いちばん外は {} にする"]
    shape(act, "", "action.json")
    if not out:
        for k in ("actions", "states"):
            for i, x in enumerate(act.get(k, [])):
                shape(x, k, f"action.json の {k}[{i}]")
                if "back" in x and not out:
                    shape(x["back"], "back", f"action.json の {k}[{i}].back")
                for c in x.get("clips", []) + x.get("back", {}).get("clips", []) if not out else []:
                    shape(c, "clips", f"action.json の {k}[{i}].clips")
        for k, x in act.get("attach", {}).items():
            shape(x, "attach", f"action.json の attach.{k}")
        if "picture" in act:
            shape(act["picture"], "picture", "action.json の picture")
        if "stage" in act:
            shape(act["stage"], "stage", "action.json の stage")
    if out:                                                        # 形が違う間は、中身まで見ない
        return out
    if not act.get("actions") and not act.get("states"):
        out.append("action.json: actions か states が要る")
    if len(act.get("actions", [])) > 3 or len(act.get("states", [])) == 1:
        out.append("action.json: actions は 3 つまで、states は 2 つ以上")
    for k in ("actions", "states"):
        names = [x["name"] for x in act.get(k, [])]
        if len(set(names)) < len(names):
            out.append(f"action.json: {k} の名前が重なっている")
    out += [f"action.json: back と skip・show は、一緒に書けない（{x['name']}）" for x in act.get("actions", []) if "back" in x and ("skip" in x or "show" in x)]
    nodes = {n.get("name") for n in j["nodes"]}
    parts, clips, have = {n.get("name") for n in j["nodes"] if "mesh" in n}, {a.get("name"): a for a in j.get("animations", [])}, act.get("attach", {})
    hide, used = {h for s in act.get("states", []) for h in s.get("hide", [])}, {s for x in act.get("actions", []) + act.get("states", []) for s in x.get("show", [])}
    play = {c["name"] for x in act.get("actions", []) for y in (x, x.get("back", {})) for c in y.get("clips", [])}
    out += [f"action.json: glb にない動き {c}" for c in sorted(play - set(clips))]
    if "stage" in act:                                             # 開封の演出。ほかの動き（短い版・待ち・左右逆）は、時刻の表に書いてある
        st, me = act["stage"], os.path.basename(dp)
        table = os.path.join(dp, me + "_timing.json")
        play |= {c for c in clips if c in open(table, encoding="utf-8").read()} if os.path.isfile(table) else set()
        out += [] if os.path.isfile(table) else [f"action.json の stage: {me}_timing.json がない"]
        out += [] if me in st["kinds"] else ["action.json の stage: kinds に自分がない"]
        out += [f"action.json の stage: 素材 {x} がない" for x in st["kinds"] + [st["capsule"]] + st["prizes"] if not meta_of(x)]
    out += [f"action.json: 使っていない動き {c}" for c in sorted(set(clips) - play)]
    out += [f"action.json: glb にない部品 {p}" for p in sorted((hide | set(act.get("clear", [])) | ({act["picture"]["part"]} if "picture" in act else set()) | {p for x in act.get("actions", []) for p in x.get("focus", [])}) - parts)]
    out += [f"action.json: attach にない物 {s}" for s in sorted(used - set(have))] + [f"action.json: 使っていない attach {s}" for s in sorted(set(have) - used)]
    for k, x in have.items():
        m = meta_of(x["id"])
        if x["to"] not in nodes:
            out.append(f"action.json の attach.{k}: 付ける先 {x['to']} が glb にない")
        if not m or x["id"] + ".glb" not in m["files"]:
            out.append(f"action.json の attach.{k}: 素材 {x['id']} がない")
        else:
            out += [f"action.json の attach.{k}: 色 {s} がない" for s in x.get("skins", []) if s + "_albedo.png" not in m["files"]]
    if "picture" in act and act["picture"]["first"] not in json.load(open(os.path.join(root, PICTURES[act["picture"]["from"]], "moto.json"), encoding="utf-8")):
        out.append(f"action.json の picture: 初めの絵 {act['picture']['first']} がない")
    if any("glow" in s for s in act.get("states", [])) and len(j.get("images", [])) and not any(i.get("name") == "emission" for i in j["images"]):
        out.append("action.json: glow は、光る絵（emission）のある素材だけに書ける")
    for c in sorted(play & set(clips)):
        if any(s.get("interpolation", "LINEAR") not in ("LINEAR", "STEP") for s in clips[c]["samplers"]) or any(x["target"]["path"] == "weights" for x in clips[c]["channels"]):
            out.append(f"動き {c}: つなぎ方は LINEAR か STEP、種類は位置・回転・拡大だけ")
    return out
