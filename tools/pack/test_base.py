"""用普通 build 命令和正式烘焙原件对照。无重资产时只跑独立的排序与清单测试。"""
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import sypack

CLI = Path(sypack.__file__).with_name("cli.py")
ART = Path(__file__).resolve().parents[2] / "art" / "pack"


class BasePackTest(unittest.TestCase):
    def test_build_keeps_author_food_order_and_does_not_package_the_order_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            root = out / "src"
            subprocess.run([sys.executable, "-B", CLI, "init", root], check=True)
            tea = root / "assets/home/food/tea/food.json"
            tea.parent.mkdir()
            tea.write_text('{"name":"茶"}', encoding="utf-8")
            order = out / "foods.txt"
            order.write_text("home:food/tea\nhome:food/noodles\n", encoding="utf-8")
            cmd = [sys.executable, "-B", CLI, "build", root, "-o", out / "demo.sypack", "--food-order", order]
            subprocess.run(cmd, check=True)
            with zipfile.ZipFile(out / "demo.sypack") as archive:
                self.assertEqual(["manifest.json", "assets/home/food/tea/food.json",
                                  "assets/home/food/noodles/food.json"], archive.namelist())
            order.write_text("home:food/unknown\n", encoding="utf-8")
            self.assertNotEqual(0, subprocess.run(cmd).returncode)

    def test_budget_report_includes_the_full_food_directory(self):
        from base import inventory
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            archive = folder / "pack.zip"
            report = folder / "catalog.csv"
            with zipfile.ZipFile(archive, "w") as out:
                prefix = "assets/shiyun/food/new/"
                out.writestr(prefix + "food.json", '{"name":"新菜","categories":["主食"]}')
                out.writestr(prefix + "model.tray", struct.pack("<4sIII", b"TR01", 4, 6, 0))
                out.writestr(prefix + "textures/a.png", b"extra")
                out.writestr(prefix + "preview.webp", b"photo")
                out.writestr(prefix + "lettering.png", b"ink")
            inventory(archive, [{"id": "new", "model": "new"}], report)
            import csv
            with report.open(encoding="utf-8") as stream, zipfile.ZipFile(archive) as z:
                record = next(csv.DictReader(stream))
                self.assertEqual(sum(x.compress_size for x in z.infolist()), int(record["packed_bytes"]))

    def test_only_existing_official_models_get_their_delivery_exceptions(self):
        from base import inventory
        limits = {"egg": 900, "braise": 1600, "new": 850, "tea": 1, "soup": 1}
        rows = [{"id": key, "model": "tea_egg" if key == "egg" else key} for key in limits]
        with tempfile.TemporaryDirectory() as tmp:
            archive, report = Path(tmp) / "pack.zip", Path(tmp) / "catalog.csv"

            def check(extra_byte="", extra_face=""):
                # 用不压缩的 ZIP 精确控制每菜占用，另含两份小菜保障整包仍低于平均上限。
                with zipfile.ZipFile(archive, "w") as out:
                    for key, kib in limits.items():
                        prefix = f"assets/shiyun/food/{key}/"
                        count = (72000 if key == "braise" else 50000) + (key == extra_face)
                        files = {"food.json": b'{"name":"sample","categories":[]}',
                                 "model.tray": struct.pack("<4sIII", b"TR01", 4, 3*count, 0),
                                 "lettering.png": b"i", "preview.webp": b"p"}
                        remaining = kib*1024 - sum(map(len, files.values()))
                        files["textures/a.png"] = bytes(remaining + (key == extra_byte))
                        for name, data in files.items():
                            out.writestr(prefix + name, data)
                inventory(archive, rows, report)

            check()
            for key in ("egg", "braise", "new"):
                with self.subTest(key=key), self.assertRaisesRegex(ValueError, f"{key}.*{limits[key]} KiB.*超出 1 B"):
                    check(extra_byte=key)
                with self.assertRaisesRegex(ValueError, f"{key}.*{72001 if key == 'braise' else 50001}"):
                    check(extra_face=key)

    def test_new_foods_keep_their_filling_and_search_terms(self):
        rows = json.loads((ART / "catalog.json").read_text(encoding="utf-8"))["foods"]
        by_id = {row["id"]: row for row in rows}
        expected = {
            "coffee": ("咖啡", "饮品", "拿铁", {"rich", "brewed", "egg_milk"}),
            "fried_meat_pie": ("炸肉饼", "主食", "炸肉馅饼", {"fried", "wheat", "meat"}),
            "kao_leng_mian": ("烤冷面", "主食", "东北烤冷面", {"pan_fried", "egg_milk"}),
            "cheung_fun": ("肠粉", "主食", "鲜虾肠粉", {"steamed", "grains", "seafood"}),
        }
        self.assertEqual("粢饭团", by_id["rice_roll"]["name"])
        for key, (name, group, alias, tags) in expected.items():
            with self.subTest(key=key):
                self.assertIn(key, by_id)
                row = by_id[key]
                self.assertEqual((key, name), (row["model"], row["name"]))
                self.assertIn(group, row["categories"])
                self.assertTrue(tags <= set(row["tags"]))
                self.assertIn(alias, row["aliases"])
                self.assertTrue(row["description"].strip())

    def test_lunch_dishes_fit_plates_or_standalone_staples(self):
        rows = json.loads((ART / "catalog.json").read_text(encoding="utf-8"))["foods"]
        menu = {r["name"]: r for r in rows}
        groups = {
            "主菜": ("青椒肉丝 农家小炒肉 鱼香肉丝 糖醋里脊 红烧排骨 宫保鸡丁 可乐鸡翅 土豆炖牛腩 酸菜鱼 油焖大虾 "
                   "辣子鸡 黄焖鸡 土豆烧鸡 白切鸡 黑椒牛柳 小炒黄牛肉 葱爆牛肉 水煮鱼 清蒸鲈鱼 红烧鱼 虾仁滑蛋"),
            "配菜": ("番茄炒蛋 麻婆豆腐 肉末茄子 酸辣土豆丝 青椒炒蛋 韭菜炒蛋 苦瓜炒蛋 家常豆腐 地三鲜 "
                   "干煸四季豆 手撕包菜 蒜蓉生菜 清炒西兰花 香菇油菜 干锅花菜 醋溜白菜"),
            "主食": "蛋炒饭 扬州炒饭 腊肠炒饭 干炒牛河 肉丝炒米粉 鸡蛋炒面 肉丝炒面 白米饭",
            "汤羹": "紫菜蛋花汤",
        }
        for group, names in groups.items():
            self.assertFalse(set(names.split()) - menu.keys(), group)
            for name in names.split():
                row = menu[name]
                self.assertIn(group, row["categories"], name)
                self.assertEqual(row["id"], row["model"])
                self.assertTrue(row["description"].strip(), name)
                self.assertTrue(row["aliases"], name)
        for name in "蛋炒饭 扬州炒饭 腊肠炒饭 干炒牛河 肉丝炒米粉 鸡蛋炒面 肉丝炒面".split():
            tags = menu[name]["tags"]
            self.assertIn("stir_fried", tags, name)
            self.assertIn("wheat" if name.endswith("炒面") else "grains", tags, name)
        self.assertTrue({"egg_milk", "meat", "produce"} <= set(menu["腊肠炒饭"]["tags"]))
        self.assertTrue({"seafood", "beans", "egg_milk"} <= set(menu["扬州炒饭"]["tags"]))
        self.assertIn("stewed", menu["土豆炖牛腩"]["tags"])
        self.assertIn("sweet_sour", menu["糖醋里脊"]["tags"])
        self.assertIn("hot_sour", menu["酸辣土豆丝"]["tags"])
        for name in ("虾仁滑蛋", "青椒炒蛋", "韭菜炒蛋", "苦瓜炒蛋"):
            self.assertIn("蛋品", menu[name]["categories"])
            self.assertTrue({"egg_milk", "stir_fried"} <= set(menu[name]["tags"]), name)
        for name, method in (("水煮鱼", "boiled"), ("清蒸鲈鱼", "steamed"), ("红烧鱼", "braised")):
            self.assertTrue({"seafood", method} <= set(menu[name]["tags"]), name)
        self.assertIn("beans", menu["家常豆腐"]["tags"])
        self.assertIn("produce", menu["清炒西兰花"]["tags"])

    def test_bowls_and_tea_shop_are_searchable_and_categorized(self):
        rows = json.loads((ART / "catalog.json").read_text(encoding="utf-8"))["foods"]
        menu = {r["name"]: r for r in rows}
        for group, names in (
            ("汤羹", "番茄蛋汤 酸辣汤 菌菇豆腐汤 冬瓜排骨汤 玉米胡萝卜鸡汤 萝卜牛肉汤"),
            ("主食", "咖喱鸡排饭 照烧鸡腿饭 广式叉烧饭 鳗鱼饭 肥牛饭 腊味煲仔饭 "
                     "猪肉白菜水饺 牛肉锅贴 兰州牛肉面 重庆小面 螺蛳粉 桂林米粉"),
            ("饮品", "珍珠奶茶 柠檬茶 牛奶 鲜榨橙汁"),
            ("点心", "杨枝甘露"),
        ):
            for name in names.split():
                with self.subTest(name=name):
                    self.assertIn(name, menu)
                    self.assertIn(group, menu[name]["categories"])
                    self.assertTrue(menu[name]["aliases"])
                    self.assertTrue(menu[name]["description"].strip())
        self.assertIn("兰州拉面", menu["兰州牛肉面"]["aliases"])
        self.assertIn("pan_fried", menu["牛肉锅贴"]["tags"])
        self.assertIn("南京锅贴", menu["牛肉锅贴"]["aliases"])
        self.assertIn("grains", menu["桂林米粉"]["tags"])
        self.assertIn("hot_sour", menu["螺蛳粉"]["tags"])
        self.assertIn("seafood", menu["鳗鱼饭"]["tags"])

    @staticmethod
    def write_market_pack(path, food, *, omit=None, manifest=None):
        with zipfile.ZipFile(path, "w") as archive:
            if manifest is None:
                manifest = {"id": "@shiyun/" + path.stem}
            archive.writestr("manifest.json", json.dumps(manifest))
            for file in ("food.json", "model.tray", "lettering.png", "preview.webp"):
                if file != omit:
                    archive.writestr(f"assets/shiyun/food/{food}/{file}", b"{}")

    def test_market_requires_a_complete_official_dish_before_publishing(self):
        from market import release_packs
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            catalog = {"packs": ["shop"], "foods": [{"id": "coffee", "pack": "shop"}]}
            source = root / "catalog.json"
            source.write_text(json.dumps(catalog), encoding="utf-8")
            path = root / "shop.sypack"
            for name in ("model.tray", "lettering.png", "preview.webp"):
                with self.subTest(missing=name):
                    self.write_market_pack(path, "coffee", omit=name)
                    with self.assertRaisesRegex(ValueError, f"coffee/{name}"):
                        release_packs(root)
            with self.subTest(field="manifest"):
                self.write_market_pack(path, "coffee", manifest=[])
                with self.assertRaisesRegex(ValueError, "shop.sypack"):
                    release_packs(root)
            for foods in (None, [None]):
                with self.subTest(foods=foods):
                    source.write_text(json.dumps(dict(catalog, foods=foods)), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "foods"):
                        release_packs(root)

    def test_build_and_market_follow_declared_packs_even_after_reordering_or_removal(self):
        import base
        from market import release_packs
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for keys in (["seasonal", "base", "local"], ["local", "base"]):
                catalog = {"packs": keys, "foods": [{"id": k, "pack": k} for k in keys]}
                (root / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
                expected = {k: root / (k + ".sypack") for k in keys}
                with patch.object(base, "ART", root), patch.object(base.collection, "build") as assemble:
                    base.build(root / "bake", root, root / "catalog.csv")
                    options = assemble.call_args.kwargs
                    self.assertEqual(list(expected.items()), list(options["outputs"].items()))
                    self.assertEqual({k: root / "manifests" / (k + ".json") for k in keys}, options["manifests"])
                for key, path in expected.items():
                    self.write_market_pack(path, key)
                self.assertEqual(list(expected.values()), release_packs(root))
                catalog["foods"][0]["pack"] = "base"
                (root / "catalog.json").write_text(json.dumps(catalog), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, keys[0]):
                    release_packs(root)

    def test_dishes_keep_their_categories_and_search_terms(self):
        rows = json.loads((ART / "catalog.json").read_text(encoding="utf-8"))["foods"]
        by_id = {r["id"]: r for r in rows}
        for key, name, group, tags in (
            ("sushi", "寿司", "主食", {"grains", "seafood"}),
            ("onigiri", "饭团", "主食", {"grains", "seafood"}),
            ("tonkatsu", "日式炸猪排", "主菜", {"fried", "meat"}),
            ("bibimbap", "石锅拌饭", "主食", {"grains", "mixed", "produce", "beans", "egg_milk", "meat"}),
            ("tteokbokki", "韩式炒年糕", "主食", {"spicy", "grains", "seafood", "egg_milk"}),
            ("smashed_cucumber", "拍黄瓜", "配菜", {"mixed", "produce"}),
            ("wood_ear_salad", "凉拌木耳", "配菜", {"mixed", "produce"}),
            ("fuqi_feipian", "夫妻肺片", "配菜", {"spicy", "meat", "produce"}),
            ("braised_duck_leg", "卤鸭腿", "主菜", {"braised", "meat", "produce"}),
            ("spiced_beef", "酱牛肉", "主菜", {"braised", "meat"}),
            ("croissant", "牛角包", "主食", {"baked", "wheat"}),
            ("toast", "吐司", "主食", {"baked", "wheat"}),
            ("egg_tart", "蛋挞", "点心", {"baked", "egg_milk"}),
            ("pineapple_bun", "菠萝包", "点心", {"baked", "wheat"}),
            ("bagel", "贝果", "主食", {"baked", "wheat"}),
            ("doughnut", "甜甜圈", "点心", {"fried", "sweet"}),
            ("fruit_platter", "水果拼盘", "点心", {"produce", "cold"}),
            ("chicken_salad", "鸡胸肉沙拉", "主菜", {"mixed", "meat", "produce"}),
            ("avocado_salad", "牛油果沙拉", "配菜", {"mixed", "produce", "egg_milk"}),
            ("oatmeal", "燕麦碗", "主食", {"boiled", "grains"}),
            ("malatang", "麻辣烫", "主菜", {"spicy", "boiled", "meat", "seafood"}),
            ("maocai", "冒菜", "主菜", {"spicy", "boiled", "produce"}),
            ("mala_pot", "麻辣香锅", "主菜", {"spicy", "stir_fried", "meat", "seafood"}),
            ("chuanchuan", "串串香", "主菜", {"spicy", "boiled", "meat", "seafood"}),
            ("nine_grid_hotpot", "九宫格火锅", "主菜", {"spicy", "boiled"}),
            ("lamb_skewers", "羊肉串", "主菜", {"meat", "baked"}),
            ("grilled_wings", "烤鸡翅", "主菜", {"baked", "meat"}),
            ("grilled_eggplant", "烤茄子", "配菜", {"baked", "produce"}),
            ("grilled_oysters", "烤生蚝", "主菜", {"baked", "seafood"}),
            ("crayfish", "小龙虾", "主菜", {"spicy", "seafood"}),
            ("fried_skewers", "炸串", "点心", {"fried", "produce", "meat", "beans", "grains"}),
            ("steak", "牛排", "主菜", {"pan_fried", "meat", "produce"}),
            ("spaghetti", "意大利面", "主食", {"wheat", "meat", "produce", "egg_milk"}),
            ("pizza", "披萨", "主食", {"baked", "wheat", "egg_milk", "meat"}),
            ("baked_rice", "焗饭", "主食", {"baked", "grains", "egg_milk", "seafood"}),
            ("mushroom_soup", "奶油蘑菇汤", "汤羹", {"egg_milk", "produce"}),
            ("burger", "汉堡", "主食", {"meat", "wheat"}),
            ("french_fries", "薯条", "配菜", {"fried", "produce"}),
            ("ramen", "拉面", "主食", {"boiled", "wheat"}),
            ("fried_chicken", "炸鸡", "主菜", {"fried", "meat"}),
            ("cola", "可乐", "饮品", {"cold", "sugar"}),
            ("ice_cream", "冰淇淋", "点心", {"cold", "egg_milk"}),
        ):
            row = by_id[key]
            self.assertEqual((name, key), (row["name"], row["model"]))
            self.assertIn(group, row["categories"])
            self.assertTrue(tags <= set(row["tags"]), name)
            self.assertTrue(row["aliases"] and row["description"].strip(), name)

        self.assertIn("鱼丸", by_id["malatang"]["description"])
        self.assertNotIn("beans", by_id["malatang"]["tags"])

    def test_official_rows_have_no_missing_labels_or_duplicate_ids(self):
        source = json.loads((ART / "catalog.json").read_text(encoding="utf-8"))
        rows = source["foods"]
        original = set("shaomai har_gow soy_milk egg lava_bun buns huajuan custard braise wontons congee "
                       "soy_cruller yogurt scallion_pie jianbing roujiamo hot_noodles hulatang rice_roll "
                       "sandwich corn_yam".split())
        self.assertTrue(original <= {row["id"] for row in rows})
        self.assertEqual(len(rows), len({row["model"] for row in rows}))
        self.assertEqual(len(rows), len({row["id"] for row in rows}))
        facets = source["facets"]
        self.assertEqual("冲调", facets["method"]["tags"].get("brewed"))
        self.assertEqual("炒制", facets["method"]["tags"].get("stir_fried"))
        self.assertEqual("炖煮", facets["method"]["tags"].get("stewed"))
        self.assertEqual("酸甜", facets["flavor"]["tags"].get("sweet_sour"))
        self.assertEqual("酸辣", facets["flavor"]["tags"].get("hot_sour"))
        self.assertEqual("冷制", facets["method"]["tags"].get("cold"))
        self.assertEqual("糖", facets["ingredient"]["tags"].get("sugar"))
        self.assertEqual(26, sum(len(f["tags"]) for f in facets.values()))
        for row in rows:
            self.assertTrue(row["categories"])
            tags = set(row["tags"])
            for axis in facets.values():
                self.assertTrue(tags.intersection(axis["tags"]), row)
                tags.difference_update(axis["tags"])
            self.assertFalse(tags)

    @unittest.skipUnless(os.getenv("SHIYUN_PACK_DIR") or os.getenv("SHIYUN_BASE_PACK"),
                         "请同时提供 SHIYUN_PACK_DIR 和 SHIYUN_BAKED")
    def test_official_meshes_letters_and_egg_atlas_match_the_original_bake(self):
        import numpy as np
        from PIL import Image
        from io import BytesIO
        from tray_model import validate

        def arrays(data):
            _, n, m, _ = struct.unpack_from("<4sIII", data)
            return (np.frombuffer(data, "<f4", n*14, 16).reshape(-1, 14),
                    np.frombuffer(data, "<u4", m, 16 + n*56).reshape(-1, 3))

        source = json.loads((ART / "catalog.json").read_text(encoding="utf-8"))
        root = Path(os.environ["SHIYUN_BAKED"])
        from contextlib import ExitStack
        from pack_list import pack_keys
        directory = os.getenv("SHIYUN_PACK_DIR")
        with ExitStack() as stack:
            packs = {}
            for name in pack_keys(source):
                if directory:
                    path = Path(directory) / (name + ".sypack")
                else:
                    key = "SHIYUN_" + name.upper().replace("-", "_") + "_PACK"
                    path = Path(os.environ.get(key, Path(os.environ["SHIYUN_BASE_PACK"]).with_name(name + ".sypack")))
                pack = packs[name] = stack.enter_context(zipfile.ZipFile(path))
                self.assertEqual("@shiyun/" + name, json.loads(pack.read("manifest.json"))["id"])
                expected = ["assets/shiyun/food/" + item["id"] + "/" for item in source["foods"]
                            if item["pack"] == name]
                folders = [p.removesuffix("food.json") for p in pack.namelist() if p.endswith("/food.json")]
                self.assertEqual(expected, folders, name)
                self.assertEqual(set(expected), {"/".join(p.split("/")[:4]) + "/" for p in pack.namelist()
                                                 if p.startswith("assets/shiyun/food/")})
            for row in source["foods"]:
                pack = packs[row["pack"]]
                folder = "assets/shiyun/food/" + row["id"] + "/"
                key = row["model"]
                food = json.loads(pack.read(folder + "food.json"))
                self.assertEqual(["shiyun:tag/" + key for key in row["tags"]], food["tags"])
                for tag in food["tags"]:
                    entry = json.loads(pack.read("assets/" + tag.replace(":", "/") + ".json"))
                    self.assertIn("assets/" + entry["facet"].replace(":", "/") + ".json", pack.namelist())
                for field in ("name", "categories", "aliases", "description"):
                    self.assertEqual(row.get(field), food.get(field), (key, field))
                mesh = "dinner-bowl" if key == "braise" else "feast-trays"
                signs = "dinner-bowl" if key == "braise" else "feast-signs"
                original = (root / mesh / "assets/feast/mesh" / (key + ".tray")).read_bytes()
                title = (root / signs / "assets/feast/ink" / (key + ".png")).read_bytes()
                self.assertEqual(title, pack.read(folder + "lettering.png"))
                with Image.open(pack.open(folder + "preview.webp")) as image:
                    self.assertEqual((192, 152), image.size)
                    self.assertIsNotNone(image.getbbox())
                new = pack.read(folder + "model.tray")
                if key != "tea_egg":
                    self.assertEqual(original, new)
                    continue
                old, faces = arrays(original)
                points, indices = arrays(new)
                np.testing.assert_array_equal(old[:, :12], points[:, :12])
                atlas = Image.open(BytesIO(original[16+old.nbytes+faces.nbytes:]))
                first = 0
                for slot in validate(new):
                    mobile = int(slot.name == "egg")
                    top, width, height = (1200, 1024, 512) if mobile else (16, 896, 1152)
                    mask = old[:, 11] == mobile
                    count = slot.count // 3
                    np.testing.assert_array_equal(faces[mask[faces[:, 0]]], indices[first:first+count])
                    first += count
                    np.testing.assert_allclose(points[mask, 12:] * [width, height] + [0, top],
                                               old[mask, 12:] * atlas.size, rtol=0, atol=.0002)
                    with Image.open(pack.open(folder + "textures/" + slot.name + ".png")) as image:
                        if atlas.crop((0, top, width, top+height)).getcolors(256) is not None:
                            self.assertEqual(image.mode, "P", "拆槽不应把索引图展开成 24 位")
                        self.assertEqual(atlas.crop((0, top, width, top + height)).convert("RGB").tobytes(),
                                         image.convert("RGB").tobytes())
                    self.assertEqual(slot.name + "-v1", slot.layout)
                self.assertEqual(21888, first)
