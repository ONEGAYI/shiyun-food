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


def export(packs, out, key, *, info=None, previous=None, base_url=""):
    import market_publish

    info = metadata() if info is None else info
    with tempfile.TemporaryDirectory(dir=BUILD) as temp:
        stage = Path(temp) / "market"
        payload = market_publish.publish(packs, info, stage, key, previous=previous, base_url=base_url)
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
    parser.add_argument("--previous", type=Path, help="上一批签名目录，沿用未变化的下载地址")
    parser.add_argument("--base-url", default="", help="固定版本的 HTTPS 目录")
    keys = parser.add_mutually_exclusive_group(required=True)
    keys.add_argument("--demo", action="store_true", help="仅供离线联调，临时签名身份不会保存")
    keys.add_argument("--key", type=Path, help="制作者自己管理的 P-256 PEM 密钥路径，不放在源码仓内")
    args = parser.parse_args()
    try:
        from cryptography.hazmat.primitives.asymmetric import ec
        from cryptography.hazmat.primitives.serialization import load_pem_private_key
        if args.demo and (args.previous or args.base_url):
            raise ValueError("临时签名仅供本地试用，不能延续历史版本或发布到远端")
        if args.key and args.key.resolve().is_relative_to(ROOT):
            raise ValueError("请将签名文件保存在仓库外")
        key = ec.generate_private_key(ec.SECP256R1()) if args.demo else load_pem_private_key(
            args.key.read_bytes(), password=None)
        BUILD.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=BUILD) as temp:
            load_tools(args.sdk, Path(temp) / "sdk")
            export([args.release / (name + ".sypack") for name in PACKS], args.release / "market", key,
                   previous=args.previous, base_url=args.base_url)
        print("市场交付：", args.release / "market")
    except (OSError, ImportError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
