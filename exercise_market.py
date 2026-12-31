"""离线联调：生成同一临时身份的首批目录与仅咖啡升级的下一批。不发布、不保存私钥。"""
import argparse
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile

from build import BUILD, LOCK, ROOT
from market import PACKS, export, load_tools, metadata


def check_split(packs, target):
    from market_publish import read_index
    data, fingerprint = read_index(target / "shiyun-index.json")
    rows = {row["id"]: row for row in data["foods"]}
    assert len(rows) == 77 and sum(r["featured"] for r in rows.values()) == 16
    assert len({r["theme"] for r in rows.values()}) == 10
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
    return fingerprint, rows


def exercise(package, release, output):
    from cryptography.hazmat.primitives.asymmetric import ec
    BUILD.mkdir(exist_ok=True)
    if output.exists():
        raise ValueError("指定一个新目录，避免覆盖上一组待验收样本")
    key = ec.generate_private_key(ec.SECP256R1())
    with tempfile.TemporaryDirectory(dir=BUILD) as tmp:
        work = Path(tmp)
        load_tools(package, work / "sdk")
        originals = [release / (name + ".sypack") for name in PACKS]
        v1, v2 = output / "market", output / "coffee-update"
        export(originals, v1, key)
        publisher, first = check_split(originals, v1)

        updated = work / "drinks-soups.sypack"
        with ZipFile(originals[1]) as src, ZipFile(updated, "w") as dest:
            for entry in src.infolist():
                content = src.read(entry)
                if entry.filename == "assets/shiyun/food/coffee/food.json":
                    food = json.loads(content)
                    food["description"] = "一杯点缀白色奶泡拉花的咖啡。"
                    content = json.dumps(food, ensure_ascii=False).encode()
                dest.writestr(entry, content)
        new = [originals[0], updated, originals[2]]
        info = metadata()
        info["revision"] += 1
        info["versions"]["coffee"] = "1.0.1"
        export(new, v2, key, info=info, previous=v1 / "shiyun-index.json")
        next_publisher, second = check_split(new, v2)
        assert next_publisher == publisher
        changed = [dish for dish in first if first[dish]["sha256"] != second[dish]["sha256"]]
        assert changed == ["shiyun:food/coffee"], changed
        print("77 道 × 2 批，16 道精选，所有资产和标签均已核对")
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
