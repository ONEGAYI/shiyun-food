"""串串摊实模：竹签穿料、锅底与盘底支撑、油炸花刀，单位为厘米。"""
from dataclasses import replace
from math import hypot
import unittest

import numpy as np

from noodler import _Surface
from recipes import Recipe, dish
from test_wok_favorites_real import _pierced
from tray_mesh import RIGID, from_kitchen, refine_tops


def _parts(k, name):
    return [p for p in k.parts if p.name == name]


def _shaft(part):
    points = np.asarray(part.verts)
    origin = points.mean(0)
    axis = np.linalg.eigh(np.cov(points.T))[1][:, -1]
    if axis[np.argmax(abs(axis))] < 0:
        axis = -axis
    t = (points-origin) @ axis
    return origin+axis*t.min(), axis, np.ptp(t)


def _threads(shaft, part):
    # 有限长的签轴和实际三角面相交；不把从藕孔或两片食材之间穿过当成穿料。
    start, axis, length = shaft
    a, b, c = np.asarray(part.verts)[part.faces].transpose(1, 0, 2)
    n = np.cross(b-a, c-a)
    t = np.sum(n*(a-start), axis=1)
    d = n @ axis
    valid = (abs(d) > 1.e-9) & (t*d > 0.) & (t*d < length*d*d)
    for u, v in ((a, b), (b, c), (c, a)):
        valid &= (np.cross(u-start, v-start) @ axis)*d >= -1.e-10
    return valid.any()


class SkewerStall(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pot = dish(Recipe("skewer_stall", "chuanchuan", "串串香"))
        cls.plate = dish(Recipe("skewer_stall", "fried_skewers", "炸串"))

    def test_bamboo_pierces_each_serving_and_leaves_a_long_bare_handle(self):
        for k, names in (
            (self.pot, ("牛肉片", "藕片", "花梗", "花菇", "鱼丸")),
            (self.plate, ("花刀肠", "脆皮年糕", "炸豆皮", "炸土豆片")),
        ):
            shafts = [_shaft(p) for p in _parts(k, "竹签")]
            used = set()
            for name in names:
                pieces = _parts(k, name)
                self.assertTrue(pieces, name)
                for p in pieces:
                    hits = [i for i, shaft in enumerate(shafts) if _threads(shaft, p)]
                    self.assertEqual(len(hits), 1, (name, hits))
                    i = hits[0]
                    used.add(i)
                    start, axis, length = shafts[i]
                    handle = length - ((np.asarray(p.verts)-start) @ axis).max()
                    self.assertGreater(handle, 4., name)
            self.assertEqual(used, set(range(len(shafts))))

    def test_red_broth_is_fixed_and_the_fan_reaches_down_into_the_pot(self):
        pot, = _parts(self.pot, "釉碗 · 钢锅")
        self.assertEqual(len(_parts(self.pot, "釉碗 · 锅耳")), 2)
        soup, = _parts(self.pot, "汤底 · 红油")
        for p in (pot, soup):
            self.assertIn(p.name.split(" · ")[0], RIGID)
        water = np.median(np.asarray(soup.verts)[:, 2])
        self.assertTrue(.5 < max(z for x, y, z in pot.verts)-water < 1.6)
        r, g, b = np.median(soup.colors, axis=0)
        self.assertGreater(r, g+100)
        self.assertGreater(g, b)
        floor = max(z for x, y, z in pot.verts if hypot(x, y) < .01)
        sticks = _parts(self.pot, "竹签")
        self.assertGreaterEqual(len(sticks), 9)
        handles = []
        for p in sticks:
            points = np.asarray(p.verts)
            self.assertGreaterEqual(points[:, 2].min(), floor-1e-6)
            self.assertAlmostEqual(points[:, 2].min(), floor, delta=.03)
            self.assertGreater(points[:, 2].max(), water+4.5)
            handles.append(points[points[:, 2].argmax()])
        self.assertGreater(np.ptp(handles, axis=0)[0], .92*np.ptp(soup.verts, axis=0)[0])
        for name in ("牛肉片", "藕片", "花菇", "鱼丸"):
            points = np.vstack([p.verts for p in _parts(self.pot, name)])
            self.assertLess(points[:, 2].min(), water)
            self.assertGreater(points[:, 2].max(), water+.8)
        lotus, = _parts(self.pot, "藕片")
        # 闭合薄片每多一个贯通孔，欧拉示性数减少二。
        self.assertLessEqual(len(lotus.verts)-len(lotus.faces)//2, 2-2*7)
        self.assertGreaterEqual(len(_parts(self.pot, "干辣椒")), 6)

    def test_whole_balls_do_not_cut_into_mushrooms_below_the_surface(self):
        for ball in _parts(self.pot, "鱼丸"):
            for cap in _parts(self.pot, "花菇"):
                a, b = np.asarray(ball.verts), np.asarray(cap.verts)
                if np.any((a.min(0) > b.max(0)) | (b.min(0) > a.max(0))):
                    continue
                both = replace(ball, verts=ball.verts+cap.verts,
                               faces=ball.faces+(np.asarray(cap.faces)+len(a)).tolist())
                self.assertFalse(_pierced(both), (a.mean(0), b.mean(0)))

    def test_fried_food_lies_on_the_flat_tray_and_sticks_clear_its_lip(self):
        tray, = _parts(self.plate, "长碟 · 钢盘")
        self.assertIn("长碟", RIGID)
        rim = max(p[2] for p in tray.verts)
        self.assertLess(rim, .9)
        surface = _Surface()
        surface.add(tray)
        sticks = _parts(self.plate, "竹签")
        self.assertGreaterEqual(len(sticks), 5)
        for p in sticks:
            start, axis, length = _shaft(p)
            self.assertLess(abs(axis[2]), .12)
            self.assertGreater((start+length*axis)[2], rim+.13)
            # 签尾悬空还不够，穿过盘沿的那一段也要有净空。
            for t in np.linspace(0, length, 160):
                x, y, z = start+t*axis
                self.assertGreater(z-surface(x, y), .14)
        self.assertFalse(any(p.name.startswith("汤底") for p in self.plate.parts))
        for name in ("花刀肠", "脆皮年糕", "炸豆皮", "炸土豆片"):
            for p in _parts(self.plate, name):
                self.assertAlmostEqual(min(z for x, y, z in p.verts), 0., delta=.025, msg=name)
        self.assertGreater(len(_parts(self.plate, "白芝麻")), 35)
        self.assertGreaterEqual(len(_parts(self.plate, "葱花")), 6)

    def test_pot_shafts_stay_separate_below_the_oil_too(self):
        shafts = [_shaft(p) for p in _parts(self.pot, "竹签")]
        for i, (a, u, length) in enumerate(shafts):
            for b, v, other in shafts[:i]:
                # 到两直线最近点的投影若在签外，以有限段的端点为准。
                t, s = np.linalg.lstsq(np.column_stack((u, -v)), b-a, rcond=None)[0]
                candidates = []
                if 0 <= t <= length and 0 <= s <= other:
                    candidates.append(np.linalg.norm(a+t*u-b-s*v))
                for p in (a, a+length*u):
                    candidates.append(np.linalg.norm(p-b-np.clip((p-b) @ v, 0, other)*v))
                for p in (b, b+other*v):
                    candidates.append(np.linalg.norm(p-a-np.clip((p-a) @ u, 0, length)*u))
                self.assertGreater(min(candidates), .28, i)

    def test_sausage_has_repeated_deep_slashes_but_a_continuous_core(self):
        shafts = [_shaft(p) for p in _parts(self.plate, "竹签")]
        for p in _parts(self.plate, "花刀肠"):
            start, axis, _ = next(s for s in shafts if _threads(s, p))
            rel = np.asarray(p.verts)-start
            t = rel @ axis
            radius = np.linalg.norm(np.cross(rel, axis), axis=1)
            self.assertGreater(np.ptp(t), 8.)
            core = (t > t.min()+.9) & (t < t.max()-.9)
            self.assertGreater(radius[core].min(), .32)
            cuts = np.sort(t[core & (radius < .62)])
            self.assertGreaterEqual((np.diff(cuts) > .48).sum(), 4)
        for p in _parts(self.plate, "炸豆皮"):
            self.assertFalse(_pierced(p))
            self.assertGreater(np.ptp(p.verts, axis=0)[2], 1.)

    def test_mobile_mesh_budget(self):
        for k in (self.pot, self.plate):
            _, faces = refine_tops(*from_kitchen(k))
            self.assertLessEqual(len(faces), 50_000)


if __name__ == "__main__":
    unittest.main()
