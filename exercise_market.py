"""离线联调：生成首批目录与仅咖啡升级的下一批，不发布。"""
import argparse
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile

from build import BUILD, LOCK, ROOT
from market import export, load_tools, metadata, release_packs


def check_split(packs, target):
    from market_publish import read_index
    data = read_index(target / "shiyun-index.json")
    assert data["namespace"] == "shiyun"
    rows = {row["id"]: row for row in data["foods"]}
    info = metadata()
    assert rows.keys() == {"shiyun:food/" + key for key in info["versions"]}
    assert {key for key, row in rows.items() if row["featured"]} == {
        "shiyun:food/" + key for key in info["featured"]}
    assert {key: row["theme"] for key, row in rows.items()} == {
        "shiyun:food/" + key: theme for theme, keys in info["themes"].items() for key in keys}
    checked = 0
    with ZipFile(target / "shiyun-offline.zip") as offline:
        for path in packs:
            with ZipFile(path) as original:
                for name in original.namelist():
                    if not name.startswith("assets/shiyun/food/") or not name.endswith("/food.json"):
                        continue
                    prefix = name.removesuffix("food.json")
                    row = rows["shiyun:food/" + prefix.split("/")[3]]
                    single = target / row["url"]
                    assert row["bytes"] == single.stat().st_size
                    assert offline.read(row["url"]) == single.read_bytes()
                    with ZipFile(single) as dish:
                        for asset in original.namelist():
                            if asset.startswith(prefix):
                                assert original.read(asset) == dish.read(asset), asset
                        for tag in json.loads(dish.read(name))["tags"]:
                            definition = "assets/" + tag.replace(":", "/") + ".json"
                            assert original.read(definition) == dish.read(definition)
                            facet = json.loads(dish.read(definition))["facet"]
                            assert "assets/" + facet.replace(":", "/") + ".json" in dish.namelist()
                    checked += 1
    assert checked == len(rows)
    return rows


def coffee_update(packs, work):
    """只替换整包中咖啡的描述，保留其余文件和原交付顺序。"""
    entry = "assets/shiyun/food/coffee/food.json"
    owners = []
    for path in packs:
        with ZipFile(path) as archive:
            if entry in archive.namelist():
                owners.append(path)
    if len(owners) != 1:
        raise ValueError("咖啡必须且只能出现在一个整包中")
    original = owners[0]
    updated = work / original.name
    with ZipFile(original) as src, ZipFile(updated, "x") as dest:
        for item in src.infolist():
            content = src.read(item)
            if item.filename == entry:
                food = json.loads(content)
                food["description"] = "一杯点缀白色奶泡拉花的咖啡。"
                content = json.dumps(food, ensure_ascii=False).encode()
            dest.writestr(item, content)
    return [updated if pack == original else pack for pack in packs]


def exercise(package, release, output):
    BUILD.mkdir(exist_ok=True)
    if output.exists():
        raise ValueError("指定一个新目录，避免覆盖上一组待验收样本")
    with tempfile.TemporaryDirectory(dir=BUILD) as tmp:
        work = Path(tmp)
        load_tools(package, work / "sdk")
        originals = release_packs(release)
        v1, v2 = output / "market", output / "coffee-update"
        export(originals, v1)
        first = check_split(originals, v1)

        new = coffee_update(originals, work)
        info = metadata()
        info["revision"] += 1
        info["versions"]["coffee"] = "1.0.1"
        export(new, v2, info=info, previous=v1 / "shiyun-index.json")
        second = check_split(new, v2)
        changed = [dish for dish in first if first[dish]["sha256"] != second[dish]["sha256"]]
        assert changed == ["shiyun:food/coffee"], changed
        print(f"{len(first)} 道 × 2 批，{len(info['featured'])} 道精选，所有资产和标签均已核对")
        print("只更新", changed[0], second[changed[0]]["bytes"], "B")
        print(v1 / "shiyun-offline.zip")
        print(v2 / "shiyun-offline.zip")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--sdk", type=Path, default=ROOT / "sdk" / LOCK["file"])
    cli.add_argument("--release", type=Path, default=BUILD / "release")
    cli.add_argument("--output", type=Path, default=BUILD / "demo")
    args = cli.parse_args()
    exercise(args.sdk, args.release, args.output)
