# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""既存 4 部屋（ポーセリン・アッシュ・セージ・チャコール）の「遊ぶ」の棚の枠（本体の計画 §12）。胡桃の本棚。台は引き出し 3 つに真鍮のつまみ（まん中のつまみは、TOP の「遊ぶ」の札に隠れる割り）。
使い方: CC0_PROPS_SRC=<素材集の版 8ff0085> blender -b --factory-startup -P shelf_walnut.py -- <出力フォルダ>
寸法は TopRoom の棚と同じ（幅 2.9・高さ 2.55・奥行き 0.44、棚板 0.46／1.2／1.94。箱の並びと寄りの動きがこの寸法に依る）。背板と箱はアプリ側が置く。天板の面は 2.65（本の置き場）"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from partkit import *


def shelf_walnut():
    # 遊ぶ画面の棚の名前（クリーム色の字）が 6.6:1 以上で読め、チャコールの壁にも沈まない（2.5:1 以上）明るさ。RoomTheme の wood["5a3114"] と同じ 2 色
    w = Wood("553c2b", "3d2a1e", seed=3)
    dark = pm.mat_wood("inner", finish="matte", grain_axis="X", color_override=(lin("2c1d14"), lin("1c120c")), seed=9)
    brass = pm.mat_metal("brass", kind="brass", color=lin("c9a050"), roughness=0.35)
    o = [bx((0.09, 0.44, 2.585), (s * 1.405, 0, 1.2925), w["z"], 0.014, 2) for s in (-1, 1)]
    o.append(bx((3.02, 0.50, 0.07), (0, -0.02, 2.615), w["x"], 0.024, 3))  # 天板: 角を丸め、わずかに張り出す
    o.append(bx((2.86, 0.44, 0.03), (0, 0, 2.57), dark, 0))
    for z in (0.46, 1.2, 1.94):  # 棚板: 手前の縁を丸める
        o.append(bx((2.74, 0.44, 0.07), (0, 0, z), w["x"], 0.016, 2))
    # 台: 奥まった黒い足元、引き出し 3 つ、つまみ
    o.append(bx((2.70, 0.36, 0.07), (0, 0.02, 0.035), dark, 0))
    o.append(bx((2.96, 0.47, 0.035), (0, -0.012, 0.0825), w["x"], 0.010, 2))
    o.append(bx((2.74, 0.38, 0.33), (0, 0.02, 0.26), dark, 0))
    for i in range(3):
        x = (i - 1) * 0.911
        o.append(bx((0.893, 0.03, 0.305), (x, -0.200, 0.262), w["x"], 0.010, 2))
        o.append(put(cl.make_lathe("knob", [(0.009, 0), (0.009, 0.014), (0.022, 0.022), (0.024, 0.030), (0.018, 0.037), (0, 0.039)], 18, mat=brass), (x, -0.214, 0.262), rx=90))
    done(o, "shelf-walnut", unwrap=lambda q: cl.unwrap_prop_uvs(q, island_margin=0.003))


PARTS = {"shelf-walnut": shelf_walnut}
run(PARTS)
