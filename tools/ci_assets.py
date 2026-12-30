#!/usr/bin/env python3
"""CI で、変わった素材だけを取り寄せ、機械で直せる物を直し、決まりを点検する（.github/workflows/catalog.yml が呼ぶ）。
使い方: python3 tools/ci_assets.py --base <比べる元のコミット> [--write]
  変わった素材: base と今の差から決める。道具（tools/・style.json・ワークフロー）が変わったときと、base が分からないときは、全部を見る。
  直す        : tools/refresh_meta.py（実物から決まる項目と Web 表示用）と tools/make_catalog.py（catalog.md と、文書の中の件数）。
  点検        : tools/check_asset.py と tools/check.py。機械で直せない物（名前がない・ファイルが足りない・上限を超えた など）は失敗にする。
--write のときは、直した物だけを main に足す。続けて入れても消し合わないように:
  ・書くのは上の「直す」の結果だけで、glb や絵や、人が決める項目には触らない
  ・毎回、最新の main から作り直して普通に push する（force は使わない）。先を越されたら、新しい main でやり直す
--write がないとき（PR）は書かず、main に入ったあと自動で直ることを知らせる。"""
import argparse
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import action  # noqa: E402
from _common import ROOT, styles  # noqa: E402

PY = sys.executable
BOT = ["-c", "user.name=github-actions[bot]", "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com"]


def git(*a, check=True):
    r = subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True)
    if check and r.returncode:
        sys.exit(f"git {' '.join(a[:3])} が失敗しました: {r.stderr.strip()[-800:]}")
    return r.stdout if check else r


DAIZAI = ["Potteri-wood-toys/skills/potteri-wood-toys/references/" + n for n in ("daizai.md", "botsu.md")]        # make_catalog.py が一緒に作る題材の一覧
DOCS = ["README.md", "Potteri-wood-toys/STYLE.md"]        # make_catalog.py が件数だけを書き換える文書


def tool(name, *a):
    print(f"\n$ {name} {' '.join(a) if len(a) < 6 else f'（{len(a)} 件）'}", flush=True)
    return subprocess.run([PY, os.path.join(ROOT, "tools", name), *a], cwd=ROOT).returncode


def asset_dirs(ref):
    """ref にある素材のフォルダ（meta.json のある所）。"""
    names = git("-c", "core.quotepath=off", "ls-tree", "-r", "--name-only", ref, "--", *styles()).splitlines()
    return {os.path.dirname(p) for p in names if p.endswith("/meta.json") and p.split("/")[1] != "botsu"}      # ボツは tools/botsu.py が軽く見る


def changed(base):
    """(見る素材, meta.json のない glb)。"""
    dirs = asset_dirs("HEAD")
    # meta.json を消した・置き忘れた素材は、どの経路でも見つける（検査は meta.json のあるフォルダだけを見るため）
    lone = [p for p in git("-c", "core.quotepath=off", "ls-tree", "-r", "--name-only", "HEAD", "--", *styles()).splitlines()
            if p.endswith(".glb") and "/web/" not in p and p.split("/")[1] != "botsu" and os.path.dirname(p) not in dirs]
    if not base.strip("0") or git("cat-file", "-e", base + "^{commit}", check=False).returncode:
        print("比べる元がないので、全部を見ます")
        return dirs, lone
    # base から分かれたあとの差だけを見る。base が main の前の先頭なら、push された分と同じ
    fork = git("merge-base", base, "HEAD", check=False).stdout.strip()
    paths = git("-c", "core.quotepath=off", "diff", "--name-only", "--no-renames", fork or base, "HEAD").splitlines()
    rules = [p for p in paths if p.startswith("tools/") and p.endswith(".py") or p.count("/") == 1 and p.endswith(("/style.json", "/license.json"))
             or p.endswith(("/scripts/web.py", "/scripts/requirements-web.txt")) or p == ".github/workflows/catalog.yml"]
    if rules:
        print("点検の道具か決まりが変わったので、全部を見ます:", "、".join(rules))
        return dirs, lone
    hit = set()
    for p in paths:
        d = p
        while d and d not in dirs:
            d = os.path.dirname(d)
        if d:
            hit.add(d)
    return hit, lone


def fetch(dirs):
    """素材のフォルダを、絵もモデルも含めて手元に出す（最初の取り寄せでは除いてある）。"""
    if dirs and git("config", "--get", "core.sparseCheckout", check=False).stdout.strip() == "true":
        git("config", "core.sparseCheckoutCone", "false")
        git("sparse-checkout", "add", *sorted(f"/{d}/**" for d in dirs), *(f"/{p}/**" for p in action.PICTURES.values()))    # 小さい絵に貼る、差し替える絵も


def refresh(dirs):
    """直した結果、変わったファイルを返す。"""
    if dirs:
        if tool("refresh_meta.py", "--check", *sorted(dirs)):
            req = os.path.join(ROOT, "Potteri-wood-toys/skills/potteri-wood-toys/scripts/requirements-web.txt")
            if subprocess.run([PY, "-c", "import numpy, PIL"], capture_output=True).returncode:
                subprocess.run([PY, "-m", "pip", "install", "-q", "--break-system-packages", "-r", req], check=True)
            if tool("refresh_meta.py", *sorted(dirs)):
                sys.exit("::error::メタ情報を直せませんでした")
    if tool("make_catalog.py"):
        sys.exit("::error::catalog.md を作れませんでした")
    git("add", "-A", "--", "catalog.md", *DAIZAI, *DOCS, *sorted(dirs))
    return git("-c", "core.quotepath=off", "diff", "--cached", "--name-only").splitlines()


def summary(lines):
    text = "\n".join(lines) + "\n"
    print("\n" + text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(text)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default="")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--branch", default="main")
    a = ap.parse_args()
    dirs, lone = changed(a.base)
    print(f"見る素材 {len(dirs)} 件")
    fetch(dirs)
    fixed = refresh(dirs)
    ng = bool(lone)
    for p in lone:
        print(f"::error file={p}::meta.json がありません。tools/init_toy.py か init_meta.py で取り込んでください")
    if dirs:
        ng |= bool(tool("check_asset.py", *sorted(dirs)))
    ng |= bool(tool("check.py", "--only", *sorted(dirs)))
    ng |= bool(tool("botsu.py"))
    ng |= bool(tool("gacha.py"))
    if a.write and fixed and ng:
        print("::warning::決まりに外れる素材があるので、直した物は main に足しませんでした")
    elif a.write and fixed:
        for i in range(6):
            names = sorted({os.path.basename(d) for d in dirs if any(f.startswith(d + "/") for f in fixed)})
            what = "、".join(names[:8]) + (f" ほか {len(names) - 8} 件" if len(names) > 8 else "") or "catalog.md"
            git(*BOT, "commit", "-q", "-m", f"メタ情報を実物に合わせる（自動）: {what}")
            r = git("push", "-q", "origin", f"HEAD:refs/heads/{a.branch}", check=False)
            if not r.returncode:
                print("main に足しました:", git("rev-parse", "--short", "HEAD").strip())
                break
            if not any(w in r.stderr for w in ("rejected", "fetch first", "non-fast-forward")):
                sys.exit(f"::error::main へ足せませんでした（先を越されたのではありません。権限かブランチの保護を見てください）: {r.stderr.strip()[-600:]}")
            time.sleep(2 * i + 1)
            git("fetch", "-q", "origin", a.branch)
            git("checkout", "-q", "--force", "--detach", "FETCH_HEAD")
            dirs &= asset_dirs("HEAD")             # その間に消された素材は外す
            fixed = refresh(dirs)
            if not fixed:
                print("先に入ったコミットで、もう直っていました")
                break
        else:
            sys.exit("::error::main への追加が 6 回とも先を越されました。手で動かし直してください")
    out = [f"### 素材 {len(dirs)} 件を点検", "", "- 決まりの検査: " + ("**外れている物があります。上の記録の NG を見てください**" if ng else "問題なし")]
    if fixed:
        out.append(f"- 機械で直した物: {len(fixed)} ファイル" + ("（main に足しました）" if a.write and not ng else "（書かずに止めました）" if a.write else "。PR には書きません。main に入ると自動で直ります"))
        out += [f"  - `{f}`" for f in fixed[:20]]
        if not a.write:
            print(f"::notice::meta.json・Web 表示用・catalog.md のずれが {len(fixed)} ファイルあります。main に入ると自動で直ります")
    summary(out)
    if ng:
        print("::error::決まりに外れる素材があります。記録の「NG」の行を見てください")
    sys.exit(1 if ng else 0)


if __name__ == "__main__":
    main()
