"""市场首装使用精选目录，公开交付不沿用构建暂存目录的权限。"""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile
from unittest.mock import Mock, patch

from build import publish

ROOT = Path(__file__).resolve().parent


class TransferTest(unittest.TestCase):
    def test_new_public_files_do_not_retain_private_scratch_identity(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            stage = root / "private" / "release"
            stage.mkdir(parents=True)
            src = stage / "base.sypack"
            src.write_bytes(b"content")
            old = src.stat()
            dest = root / "artifacts"
            publish(stage, dest)
            self.assertEqual(b"content", (dest / src.name).read_bytes())
            self.assertNotEqual(old.st_ino, (dest / src.name).stat().st_ino)

    def test_failure_at_last_rename_restores_old_tree(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            stage = root / "private" / "release"
            stage.mkdir(parents=True)
            (stage / "base.sypack").write_bytes(b"new")
            target = root / "release"
            target.mkdir()
            (target / "base.sypack").write_bytes(b"old")
            rename = Path.rename

            def locked(path, dest):
                if dest == target and (path / "base.sypack").read_bytes() == b"new":
                    raise PermissionError("occupied")
                return rename(path, dest)
            with patch.object(Path, "rename", locked), self.assertRaises(PermissionError):
                publish(stage, target)
            self.assertEqual(b"old", (target / "base.sypack").read_bytes())
            self.assertCountEqual(["private", "release"], [p.name for p in root.iterdir()])

    def test_failed_restore_preserves_backup_outside_private_stage(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "release"
            target.mkdir()
            (target / "base.sypack").write_bytes(b"old")
            rename = Path.rename

            def locked(path, dest):
                if dest == target:
                    raise PermissionError("occupied")
                return rename(path, dest)

            with TemporaryDirectory(dir=root) as work:
                stage = Path(work) / "release"
                stage.mkdir()
                (stage / "base.sypack").write_bytes(b"new")
                with patch.object(Path, "rename", locked), self.assertRaises(OSError):
                    publish(stage, target)
            remaining = list(root.glob("*/base.sypack"))
            self.assertEqual([b"old"], [p.read_bytes() for p in remaining])


class MarketTest(unittest.TestCase):
    """当前交付批次与增量样例。仅重组制作整包时，不用改通用构建入口。"""

    def test_current_release_keeps_the_planned_groups_and_titles(self):
        art = ROOT / "art/pack"
        catalog = json.loads((art / "catalog.json").read_text(encoding="utf-8"))
        expected = {
            "base": ("家常菜肴", 44, {"egg", "fuqi_feipian"}),
            "staples": ("米面主食", 26, {"braise", "ramen", "beef_potstickers"}),
            "breakfast": ("早餐与轻食", 22, {"soy_cruller", "oatmeal", "chicken_salad"}),
            "western": ("外食与聚餐", 25, {"sandwich", "maocai", "sushi", "mushroom_soup"}),
            "drinks-soups": ("汤饮与甜点", 19, {"congee", "coffee", "soy_milk"}),
        }
        self.assertEqual(list(expected), catalog.get("packs"))
        owners = {food["id"]: food["pack"] for food in catalog["foods"]}
        self.assertEqual(set(expected), set(owners.values()))
        for key, (title, count, examples) in expected.items():
            manifest = json.loads((art / "manifests" / (key + ".json")).read_text(encoding="utf-8"))
            self.assertEqual(("@shiyun/" + key, title), (manifest["id"], manifest["name"]))
            group = {name for name, owner in owners.items() if owner == key}
            self.assertEqual(count, len(group), key)
            self.assertFalse(examples - group, key)

    def test_market_expands_without_changing_the_starter_menu(self):
        from market import metadata
        info = metadata()
        self.assertEqual(136, len(info["versions"]))
        self.assertEqual(4, info["revision"])
        self.assertCountEqual(
            "buns huajuan steamed_rice egg_fried_rice pork_chow_mein pepper_pork kung_pao_chicken "
            "steamed_bass stir_fried_broccoli egg tomato_eggs homestyle_tofu burger congee "
            "seaweed_egg_soup soy_milk".split(), info["featured"])
        self.assertEqual("1.0.0", info["versions"]["coffee"])
        self.assertEqual(17, len(info["themes"]))

    def test_export_without_credentials_delivers_only_the_publishers_files(self):
        import market

        def publish_stub(packs, info, stage, **options):
            stage.mkdir()
            (stage / "shiyun-index.json").write_bytes(b"index")
            return {"foods": [{"id": "shiyun:food/" + name} for name in info["versions"]]}

        with TemporaryDirectory() as temp:
            dest = Path(temp) / "out"
            with patch.dict(sys.modules, {"market_publish": Mock(publish=publish_stub)}), \
                    patch.object(market, "BUILD", Path(temp)):
                market.export([], dest)
            self.assertEqual(["shiyun-index.json"], [p.name for p in dest.iterdir()])

    def test_coffee_upgrade_finds_its_only_owner_not_a_pack_position(self):
        from exercise_market import coffee_update
        with TemporaryDirectory() as temp:
            root = Path(temp)
            packs = [root / (key + ".sypack") for key in ("tea", "bread", "hot", "seasonal")]
            with ZipFile(packs[0], "w") as archive:
                archive.writestr("assets/shiyun/food/tea/food.json", "{}")
            with ZipFile(packs[1], "w"):
                pass
            with ZipFile(packs[2], "w"):
                pass
            entry = "assets/shiyun/food/coffee/food.json"
            with ZipFile(packs[-1], "w") as archive:
                archive.writestr(entry, '{"name":"咖啡"}')
                archive.writestr("extra", b"other")
            work = root / "sample"
            work.mkdir()
            updated = coffee_update(packs, work)
            self.assertEqual([*packs[:-1], work / packs[-1].name], updated)
            with ZipFile(updated[-1]) as changed, ZipFile(packs[-1]) as previous:
                self.assertIn("description", json.loads(changed.read(entry)))
                self.assertNotIn("description", json.loads(previous.read(entry)))
                self.assertEqual(b"other", changed.read("extra"))
            for broken in (packs[:-1], [*packs, packs[-1]]):
                with self.assertRaisesRegex(ValueError, "咖啡"):
                    coffee_update(broken, work)

    def test_recipe_without_version_is_not_silently_published(self):
        from market import metadata
        meta = json.loads((ROOT / "catalog/market.json").read_text(encoding="utf-8"))
        del meta["versions"]["coffee"]
        with self.assertRaisesRegex(ValueError, "coffee"):
            metadata(meta)


if __name__ == "__main__":
    unittest.main()
