"""两份烤箱菜的切面、焗层和盛器；按手机原件的厘米坐标检查。"""
from collections import Counter
from dataclasses import replace
from math import hypot
import unittest

import numpy as np

from noodler import _Surface
from recipes import Recipe, dish
from test_wok_favorites_real import _pierced
from tray_mesh import RIGID


def _parts(k, name):
    return [p for p in k.parts if p.name == name]


class CheeseOven(unittest.TestCase):
    def _model(self, slug, name):
        k = dish(Recipe("cheese_oven", slug, name))
        self.assertLess(k.validate()["triangles"], 50000)
        for p in k.parts:
            edges = Counter((a, b) for f in p.faces for a, b in zip(f, f[1:]+f[:1]))
            self.assertTrue(all(n == edges[b, a] == 1 for (a, b), n in edges.items()), p.name)
            prefix = p.name.split(" · ")[0]
            self.assertEqual(prefix in RIGID, prefix in ("青釉", "釉碗"))
            if p.name in ("意式腊肠", "罗勒", "焗虾仁", "欧芹碎", "拌饭米粒"):
                self.assertFalse(_pierced(p), p.name)
        return k

    def test_pizza_slice_is_pulled_clear_and_topped_to_its_own_edge(self):
        k = self._model("pizza", "披萨")
        plate, = _parts(k, "青釉 · 黑陶盘")
        pie, = _parts(k, "披萨饼")
        wedge, = _parts(k, "披萨切角")
        # 切角的尖端已经离开饼心，在它两侧都能看到盘面。
        tip = min(wedge.verts, key=lambda v: hypot(*v[:2]))
        self.assertGreater(tip[0], 0)
        self.assertLess(tip[1], 0)
        bx, by, _ = np.asarray(pie.verts).T
        self.assertGreater(np.hypot(bx-tip[0], by-tip[1]).min(), .72)
        self.assertLess(np.ptp(wedge.verts, axis=0)[0], .66*np.ptp(bx))
        flat = max(hypot(x, y) for x, y, z in plate.verts if z == 0)
        drift = np.ptp(plate.verts, axis=0)[0]*hypot(.014, .0105)
        top = _Surface()
        for part in (pie, wedge):
            x, y, z = np.asarray(part.verts).T
            self.assertEqual(z.min(), 0.)
            self.assertLess(np.hypot(x, y).max()+drift, flat*np.cos(np.pi/96))
            self.assertGreater(z.max(), 1.5)
            self.assertLess(z[np.hypot(x, y) < 3].max(), 1.)
            red, green, blue = np.asarray(part.colors).T
            # 鼓边既有深焦斑也有切开后露出的浅色面瓤。
            self.assertGreater(np.count_nonzero((z > 1) & (red < 105)), 8)
            self.assertGreater(np.count_nonzero((z > .85) & (green > 183) & (blue > 112)), 6)
            # 气孔向内凹时不可戳穿饼皮。只在鼓边经过的方格内配对边与面。
            faces = np.asarray(part.faces)
            xy = np.asarray(part.verts)[:, :2]
            low, high = xy[faces].min(1), xy[faces].max(1)
            for corner in np.unique(2*np.floor(xy[z > .85]/2), axis=0):
                near = np.all((low <= corner+2) & (high >= corner), axis=1)
                self.assertFalse(_pierced(replace(part, faces=faces[near])), (part.name, corner))
            top.add(part)

        meat = _parts(k, "意式腊肠")
        self.assertGreaterEqual(len(meat), 10)
        on_slice = _Surface()
        on_slice.add(wedge)
        self.assertGreaterEqual(sum(on_slice(*np.mean(p.verts, axis=0)[:2]) > 0 for p in meat), 2)
        for p in meat:
            x, y, z = np.asarray(p.verts).T
            self.assertTrue(1.6 < np.ptp(x) < 3.1 and np.ptp(z) < .85)
            self.assertLess(p.rough, .3)
            r, g, b = np.median(p.colors, axis=0)
            self.assertGreater(r, 2*g)
            gaps = [c-top(a, b) for a, b, c in p.verts]
            self.assertTrue(-.1 < min(gaps) <= .01 and max(gaps) > .18)

    def test_gratin_has_open_handles_and_a_scoop_through_the_cheese(self):
        k = self._model("baked_rice", "焗饭")
        dishware, = _parts(k, "釉碗 · 焗碟")
        ears = _parts(k, "釉碗 · 耳柄")
        self.assertEqual(len(ears), 2)
        wall = max(x for x, y, z in dishware.verts)
        for side, ear in zip((-1, 1), sorted(ears, key=lambda p: np.mean(p.verts, axis=0)[0])):
            x, y, z = np.asarray(ear.verts).T
            self.assertLess(min(side*x), wall)
            self.assertGreater(min(side*x[abs(y) < .75]), wall+.55)
            self.assertGreater(np.ptp(y), 2.7)

        bed, = _parts(k, "芝士焗饭")
        floor = max(z for x, y, z in dishware.verts if x == y == 0)
        x, y, z = np.asarray(bed.verts).T
        self.assertAlmostEqual(z.min(), floor, places=3)
        self.assertLess(np.abs(x).max(), wall-.55)
        r, g, b = np.asarray(bed.colors).T
        self.assertGreater(np.count_nonzero((z > 1) & (g < 120)), 40)
        self.assertGreater(np.count_nonzero((z > 1) & (b > 150)), 100)
        grains = _parts(k, "拌饭米粒")
        self.assertTrue(20 < len(grains) < 110)
        centers = np.array([np.mean(p.verts, axis=0) for p in grains])
        self.assertLess(centers[:, 1].max(), 0)
        self.assertGreater(np.ptp(centers[:, 0]), 3.)
        self.assertLess(centers[:, 2].mean(), np.median(z[z > 1])-.28)
        # 舀口里要有横放和纵放的长米粒，不能只打散位置却让长轴朝同一边。
        dx, dy = np.array([np.ptp(p.verts, axis=0)[:2] for p in grains]).T
        self.assertGreater(np.count_nonzero(dx > 1.3*dy), len(grains)/6)
        self.assertGreater(np.count_nonzero(dy > 1.3*dx), len(grains)/6)
        top = _Surface()
        top.add(bed)
        prawns = _parts(k, "焗虾仁")
        self.assertGreaterEqual(len(prawns), 3)
        for p in prawns:
            x, y, z = np.asarray(p.verts).T
            self.assertGreater(min(np.ptp(x), np.ptp(y)), 2.)
            self.assertGreater(np.ptp(z), .85)
            self.assertGreater(np.ptp(p.colors, axis=0)[1], 95)
            self.assertLess(p.rough, .4)
        for p in grains + prawns:
            gaps = [c-top(a, b) for a, b, c in p.verts]
            self.assertTrue(-.17 < min(gaps) <= .02 < max(gaps), (p.name, min(gaps)))


if __name__ == "__main__":
    unittest.main()
