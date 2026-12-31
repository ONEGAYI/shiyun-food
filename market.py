"""从已经验收的官方三包制作餐品市场，不重烘焙，不访问网络。"""
import argparse
import json
from pathlib import Path
import sys
import tempfile

from build import BUILD, CATALOG, LOCK, ROOT, publish, unpack_sdk

PACKS = ("base", "drinks-soups", "western")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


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
    parser.add_argument("--release", type=Path, default=BUILD / "release", help="本地三包成品目录")
    parser.add_argument("--previous", type=Path, help="上一批市场目录，沿用未变化的下载地址")
    parser.add_argument("--base-url", default="", help="固定版本的 HTTPS 目录")
    args = parser.parse_args()
    try:
        BUILD.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=BUILD) as temp:
            load_tools(args.sdk, Path(temp) / "sdk")
            export([args.release / (name + ".sypack") for name in PACKS], args.release / "market",
                   previous=args.previous, base_url=args.base_url)
        print("市场交付：", args.release / "market")
    except (OSError, ImportError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
