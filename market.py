"""从已经验收的官方整包制作餐品市场，不重烘焙，不访问网络。"""
import argparse
import json
from pathlib import Path
import sys
import tempfile
from zipfile import BadZipFile, ZipFile

from build import BUILD, CATALOG, LOCK, ROOT, publish, unpack_sdk


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def release_packs(release):
    """只读本批次声明的整包，不把散放在同目录的旧包一起发布。"""
    from pack_list import pack_keys
    from sypack import limit, require, unique

    source = json.loads((release / "catalog.json").read_text(encoding="utf-8"), object_pairs_hook=unique)
    groups = {key: [] for key in pack_keys(source)}
    rows = source.get("foods")
    require(isinstance(rows, list) and rows, "catalog.json 需要非空的 foods 数组")
    seen = set()
    for index, row in enumerate(rows):
        require(isinstance(row, dict), f"catalog.json 的 foods[{index}] 必须为餐品对象")
        food, key = row.get("id"), row.get("pack")
        require(isinstance(key, str) and key in groups, f"{food}：未知的整包归属 {key}")
        require(isinstance(food, str) and food and food not in seen, f"无效或重复的餐品 ID：{food}")
        seen.add(food)
        groups[key].append(f"assets/shiyun/food/{food}/")

    packs = []
    for key, expected in groups.items():
        path = release / (key + ".sypack")
        require(expected, f"{key} 没有餐品")
        with ZipFile(path) as archive:
            names = archive.namelist()
            require("manifest.json" in names, f"{path.name} 缺少 manifest.json")
            entry = archive.getinfo("manifest.json")
            require(entry.file_size <= limit(entry.filename), f"{path.name} 清单过大")
            manifest = json.loads(archive.read(entry), object_pairs_hook=unique)
            require(isinstance(manifest, dict) and manifest.get("id") == "@shiyun/" + key,
                    f"{path.name} 与包 ID 不符")
            foods = [p.removesuffix("food.json") for p in names if p.endswith("/food.json")]
            require(foods == expected, f"{path.name} 餐品或顺序与出厂目录不符")
            # 通用市场允许纯图片签；官方交付的餐品必须能在手机上完整上桌。
            available = set(names)
            for prefix in expected:
                for file in ("model.tray", "lettering.png", "preview.webp"):
                    require(prefix + file in available, f"{path.name} 缺少 {prefix}{file}")
        packs.append(path)
    return packs


def metadata(info=None):
    if info is None:
        info = read(ROOT / "catalog/market.json")
    rows = read(CATALOG)["foods"]
    ids = {row["id"] for row in rows}
    difference = ids.symmetric_difference(info["versions"])
    if difference:
        raise ValueError(f"请核对单菜版本：{sorted(difference)}")
    selection = read(ROOT / "catalog/selection.json")
    themes = [item for group in selection["themes"].values() for item in group]
    if len(themes) != len(ids) or set(themes) != ids:
        raise ValueError("每道餐品必须恰好归入一个主题")
    if info["namespace"] != "shiyun" or not set(selection["featured"]) <= ids:
        raise ValueError("官方命名空间或精选清单有误")
    return {**info, **selection}


def export(packs, out, *, info=None, previous=None, base_url=""):
    import market_publish

    info = metadata() if info is None else info
    with tempfile.TemporaryDirectory(dir=BUILD) as temp:
        stage = Path(temp) / "market"
        payload = market_publish.publish(packs, info, stage, previous=previous, base_url=base_url)
        if {row["id"] for row in payload["foods"]} != {"shiyun:food/" + x for x in info["versions"]}:
            raise ValueError("单菜目录与本次出厂成品不一致")
        publish(stage, out)


def load_tools(package, dest):
    unpack_sdk(package, dest)
    sys.path[:0] = [str(dest / name) for name in ("tools/pack", "tools/breakfast")]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk", type=Path, default=ROOT / "sdk" / LOCK["file"])
    parser.add_argument("--release", type=Path, default=BUILD / "release", help="本地整包成品目录")
    parser.add_argument("--previous", type=Path, help="上一批市场目录，沿用未变化的下载地址")
    parser.add_argument("--base-url", default="", help="固定版本的 HTTPS 目录")
    args = parser.parse_args()
    try:
        BUILD.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=BUILD) as temp:
            load_tools(args.sdk, Path(temp) / "sdk")
            export(release_packs(args.release), args.release / "market",
                   previous=args.previous, base_url=args.base_url)
        print("市场交付：", args.release / "market")
    except (OSError, ImportError, ValueError, BadZipFile, KeyError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
