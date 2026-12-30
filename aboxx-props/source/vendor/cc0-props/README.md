# vendor/cc0-props

形づくり `craft_lib.py` と材質 `pbr_materials.py` を、**無改変**で写した物です（Blender の Python から `from pipeline import craft_lib, pbr_materials` で読まれます）。

| 項目 | 内容 |
|---|---|
| 出どころ | https://github.com/nayuengin/cc0-props |
| コミット | `8ff008500de2a44dc28acbfc744adc57cdae3e16`（2026-12-26 の版） |
| ライセンス | CC0 1.0 Universal（`aboxx-props/` の CC BY-SA 4.0 の範囲に入らない。同じ dir の `LICENSE` が配布元の原文。表記は不要。ここでは出どころを残している） |
| 取得日 | 2026-12-27（`git show 8ff0085:pipeline/…` で取り出した。置く前に全文を読んだ。スクリプトは実行していない） |
| SHA-256 `pipeline/craft_lib.py` | `fd5e84da8f2c1b5c92dbad641eff4f3c9f6354f6e4a470a6abdabef83067a822` |
| SHA-256 `pipeline/pbr_materials.py` | `706bae23afd765dd7455cfcce549c14c01a20e328e8bacb1d83c05713a366666` |
| SHA-256 `LICENSE` | `54638ccb0fc593763fad51c073f9ea9f90686f82527a2bc7ec472a3c452e422b` |

- **直さないでください。** 直すときは、置き場を変えて（`source/` の自作のコードで上書きする）、ここは配布元の版のままにします。SHA-256 は `python3 tools/check.py` が照合します。
- 配布元のサイトの説明に AI の記載はありませんが、配布元の仕組みは AI にスクリプトを書かせるものとみられます（本体の素材台帳の行 19 の注記）。権利の扱いは `PUBLISH_CHECKLIST.md` §2 を見ます。
- `pbr_materials.py` は先頭で `from PIL import Image` を読みます。Mac の Blender には PIL が入っていないので、`propkit.py` が `PIL` を空の部品に差し替えて読み込みます（`bake_prop_pbr` は使わない。焼き込みは `propkit.bake`）。
