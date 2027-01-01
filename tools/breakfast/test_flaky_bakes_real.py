"""按手机原件检查起酥层、刀口与落盘；尺寸单位为厘米。"""
import unittest
from math import hypot

import numpy as np

from recipes import Recipe, dish
from tray_mesh import RIGID


def _serve(slug, name):
    return dish(Recipe("flaky_bakes", slug, name))


def _pieces(k, name):
    return [p for p in k.parts if p.name == name]


def _edges(part):
    faces = np.asarray(part.faces)
    return faces.ravel(), np.roll(faces, -1, axis=1).ravel()


class FlakyBakes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bread = _serve("croissant", "牛角包")
        cls.tarts = _serve("egg_tart", "蛋挞")

    def test_closed_pastries_rest_on_plate_with_room_for_drift(self):
        for k in (self.bread, self.tarts):
            self.assertLessEqual(k.validate()["triangles"], 50000)
            plate, = [p for p in k.parts if p.name.split(" · ")[0] in RIGID]
            flat = max(hypot(x, y) for x, y, z in plate.verts if z == 0)
            drift = np.ptp(plate.verts, axis=0)[0]*hypot(.014, .0105)
            for p in k.parts:
                v = np.asarray(p.verts)
                i, j = _edges(p)
                directed = i*len(v)+j
                self.assertEqual(len(np.unique(directed)), len(directed), p.name)
                np.testing.assert_array_equal(np.sort(directed), np.sort(j*len(v)+i))
                a, b, c = v[p.faces].transpose(1, 0, 2)
                self.assertGreater(np.sum(a*np.cross(b, c)), 0., p.name)
                if p is not plate:
                    self.assertAlmostEqual(v[:, 2].min(), 0., places=5, msg=p.name)
                    self.assertLess(np.linalg.norm(v[:, :2], axis=1).max()+drift, .998*flat)

    def test_crescent_has_two_inturned_tips_and_browned_overlapping_folds(self):
        bun, = _pieces(self.bread, "牛角包 · 整只")
        xy = np.asarray(bun.verts)[:, :2]
        # 沿整只的长轴量两角，避免依赖摆放角度。
        axis = np.linalg.eigh(np.cov(xy.T))[1][:, 1]
        axis *= np.sign(axis[0])
        x, y = xy@axis, xy@(-axis[1], axis[0])
        x -= .5*(x.max()+x.min())
        h = np.asarray(bun.verts)[:, 2]
        middle = abs(x) < 1.
        self.assertGreater(np.ptp(x), 12.)
        self.assertGreater(h[middle].max(), 4.)
        for side in (-1, 1):
            tip = side*x > 2.8
            front = y[tip].min()
            self.assertGreater(y[middle].min()-front, 2.)
            hook = tip & (y < front+.5)
            self.assertLess(h[hook].max(), 2.3)
            self.assertLess((side*x)[hook].max(), .5*np.ptp(x)-.4)
        i, j = _edges(bun)
        g = np.asarray(bun.colors)[:, 1]
        crease = (g[i]-g[j] > 55) & (h[i] > 1.5) & (abs(h[i]-h[j]) > .035)
        self.assertGreater(np.ptp(x[i[crease]]), 8.)
        self.assertGreater(np.count_nonzero(crease), 100)

    def test_croissant_cut_has_thin_pale_walls_around_recessed_cells(self):
        half, = _pieces(self.bread, "牛角包 · 切开")
        xyz = np.asarray(half.verts)
        walls = np.asarray(half.colors)[:, 2] > 145
        face = xyz[walls]
        self.assertGreater(np.ptp(face[:, 2]), 3.4)
        # 用浅色面膜拟合刀面。孔底应向包内凹进，且不能只是平面上的褐点。
        inward = np.linalg.eigh(np.cov(face.T))[1][:, 0]
        inward *= np.sign(inward[1])
        self.assertGreater(inward[1], .65)
        # 刀口的浅色孔壁朝向一致，不能折返刺入相邻蜂窝。
        f = np.asarray(half.faces)
        a, b, c = xyz[f[walls[f].all(1)]].transpose(1, 0, 2)
        normals = np.cross(b-a, c-a)
        self.assertTrue((normals[:, :2]@inward[:2] < 0.).all())
        depth = (xyz-face.mean(0))@inward
        i, j = _edges(half)
        highest = np.full(len(xyz), -np.inf)
        np.maximum.at(highest, i, depth[j])
        cells = (depth > highest+.025) & (depth > .09) & (depth < .48)
        self.assertGreater(np.count_nonzero(cells), 20)
        self.assertGreater(np.ptp(xyz[cells, 0]), 3.)

    def test_front_piece_leaves_the_right_horn_visible_in_close_view(self):
        def project(name):
            p, = _pieces(self.bread, name)
            x, y, z = np.asarray(p.verts).T
            angle = np.radians(39)
            along = (x+.11*y)/hypot(1., .11)
            up = (y-.11*x)*np.sin(angle)/hypot(1., .11)+z*np.cos(angle)
            return along, up

        x, y = project("牛角包 · 整只")
        u, v = project("牛角包 · 切开")
        tip = np.where(x > 3., y, np.inf).argmin()
        self.assertGreater(y[tip]-v[abs(u-x[tip]) < .25].max(), .15)

    def test_tarts_have_flared_flaky_shells_and_irregular_burnt_patches(self):
        whole = _pieces(self.tarts, "葡式蛋挞 · 整枚")
        self.assertEqual(len(whole), 2)
        for tart in whole:
            xy, z = np.asarray(tart.verts)[:, :2], np.asarray(tart.verts)[:, 2]
            rim = np.ptp(xy, axis=0)
            foot = np.ptp(xy[z == 0], axis=0)
            self.assertTrue(np.all((rim > 7.) & (rim < 9.) & (foot < .75*rim)))
            self.assertTrue(2.5 < z.max() < 3.7)
            radius = np.linalg.norm(xy-.5*(xy.max(0)+xy.min(0)), axis=1)
            r, g, b = np.asarray(tart.colors).T
            lid = (radius < 2.9) & (z > 1.7)
            char = lid & (r < 125) & (g < 72)
            custard = lid & (r > 233) & (g > 170)
            self.assertGreater(char.sum(), .04*lid.sum())
            self.assertGreater(np.ptp(xy[char], axis=0).min(), 1.7)
            self.assertGreater(custard.sum(), .43*lid.sum())
            i, j = _edges(tart)
            # 沿侧壁向上走应多次碰到外挑之后缩回的薄酥边。
            folds = (radius[i] > 2.4) & (radius[j] < radius[i]-.035) & (z[j] > z[i])
            folds &= (z[j] < 2.4) & (abs(g[i]-g[j]) > 37)
            self.assertGreater(np.count_nonzero(folds), 130)
            self.assertGreater(np.ptp(z[i[folds]]), 1.25)

    def test_cut_tart_shows_deep_tender_custard_above_a_thin_crust(self):
        half, = _pieces(self.tarts, "葡式蛋挞 · 切开")
        x, y, z = np.asarray(half.verts).T
        r, g, b = np.asarray(half.colors).T
        yellow = (r > 230) & (g > 190) & (b > 97) & (g > b+50) & (z < 2.3)
        self.assertLess(y[yellow].mean(), -4.)
        self.assertGreater(np.ptp(x[yellow]), 5.)
        center = .5*(x.max()+x.min())
        for dx in (-1.5, 0., 1.5):
            stripe = yellow & (abs(x-center-dx) < .3)
            self.assertGreater(np.ptp(z[stripe]), 1.45)
            self.assertTrue(.12 < z[stripe].min() < .6)

        # 取切口中间这部分，朝向手机食器左后方窗光，允许蛋奶略微向外鼓。
        core = yellow & (abs(x-center) < 1.4) & (z > .53) & (z < 2.) & (y < -4.6)
        xyz = np.asarray(half.verts)[core]
        normal = np.linalg.eigh(np.cov(xyz.T))[1][:, 0]
        normal *= -np.sign(normal[1])
        self.assertGreater(normal@(-.60, .246, .76), .10)
        self.assertGreater(np.ptp(xyz@normal), .04)


if __name__ == "__main__":
    unittest.main()
