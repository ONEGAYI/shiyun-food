"""离线制作边界：旧餐品身份、可选入口、套件校验和失败恢复。"""
from pathlib import Path
import json
import tempfile
import unittest
import zipfile


ROOT = Path(__file__).resolve().parent


class FoodBuildTest(unittest.TestCase):
    def test_catalog_is_complete_and_old_keys_still_resolve(self):
        catalog = json.loads((ROOT / "art/pack/catalog.json").read_text(encoding="utf-8"))
        old = json.loads((ROOT / "catalog/history/base-1.2.0.json").read_text(encoding="utf-8"))
        ids = {row["model"]: row["id"] for row in catalog["foods"]}
        self.assertEqual(len(ids), len(catalog["foods"]))
        self.assertEqual(len(set(ids.values())), len(ids))
        self.assertEqual(48, len(old))
        self.assertEqual("egg", old["tea_egg"])
        for model, food in old.items():
            self.assertEqual(food, ids.get(model), model)

    def test_physical_packs_cover_the_batch_without_changing_food_identities(self):
        art = ROOT / "art/pack"
        catalog = json.loads((art / "catalog.json").read_text(encoding="utf-8"))
        keys = catalog["packs"]
        self.assertTrue(keys)
        self.assertEqual(len(keys), len(set(keys)))
        self.assertEqual(set(keys), {food["pack"] for food in catalog["foods"]})
        manifests = {path.stem: path for path in (art / "manifests").glob("*.json")}
        self.assertEqual(set(keys), manifests.keys())
        for key in keys:
            manifest = json.loads(manifests[key].read_text(encoding="utf-8"))
            self.assertEqual("@shiyun/" + key, manifest["id"])

    def test_featured_cover_starter_themes_while_new_themes_are_optional(self):
        selection = json.loads((ROOT / "catalog/selection.json").read_text(encoding="utf-8"))
        catalog = json.loads((ROOT / "art/pack/catalog.json").read_text(encoding="utf-8"))
        self.assertEqual(16, len(selection["featured"]))
        self.assertEqual(16, len(set(selection["featured"])))
        self.assertEqual(17, len(selection["themes"]))
        self.assertCountEqual([f["id"] for f in catalog["foods"]],
                              [key for group in selection["themes"].values() for key in group])
        optional = {
            "火锅与麻辣烫": "malatang maocai mala_pot chuanchuan nine_grid_hotpot",
            "烧烤与夜宵": "lamb_skewers grilled_wings grilled_eggplant grilled_oysters crayfish fried_skewers",
            "西式正餐": "steak spaghetti pizza baked_rice mushroom_soup",
            "日韩料理": "sushi onigiri tonkatsu bibimbap tteokbokki",
            "凉菜与卤味": "smashed_cucumber wood_ear_salad fuqi_feipian braised_duck_leg spiced_beef",
            "面包与烘焙": "croissant toast egg_tart pineapple_bun bagel doughnut",
            "水果与轻食": "fruit_platter chicken_salad avocado_salad oatmeal",
        }
        self.assertTrue(optional.keys() <= selection["themes"].keys())
        for title, ids in selection["themes"].items():
            featured = set(ids).intersection(selection["featured"])
            if title in optional:
                self.assertCountEqual(optional[title].split(), ids, title)
                self.assertFalse(featured, title)
            else:
                self.assertTrue(featured, title)

    def test_compiler_uses_the_resolved_launcher_or_explicit_home(self):
        import os
        from build import compiler_args
        with tempfile.TemporaryDirectory(prefix="Local Kotlin ") as tmp:
            launcher = Path(tmp) / ("kotlinc.bat" if os.name == "nt" else "kotlinc")
            launcher.touch(mode=0o755)
            env = {"PATH": tmp}
            self.assertTrue(launcher.samefile(compiler_args(env, "java")[0]))
            env["KOTLINC"] = str(launcher)
            self.assertTrue(launcher.samefile(compiler_args(env, "java")[0]))
            env["KOTLIN_HOME"] = tmp
            self.assertEqual("java", compiler_args(env, "java")[0])
            self.assertIn("-Dkotlin.home=" + str(Path(tmp).resolve()), compiler_args(env, "java"))

    def test_an_unknown_compiler_identifies_the_missing_prerequisite(self):
        from build import compiler_args
        with self.assertRaisesRegex(ValueError, "KOTLINC"):
            compiler_args({"PATH": "", "KOTLINC": "no-such-kotlin-compiler-3888"}, "java")

    def test_same_version_cannot_substitute_another_sdk(self):
        from build import LOCK, unpack_sdk
        with tempfile.TemporaryDirectory() as tmp:
            package = Path(tmp) / "sdk.zip"
            with zipfile.ZipFile(package, "w") as z:
                z.writestr("SDK_VERSION", LOCK["version"] + "\n")
                z.writestr("tools/pack/collection.py", "raise RuntimeError()")
            dest = Path(tmp) / "sdk"
            with self.assertRaisesRegex(ValueError, "校验"):
                unpack_sdk(package, dest)
            self.assertFalse(dest.exists())

    def test_failed_publish_keeps_the_previous_release(self):
        from build import publish
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "release"
            path.mkdir()
            (path / "catalog.csv").write_bytes(b"old")
            with self.assertRaises(OSError):
                publish(Path(tmp) / "missing", path)
            self.assertEqual(b"old", (path / "catalog.csv").read_bytes())


if __name__ == "__main__":
    unittest.main()
