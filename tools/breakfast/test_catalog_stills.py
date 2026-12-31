"""从实际压缩食器验收图鉴，运行时传入目录。"""
from pathlib import Path
import sys
import unittest

import numpy as np
from PIL import Image


class Assets(unittest.TestCase):
    def check_folder(self, folder):
        from recipes import MENU
        expected = {r.slug for r in MENU} | {"tea_egg", "soy_milk"}
        self.assertEqual({p.stem for p in folder.glob("*.png")}, expected)
        for key in sorted(expected):
            path = folder / (key+".png")
            with Image.open(path) as im:
                self.assertEqual((im.size, im.mode), ((192, 152), "RGBA"))
                bounds = im.getchannel("A").getbbox()
                print(key, bounds, path.stat().st_size, "bytes")
                self.assertIsNotNone(bounds, key)
                x, y, r, b = bounds
                self.assertGreaterEqual(min(x, y, 192-r, 152-b), 3, key)
                self.assertLessEqual(max(abs(x+r-192), abs(y+b-152)), 4, key)
                self.assertGreater(max((r-x)/192, (b-y)/152), .85, key)
                rgba = np.array(im)
                inner = rgba[rgba[:, :, 3] == 255, :3]
                self.assertGreater(len(inner), 5000, key)
                self.assertGreater(inner.std(), 13, key)
                self.assertLessEqual(path.stat().st_size, 40*1024, key)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        unittest.main()
    else:
        Assets().check_folder(Path(sys.argv[1]))
