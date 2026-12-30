# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0
"""全カテゴリの台紙を、素材のフォルダと突き合わせる。違えば終了コード 1。
  python3 kazu.py --repo assets-box -o 台紙の置き場
見る物: 台紙の png と json がそろう / 記録の id が toys の実際のフォルダと1対1 / 名前が meta.json の title と同じ /「全◯種」が実際の数 / 下書きでない / 検査の NG が 0"""
import argparse, glob, json, os, sys
a = argparse.ArgumentParser(); a.add_argument('--repo', default=os.environ.get('ASSETS_BOX', '.')); a.add_argument('-o', default='out'); O = a.parse_args(); R = f'{O.repo}/Potteri-wood-toys/toys'; bad = 0; goukei = 0; mijikai = []
print('| カテゴリ | 型 | フォルダ | 台紙 | 全◯種 | 結果 |\n|---|---|---|---|---|---|'); C = sorted(d for d in os.listdir(R) if glob.glob(f'{R}/{d}/*/*_sakka.glb'))
for c in C:
    T = {os.path.basename(os.path.dirname(p)): json.load(open(p))['title'] for p in glob.glob(f'{R}/{c}/*/meta.json')}; f = f'{O.o}/{c}.json'; W = []
    if not (os.path.exists(f) and os.path.exists(f'{O.o}/{c}.png')): print(f'| {c} |  | {len(T)} | 0 |  | NG 台紙か記録がない |'); bad += 1; continue
    k = json.load(open(f)); D = {t['id']: t for t in k['omocha']}; goukei += len(D)
    if set(D) ^ set(T): W.append('フォルダと違う: '+' '.join(sorted(set(D) ^ set(T))))
    if len(D) != len(k['omocha']) or k['kazu'] != len(T): W.append('数が違う')
    W += [f"名前が違う: {i} {D[i]['namae']} / {T[i]}" for i in sorted(set(D) & set(T)) if D[i]['namae'] != T[i]]
    if k['maru'] != f'全{len(T)}種': W.append(f"丸が違う: {k['maru']}")
    if k['kensa']['ng']: W.append(f"検査の NG {k['kensa']['ng']}")
    if k['kensa'].get('shitagaki'): W.append('下書きのまま')
    bad += bool(W); mijikai += [f"{t['namae']} → {t['fuda']}" for t in k['omocha'] if t['namae'] != t['fuda']]; print(f"| {c} | {k['kata_mei']} | {len(T)} | {len(D)} | {k['maru']} | {'NG '+' / '.join(W) if W else 'OK'} |")
amari = sorted({os.path.basename(p)[:-5] for p in glob.glob(O.o+'/*.json')}-set(C)); bad += bool(amari)
if amari: print('素材にないカテゴリの記録:', ' '.join(amari))
print(f"\n合計 {goukei}体 / {'全部 OK' if not bad else f'NG {bad}件'} / 名札で短くした名前 {len(mijikai)}体"); sys.exit(bad > 0)
