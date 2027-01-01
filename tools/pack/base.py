"""把官方目录、分批烘焙路径和既有资产例外交给制作套件。"""
import argparse
import json
from io import BytesIO
from pathlib import Path
import struct
import sys

import numpy as np
from PIL import Image

import collection
from pack_list import pack_keys
from sypack import require, unique
from tray_model import Slot, encode, validate

HERE = Path(__file__).resolve().parent
ART = HERE.parents[1] / "art" / "pack"
SPECIAL_KIB = {"egg": 900, "braise": 1600}
SPECIAL_FACES = {"braise": 72_000}
sys.path.insert(0, str(HERE.parent / "breakfast"))


def tea_egg(data, folder):
    """还原 tray_mesh.from_actors 拼版前的材质坐标。原模型不重新定向、不重新烘焙光照。"""
    from tray_mesh import EGG_SLOTS
    validate(data)
    kind, n, m, length = struct.unpack_from("<4sIII", data)
    require(kind == b"TR01" and length, "茶叶蛋须来自原片的青花与茶纹烘焙")
    vertices = np.frombuffer(data, "<f4", n*14, 16).reshape(-1, 14).copy()
    faces = np.frombuffer(data, "<u4", m, 16 + n*56).reshape(-1, 3)
    atlas = Image.open(BytesIO(data[-length:])).convert("RGB")
    # tools/art/players/export.py：青花 896×1152，茶纹 1024×512；上下各留 16 像素。
    require(atlas.size == (1024, 1728), "青花或茶纹原件尺寸已变，请重新核对拼版与布局标识")
    textures = folder / "textures"
    textures.mkdir()
    indices, slots = [], []
    for weight, (slot, top, width, height) in enumerate(EGG_SLOTS):
        # 原片中盘为刚性、蛋随惯性轻移；面内权重一致，承影面细分后仍可准确归槽。
        selected = vertices[:, 11] == weight
        uv = (vertices[selected, 12:] * atlas.size - [0, top]) / [width, height]
        require(uv.size and uv.min() >= -1e-6 and uv.max() <= 1.000001, f"茶叶蛋 {slot} UV 不在原件内")
        vertices[selected, 12:] = uv.clip(0, 1)
        indices.append(faces[selected[faces[:, 0]]])
        slots.append(Slot(slot, slot + "-v1", indices[-1].size, True))
        layer = atlas.crop((0, top, width, top + height))
        # 槽位已各自量化。只在无损时恢复索引，不能让 RGB 中间图重新撑大交付包。
        if layer.getcolors(256) is not None:
            layer = layer.quantize(256, Image.Quantize.MEDIANCUT)
        layer.save(textures / (slot + ".png"), optimize=True)
    return encode(vertices, np.concatenate(indices), slots)


def _inputs(generated):
    catalog = json.loads((ART / "catalog.json").read_text(encoding="utf-8"), object_pairs_hook=unique)
    manifests = {key: ART / "manifests" / (key + ".json") for key in pack_keys(catalog)}
    bowl = generated / "dinner-bowl/assets/feast"
    return dict(namespace="shiyun", default_pack="base", manifests=manifests,
                meshes=generated / "feast-trays/assets/feast/mesh",
                lettering=generated / "feast-signs/assets/feast/ink",
                sources={"braise": (bowl / "mesh", bowl / "ink")},
                adapters={"tea_egg": tea_egg})


def prepare(generated, root):
    return collection.prepare(ART / "catalog.json", root, **_inputs(generated))


def inventory(package, rows, report, *, append=False):
    collection.inventory(package, rows, report, namespace="shiyun", pack_name="base", append=append,
                         special_faces=SPECIAL_FACES, special_kib=SPECIAL_KIB)


def build(generated, package, report):
    inputs = _inputs(generated)
    # 批量构建传输出目录。旧命令可单独指定基础包的文件名，其余仍是同级文件。
    custom = package.suffix == ".sypack"
    if custom:
        require("base" in inputs["manifests"], "指定基础包文件名时，目录须包含 base")
    folder = package.parent if custom else package
    outputs = {name: folder / (name + ".sypack") for name in inputs["manifests"]}
    if custom:
        outputs["base"] = package
    collection.build(ART / "catalog.json", outputs=outputs, report=report, **inputs,
                     special_faces=SPECIAL_FACES, special_kib=SPECIAL_KIB)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("generated", type=Path)
    parser.add_argument("package", type=Path, help="整包输出目录，或基础包 .sypack 文件名")
    parser.add_argument("report", type=Path)
    opt = parser.parse_args()
    build(opt.generated, opt.package, opt.report)
