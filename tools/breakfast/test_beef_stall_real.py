"""量两份冷盘的实际刀口、叠放支点和盛汁边界，长度单位为厘米。"""
import unittest

import numpy as np

from noodler import _Surface
from recipes import Recipe, dish
from tray_mesh import RIGID


def _parts(k, name):
    return [p for p in k.parts if p.name == name]


def _thickness(p):
    # 体积除以俯视面积，弯过的薄片也能量出真正的刀口厚度。
    a, b, c = np.asarray(p.verts)[p.faces].transpose(1, 0, 2)
    signed = np.cross(b-a, c-a)[:, 2]
    return signed @ ((a+b+c)[:, 2]/3) / np.maximum(0., signed).sum()


def _patches(p, selected):
    neighbours = [set() for _ in p.verts]
    for face in p.faces:
        for i in face:
            neighbours[i].update(face)
    xyz = np.asarray(p.verts)
    while selected:
        patch = {selected.pop()}
        border = set()
        todo = list(patch)
        while todo:
            for i in neighbours[todo.pop()]-patch:
                if i in selected:
                    patch.add(i)
                    todo.append(i)
                    selected.remove(i)
                else:
                    border.add(i)
        yield xyz[list(patch)], xyz[list(border)]


def _pockets(p):
    # 从切片的网格寻找被一圈浅色高棱围住的深色凹格；仅绘色的平面不计。
    dark = {i for i, (_, g, _) in enumerate(p.colors) if g < 135}
    for floor, ridge in _patches(p, dark):
        if len(floor) >= 4 and len(ridge) >= 5:
            span = np.ptp(ridge[:, :2], axis=0)
            if max(span) < 1.05 and ridge[:, 2].mean()-floor[:, 2].mean() > .055:
                yield span


class ColdBeef(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spicy = dish(Recipe("beef_stall", "fuqi_feipian", "夫妻肺片"))
        cls.shank = dish(Recipe("beef_stall", "spiced_beef", "酱牛肉"))

    def test_wide_shallow_pool_with_meat_dipping_in(self):
        plate, = _parts(self.spicy, "青釉 · 肺片盘")
        oil, = _parts(self.spicy, "酱汁底 · 红油")
        x, y, z = np.asarray(oil.verts).T
        rim = np.hypot(*np.asarray(plate.verts).T[:2]).max()
        edge = np.hypot(x, y).argmax()
        self.assertTrue(.72 < np.hypot(x[edge], y[edge])/rim < .90)
        self.assertLess(min(np.linalg.norm(np.asarray(plate.verts)-oil.verts[edge], axis=1)), .05)
        self.assertTrue(.22 < min(z) < max(z) < .85)
        self.assertLess(oil.rough, .22)
        red, green, _ = np.median(oil.colors, axis=0)
        self.assertGreater(red-green, 108)
        cuts = _parts(self.spicy, "带筋卤片")
        self.assertGreaterEqual(len(cuts), 10)
        self.assertGreaterEqual(sum(min(v[2] for v in p.verts) < min(z) for p in cuts), 3)
        self.assertGreater(max(v[2] for p in cuts for v in p.verts), max(z)+2.7)
        self.assertGreaterEqual(len(_parts(self.spicy, "花生仁")), 8)
        celery = _parts(self.spicy, "芹菜段")
        self.assertGreaterEqual(len(celery), 6)
        for p in celery:
            self.assertGreater(np.linalg.norm(np.ptp(p.verts, axis=0)), 1.1)
            self.assertGreater(np.mean(p.colors, axis=0)[1], 136)

    def test_honeycomb_is_folded_and_has_recessed_cells(self):
        tripe = _parts(self.spicy, "金钱肚")
        self.assertGreaterEqual(len(tripe), 3)
        for p in tripe:
            self.assertGreaterEqual(len(list(_pockets(p))), 18)
            self.assertGreater(np.ptp(np.asarray(p.verts)[:, 2]), 1.)
            self.assertLess(p.rough, .34)
        # 配料不能把金钱肚的正面盖死。
        top = _Surface()
        for p in self.spicy.parts:
            top.add(p)
        visible = [sum(g > 135 and z >= top(x, y)-.01
                       for (x, y, z), (_, g, _) in zip(p.verts, p.colors)) for p in tripe]
        self.assertGreaterEqual(sum(n >= 36 for n in visible), 2)

    def test_fan_of_thin_slices_with_pale_tendons_and_soy_rind(self):
        pieces = _parts(self.shank, "牛腱片")
        self.assertGreaterEqual(len(pieces), 12)
        surface = _Surface()
        for p in self.shank.parts:
            surface.add(p)
        centers = []
        exposed = 0
        for p in pieces:
            xy = np.asarray(p.verts)[:, :2]
            centers.append(xy.mean(axis=0))
            radius = np.linalg.norm(xy-centers[-1], axis=1)
            r, g, b = np.asarray(p.colors).T
            pale = (r > 188) & (g > 139) & (b > 96)
            self.assertGreater(np.linalg.norm(np.ptp(xy[pale], axis=0)), 2.6)
            # 亮筋必须落在露出的切面上，不能只剩最后一片看得见。
            rib = {i for i, (x, y, z) in enumerate(p.verts)
                   if g[i] > 161 and b[i] > 115 and surface(x, y)-z < .01}
            exposed += any(np.linalg.norm(np.ptp(patch[:, :2], axis=0)) > 1.4
                           for patch, _ in _patches(p, rib))
            self.assertLess(np.median(g[radius > .88*radius.max()]), 85)
            self.assertGreater(np.ptp(xy, axis=0).max(), 4.7)
            self.assertTrue(.22 < _thickness(p) < .52)
            self.assertLess(min(v[2] for v in p.verts), .06)
        self.assertGreater(min(np.ptp(centers, axis=0)), 7.5)
        self.assertGreaterEqual(exposed, len(pieces)*.6)
        self.assertLess(max(v[2] for p in pieces for v in p.verts), 4.5)
        self.assertFalse(_parts(self.shank, "酱汁底 · 红油"))

    def test_coriander_faces_up_and_meets_on_the_shank(self):
        leaves = _parts(self.shank, "香菜叶")
        self.assertGreaterEqual(len(leaves), 3)
        root = np.array([p.verts[0] for p in leaves])
        self.assertLess(np.ptp(root, axis=0).max(), .05)
        meat = _Surface()
        for p in _parts(self.shank, "牛腱片"):
            meat.add(p)
        for x, y, z in root:
            self.assertLess(abs(z-meat(x, y)), .05)
        for p in leaves:
            a, b, c = np.asarray(p.verts)[p.faces].transpose(1, 0, 2)
            self.assertTrue((np.cross(b-a, c-a)[:, 2] > 0).all())

    def test_dip_rests_beside_the_fan_and_keeps_its_sauce(self):
        cup, = _parts(self.shank, "釉碗 · 蘸碟")
        dip, = _parts(self.shank, "豉油 · 蒜醋汁")
        for p in (cup, dip):
            self.assertIn(p.name.split(" · ")[0], RIGID)
        self.assertAlmostEqual(min(z for x, y, z in cup.verts), 0.)
        center = np.mean(cup.verts, axis=0)[:2]
        reach = np.linalg.norm(np.asarray(cup.verts)[:, :2]-center, axis=1).max()
        self.assertTrue(2. < reach < 3.5)
        self.assertGreater(np.linalg.norm(center), 4.)
        self.assertLess(max(z for x, y, z in dip.verts), max(z for x, y, z in cup.verts))
        self.assertLess(np.median(dip.colors, axis=0)[1], 70)
        for p in _parts(self.shank, "牛腱片"):
            distance = np.linalg.norm(np.asarray(p.verts)[:, :2]-center, axis=1)
            self.assertGreater(distance.min(), reach+.39)

    def test_stack_rests_on_actual_slices_and_keeps_clear_of_the_lip(self):
        for k, name in ((self.spicy, "青釉 · 肺片盘"), (self.shank, "青釉 · 牛肉盘")):
            plate, = _parts(k, name)
            x, y, z = np.asarray(plate.verts).T
            floor = np.hypot(x[z == 0], y[z == 0]).max()
            top = _Surface()
            for p in k.parts:
                if p.name not in {"带筋卤片", "金钱肚", "牛腱片", "花生仁", "芹菜段"}:
                    continue
                with self.subTest(part=p.name):
                    self.assertNotIn(p.name.split(" · ")[0], RIGID)
                    self.assertLess(max(np.hypot(*np.asarray(p.verts).T[:2]))+.39, floor)
                    # 芹梗可横跨数条细棱，不能只按两端的顶点判断支撑。
                    triangles = np.asarray(p.verts)[p.faces]
                    samples = np.vstack((p.verts, triangles.mean(axis=1)))
                    gap = min(z-max(0., top(x, y)) for x, y, z in samples)
                    self.assertTrue(-.045 < gap < .045, gap)
                    if p.name == "带筋卤片":
                        self.assertTrue(.18 < _thickness(p) < .58)
                top.add(p)


if __name__ == "__main__":
    unittest.main()
