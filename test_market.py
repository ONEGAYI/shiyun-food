"""市场首装使用精选目录，公开交付不沿用构建暂存目录的权限。"""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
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
    def test_market_expands_without_changing_the_starter_menu(self):
        from market import metadata
        info = metadata()
        self.assertEqual(100, len(info["versions"]))
        self.assertEqual(2, info["revision"])
        self.assertCountEqual(
            "buns huajuan steamed_rice egg_fried_rice pork_chow_mein pepper_pork kung_pao_chicken "
            "steamed_bass stir_fried_broccoli egg tomato_eggs homestyle_tofu burger congee "
            "seaweed_egg_soup soy_milk".split(), info["featured"])
        self.assertEqual("1.0.0", info["versions"]["coffee"])
        self.assertEqual(10, len(info["themes"]))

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

    def test_recipe_without_version_is_not_silently_published(self):
        from market import metadata
        meta = json.loads((ROOT / "catalog/market.json").read_text(encoding="utf-8"))
        del meta["versions"]["coffee"]
        with self.assertRaisesRegex(ValueError, "coffee"):
            metadata(meta)


if __name__ == "__main__":
    unittest.main()
