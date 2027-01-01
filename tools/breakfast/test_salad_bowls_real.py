"""以厘米量两份实模的切面、扇形和落座，入格时只统计没被前景挡住的食材。"""
from dataclasses import replace
import unittest

import numpy as np

from compact import _round_positions
from leafy_sides import _Bed
from noodler import _Surface
from recipes import Recipe, dish
from test_wok_favorites_real import _pierced
from tray_mesh import RIGID, from_kitchen, refine_tops


def _pieces(k, name):
    return [p for p in k.parts if p.name == name]


def _front(k):
    # 26° 入格视线。把各面片的深度映射到 _Surface 的正高度区间。
    a = np.deg2rad(26.)
    top, projected = _Surface(), {}
    for p in k.parts:
        x, y, z = np.asarray(p.verts).T
        side = (x+.11*y)/np.hypot(1., .11)
        d = (.11*x-y)/np.hypot(1., .11)
        v = np.column_stack((side, z*np.cos(a)-d*np.sin(a), 16+d*np.cos(a)+z*np.sin(a)))
        top.add(replace(p, verts=v.tolist()))
        projected[id(p)] = v

    # SDK 以左后方窗光照亮食物，检查切面朝向，不能把白肉全留在背光侧。
    key = np.array([-.57, .76*np.cos(a)+.31*np.sin(a), .76*np.sin(a)-.31*np.cos(a)])

    def visible(p, tint, lit=False):
        faces = np.array(p.faces)
        triangles = projected[id(p)][faces[tint[faces].all(axis=1)]]
        a, b, c = triangles.transpose(1, 0, 2)
        normals = np.cross(b-a, c-a)
        area = normals[:, 2]/2
        if lit:
            area = np.where(normals@key > .35*np.linalg.norm(normals, axis=1), area, 0.)
        return sum(s for s, (x, y, h) in zip(area, triangles.mean(axis=1))
                   if s > 0 and top(x, y)-h < .001)

    return visible


class SaladBowls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.chicken = dish(Recipe("salad_bowls", "chicken_salad", "鸡胸肉沙拉"))
        cls.avocado = dish(Recipe("salad_bowls", "avocado_salad", "牛油果沙拉"))

    def test_leaning_breast_slices_show_white_meat_and_seared_crust(self):
        cuts = _pieces(self.chicken, "烤鸡胸斜片")
        self.assertGreaterEqual(len(cuts), 5)
        visible = _front(self.chicken)
        white, grilled = [], []
        for p in cuts:
            r, g, b = np.asarray(p.colors).T
            white.append(visible(p, (r > 208) & (g > 177) & (b > 136)))
            grilled.append(visible(p, (r > 123) & (g < 159) & (b < 102)))
        self.assertGreaterEqual(sum(a > 1.1 for a in white), 4)
        self.assertGreater(sum(visible(p, np.array(p.colors)[:, 1] > 177, lit=True)
                               for p in cuts), 6.)
        self.assertGreater(sum(grilled), 5.)
        # 厚头收成窄尾，焦痕横跨几片，不是一排同宽的白色肉条。
        widths = [np.ptp(np.array(p.verts)[:, 1]) for p in cuts]
        self.assertGreater(max(widths)-min(widths), 1.9)
        # 窄尾靠在叶面，而不是从前一片借高，一片片向上摞成台阶。
        self.assertLess(np.ptp([min(z for _, _, z in p.verts) for p in cuts]), 2.)
        self.assertGreaterEqual(sum(np.mean(np.array(p.colors)[:, 0] < 94) > .025
                                    for p in cuts), 4)

    def test_ruffled_base_and_juicy_halves(self):
        leaves = _pieces(self.chicken, "卷边生菜")
        self.assertGreaterEqual(len(leaves), 12)
        self.assertGreater(np.median([np.ptp(p.verts, axis=0)[2] for p in leaves]), .8)
        for p in leaves:
            # 装饰叶不能整片架到鸡胸顶上。
            self.assertLess(min(z for _, _, z in p.verts), 2.)
            # 叶面可以凹凸，但沿同一竖线封边的叶尖不能翻回去穿过叶背。
            faces = np.asarray(p.faces)
            upper = faces[(faces < len(p.verts)//2).all(axis=1)]
            a, b, c = np.asarray(p.verts)[upper].transpose(1, 0, 2)
            self.assertGreater(min(np.cross(b-a, c-a)[:, 2]), 0.)
        tomatoes = _pieces(self.chicken, "小番茄切半")
        self.assertGreaterEqual(len(tomatoes), 5)
        for p in tomatoes:
            self.assertTrue(1.8 < np.ptp(p.verts, axis=0)[0] < 3.5)
            self.assertGreater(np.ptp(p.colors, axis=0)[1], 92)
            self.assertLess(p.rough, .3)

    def test_avocado_opens_in_a_fan_with_green_rind_and_pale_pit_cuts(self):
        wedges = _pieces(self.avocado, "牛油果纵片")
        self.assertGreaterEqual(len(wedges), 6)
        visible = _front(self.avocado)
        tips, wide, flesh, edges = [], [], [], []
        bed = _Surface()
        for leaf in _pieces(self.avocado, "嫩菠菜"):
            bed.add(leaf)
        for p in wedges:
            xy = np.array(p.verts)[:, :2]
            along, across = np.linalg.eigh(np.cov(xy.T))[1].T[::-1]
            if along[1] > 0:
                along = -along
            x, y = xy@along, xy@across
            self.assertTrue(7. < np.ptp(x) < 11.)
            tips.append(xy[x.argmin()])
            wide.append(xy[x.argmax()])
            # 果片可在窄头搭接，但向外伸出的尖端要垂向菜叶，不能水平挑在空中。
            u, v, h = p.verts[x.argmax()]
            self.assertLess(h-max(0., bed(u, v)), 1.35)
            bed.add(p)
            # 去核后的长切面至少一条边向内收，不是整块橄榄形。
            t = (x-x.min())/np.ptp(x)
            notch = [np.ptp(y[abs(t-u) < .064]) for u in (.32, .62, .84)]
            self.assertLess(notch[1]+.17, min(notch[0], notch[2]))
            r, g, b = np.asarray(p.colors).T
            flesh.append(visible(p, (r > 211) & (g > 191) & (b > 81)))
            edges.append(visible(p, g > r+18))
        self.assertGreater(np.ptp(wide, axis=0)[0], 2*np.ptp(tips, axis=0)[0])
        self.assertGreaterEqual(sum(a > 1.1 for a in flesh), 6)
        self.assertGreaterEqual(sum(a > .65 for a in edges), 5)

    def test_berries_and_crumbled_feta_on_tender_leaves(self):
        self.assertGreaterEqual(len(_pieces(self.avocado, "嫩菠菜")), 10)
        berries = _pieces(self.avocado, "草莓纵切")
        self.assertGreaterEqual(len(berries), 4)
        for p in berries:
            r, g, b = np.array(p.colors).T
            self.assertGreater(np.mean((r > 195) & (g < 66)), .25)
            self.assertGreater(np.mean((r > 232) & (g > 159)), .05)
        cheese = _pieces(self.avocado, "菲达奶酪")
        self.assertGreaterEqual(len(cheese), 8)
        sizes = [np.ptp(p.verts, axis=0).max() for p in cheese]
        self.assertGreater(max(sizes)/min(sizes), 2.)
        self.assertGreater(np.median(np.vstack([p.colors for p in cheese]), axis=0).min(), 185)

    def test_seared_edges_and_thin_leaves_remain_intact_after_l3_rounding(self):
        for k in (self.chicken, self.avocado):
            v, f = refine_tops(*from_kitchen(k))
            xyz = v[:, :3].astype("<f4").astype(float)
            _round_positions(xyz, f, 8192)
            xyz *= np.ptp(k.parts[0].verts, axis=0)[0]
            start = 0
            for i, p in enumerate(k.parts):
                end = start+(len(p.verts) if p.smooth else 3*len(p.faces))
                if p.name.split(" · ")[0] not in RIGID:
                    with self.subTest(index=i, part=p.name):
                        self.assertFalse(_pierced(p))
                        self.assertFalse(_pierced(replace(p, verts=xyz[start:end])), "L3")
                start = end

    def test_full_dishes_have_support_and_room_for_inertia(self):
        for k in (self.chicken, self.avocado):
            plate, = [p for p in k.parts if p.name.split(" · ")[0] in RIGID]
            x, y, z = np.array(plate.verts).T
            if k is self.chicken:
                self.assertGreater(max(x)/max(y), 1.19)
            else:
                self.assertAlmostEqual(max(x)/max(y), 1., places=2)
            a, b = max(x[z == 0]), max(y[z == 0])
            slide = .035*max(x)
            bed = _Bed()
            for p in k.parts:
                if p is plate:
                    continue
                with self.subTest(part=p.name):
                    u, v, h = np.array(p.verts).T
                    self.assertLess(max(np.hypot(u/a, v/b))+slide/min(a, b), 1.)
                    self.assertGreaterEqual(min(h), -1e-7)
                    # 量朝下的三角面与前一层接触处的最大穿入或最小悬空。
                    gap = bed.support(p.verts, ((i, l, j) for i, j, l in p.faces))[0]
                    self.assertLess(abs(gap), .025)
                bed.add(p)


if __name__ == "__main__":
    unittest.main()
