"""把早市早餐、手机原片的青花盘和茶叶蛋装成可实时投影的 TR01 网格。

blender --background --factory-startup --disable-autoexec -t 8 --python-exit-code 1 \
    -P tools/breakfast/tray_mesh.py -- <输出目录> <独立原生几何目录> <青花盘与蛋目录>
python -B tools/breakfast/tray_mesh.py --mobile <输出目录> <画质报告.json>
"""
import argparse
from math import pi
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
# Blender 跳过外部 Python 环境，只加载经校验解开的套件。
import os
if __name__ == "__main__":
    sys.path.insert(0, str(Path(os.environ["SHIYUN_SDK_ROOT"]) / "tools/breakfast"))
import tray_core
from tray_core import _assemble, _normals, _rows, bake, pack, refine_tops


# 整块食物连同夹馅、葱花一起轻移。碗里只有固体配料跟随惯性，液面不离碗壁。
RIGID = {
    *tray_core.TABLEWARE, "釉碗", "长碟", "杯弦纹", "蒸笼纸", "漆重箱",
    "牛奶", "鲜榨橙汁", "杨枝甘露", "珍珠奶茶", "柠檬茶",
    "豆浆", "浮沫", "豆香泡沫", "酸奶", "蒸蛋", "米糜", "胡椒汤", "浅金汤",
    "红油花", "香油花", "芝麻酱底", "咖啡", "可乐", "豉油", "汤底", "酱汁底",
}

# TR01 的 u < 0 表示无贴图，此时 v 存面皮柔光权重；有贴图的青花与茶纹仍用原 UV。
DOUGH_LIGHT = {
    "鲜肉包1": .80, "鲜肉包2": .80, "鲜肉包3": .80,
    "鲜肉小馄饨": 1., "荷叶薄皮": 1.,
}

# 与原片拼版一致，拆材质槽时由 tools/pack/base.py 复用同一布局。
EGG_SLOTS = (("plate", 16, 896, 1152), ("egg", 1200, 1024, 512))


def _egg_palette(atlas):
    from PIL import Image

    if atlas.size != (1024, 1728):
        raise ValueError("茶叶蛋图集布局已变，请同步检查拆槽")
    # 保持 UV、像素尺寸与护边。浅釉以中位切分保住细渐变，蛋纹保留反差。
    result = atlas.copy()
    for slot, top, width, height in EGG_SLOTS:
        crop = atlas.crop((0, top, width, top+height))
        method = Image.Quantize.MEDIANCUT if slot == "plate" else Image.Quantize.MAXCOVERAGE
        layer = crop.quantize(256 if slot == "plate" else 64, method, kmeans=300)
        result.paste(layer.convert("RGB"), (0, top))
    return result


def finish_trays(folder, report):
    from mobile_trays import run

    run(folder, report, palettes={"tea_egg": _egg_palette})


def from_kitchen(kitchen):
    return tray_core.from_kitchen(kitchen, rigid=RIGID, dough_light=DOUGH_LIGHT)


def _pixels(obj):
    image = next(n.image for n in obj.active_material.node_tree.nodes if n.type == "TEX_IMAGE")
    w, h = image.size
    rgba = np.empty((h, w, 4), np.float32)
    image.pixels.foreach_get(rgba.ravel())
    return rgba


def _egg_white(points, pose):
    # 原片是绕局部 Z 轴旋成的卵形。剥壳后横断面略偏椭圆，钝端气室留下一小片平肩。
    radii = .5*np.ptp(points, axis=0)
    x, y, z = (points/radii).T
    breadth = 1. - .024*z + .014*(y*y-x*x) + .018*x*y
    pocket = .062*np.maximum(-z, 0.)**3 * np.exp(-8*(x*x+(y+.12)**2))
    white = radii * np.column_stack([x*breadth + .015*z*z, y*breadth, z+pocket])
    rotation = pose[:3, :3]
    # 先摆回原来的斜卧姿态，再对齐接触面，不能沿蛋的长轴补高度。
    world = white @ rotation.T
    world[:, 2] += (points @ rotation[2]).min() - world[:, 2].min()
    return world + pose[:3, 3]


def _tea_pattern(image):
    # 只重绘官方 egg-v1 槽。沿球面找相邻两块碎壳的交界，敲击处的碎片更密。
    h, w = image.shape[:2]
    lon = np.linspace(0., 2*pi, w, dtype=np.float32)
    lat = np.linspace(pi/2, -pi/2, h, dtype=np.float32)[:, None]  # Blender 缓冲区底行是蛋尖
    x, y, z = np.sin(lon)*np.cos(lat), np.cos(lon)*np.cos(lat), np.sin(lat)
    grain = np.sin(83*y+57*z)*np.cos(110*x-26*y)
    u = x + .033*np.sin(10*y+5*z) + .009*np.sin(39*x-32*z) + .003*grain
    v = y + .032*np.sin(8*z-6*x) + .007*np.sin(34*y+43*x) + .003*np.sin(67*y-86*z)
    t = z + .018*np.sin(12*x+4*y) + .007*np.sin(47*z-23*y) - .002*grain
    sites = np.random.default_rng(886).normal(size=(174, 3)).astype(np.float32)
    sites[-47:] = sites[-47:]*.23 + [-.57, .79, -.25]
    sites /= np.linalg.norm(sites, axis=1, keepdims=True)
    # 太近的两点会让整片蛋白都被误当成缝。
    close = np.linalg.norm(sites[:, None] - sites[None, :], axis=2) < .088
    sites = sites[~np.triu(close, 1).any(axis=0)]
    first = second = np.full_like(x, 10.)
    for a, b, c in sites:
        d = (u-a)**2 + (v-b)**2 + (1.18*(t-c))**2
        second = np.minimum(second, np.maximum(first, d))
        first = np.minimum(first, d)
    gap = np.sqrt(second) - np.sqrt(first)

    # 浸透处缝心色深，外围的琥珀晕宽而软；亮斑由实时灯光给出，不画在纹理上。
    soak = .44 + .34*np.sin(4*x+5*z) + .22*np.sin(8*y-3*z) + .12*np.cos(16*u+10*v)
    soak = np.clip(soak+.015*grain, 0., 1.)
    tea = .02 + .20*soak**2
    tea += (.07+.33*soak)*np.exp(-(gap/(.04+.082*soak))**2)
    tea += (.07+.67*soak)*np.exp(-(gap/(.007+.023*soak))**2)
    # 原片最深的细裂只留淡痕，接合 JPEG 两侧的色差，在两极收束。
    trace = np.maximum(.79-image[:, :, 1], 0.)
    trace[:, 0] = trace[:, -1] = .5*(trace[:, 0]+trace[:, -1])
    tea += .20*trace*np.cos(lat)
    rgba = image.copy()
    transmission = np.exp(-tea[:, :, None]*[.64, 1.39, 2.6])
    rgba[:, :, :3] = [.16, .075, .022] + [.84, .91, .91]*transmission
    return rgba


def from_actors(objects):
    import bpy

    # 原 JPEG 为 sRGB，按原分辨率拼版；盘在上、蛋在下，留出 mip 采样边。
    images = [_pixels(obj) for obj in objects]
    pad = 16
    width = max(im.shape[1] for im in images)
    height = sum(im.shape[0] + 2*pad for im in images)
    atlas = np.empty((height, width, 4), np.float32)
    parts = []
    top = 0
    for mobile, (obj, im) in enumerate(zip(objects, images)):
        mesh = obj.data
        if mobile:
            im = _tea_pattern(im)
            xyz = _egg_white(np.array([p.co for p in mesh.vertices]), np.array(obj.matrix_world))
        else:
            xyz = np.array([obj.matrix_world @ p.co for p in mesh.vertices])
        h, w, _ = im.shape
        atlas[top:top+h+2*pad] = np.pad(im[::-1], ((pad, pad), (0, width-w), (0, 0)), mode="edge")
        # glTF 纹理按面角存储 UV；同一点跨接缝时不能互相覆盖。
        loops = np.array([(l.vertex_index, *uv.uv)
                          for l, uv in zip(mesh.loops, mesh.uv_layers.active.data)])
        corners, ids = np.unique(loops, axis=0, return_inverse=True)
        # 复用 V19 卤汁的线性乘色，转换到着色器约定的 sRGB 乘子。
        rgb = 1.055*np.array([1., .79, .56])**(1/2.4)-.055 if mobile else 1.
        v = _rows(xyz[corners[:, 0].astype(int)], rgb, .17 if mobile else .24, mobile)
        v[:, 12] = corners[:, 1]*w/width
        v[:, 13] = (top + pad + (1.-corners[:, 2])*h)/height
        parts.append((v, ids.reshape(-1, 3)))
        top += h + 2*pad
    # Blender 图像缓冲区从底行开始，手机 UV 从 PNG 顶行开始。
    target = bpy.data.images.new("青花与茶纹", width, height, alpha=False)
    target.pixels.foreach_set(atlas[::-1].ravel())
    target.pack()
    return *_assemble(parts, textured=True), target.packed_file.data


def main():
    from feast_plates import soy_milk, tea_egg
    from recipes import MENU, dish

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("native", type=Path)
    parser.add_argument("actors", type=Path)
    menu = {recipe.slug: recipe for recipe in MENU}
    trays = ("tea_egg", "soy_milk", *menu)
    parser.add_argument("--only", nargs="+", choices=trays)
    opt = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    opt.out.mkdir(parents=True, exist_ok=True)
    for slug in opt.only or trays:
        path = opt.out / (slug + ".tray")
        if path.exists():
            raise FileExistsError(path)
        png = b""
        if slug == "tea_egg":
            objects, _ = tea_egg(opt.actors)
            v, f, png = from_actors(objects)
        else:
            k = soy_milk() if slug == "soy_milk" else dish(menu[slug], opt.native)
            v, f = from_kitchen(k)
        v, f = refine_tops(v, f)
        bake(v, f)
        data = pack(v, f, png)
        with path.open("xb") as out:
            out.write(data)
        print("TRAY", slug, len(v), "vertices", len(f), "triangles", len(data), "bytes", flush=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--mobile"]:
        parser = argparse.ArgumentParser(description="按官方食器的图集布局压缩 TR01")
        parser.add_argument("--mobile", nargs=2, type=Path, metavar=("目录", "报告"))
        finish_trays(*parser.parse_args().mobile)
    else:
        main()
