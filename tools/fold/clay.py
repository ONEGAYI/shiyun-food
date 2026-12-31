"""红烧肉饭用到的制瓷、旋转网格与材质工具。"""
from math import cos, sin, tau

import bpy


def _mesh(name, at, verts, faces, material):
    data = bpy.data.meshes.new("Kitchen." + name)
    data.from_pydata(verts, [], faces)
    data.materials.append(material)
    obj = bpy.data.objects.new(data.name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = at
    return obj


def turn(name, at, section, material, n=48, *, shape=None, bands=None):
    """剖面从底心沿外壁走至顶心，首尾各只用一个极点。bands 按剖面区间换料。"""
    vertices = [(0, 0, section[0][1])]
    faces = []
    for r, z, *detail in section[1:-1]:
        for i in range(n):
            a = tau*i/n
            vertices.append(shape(a, r, z, *detail) if shape else (r*cos(a), r*sin(a), z))
    top = len(vertices)
    cap = section[-1][1]
    vertices.append(shape(0, 0, cap, 0) if shape else (0, 0, cap))
    for row in range(len(section)-1):
        for i in range(n):
            j = (i+1) % n
            lo = 1 + n*(row-1)
            if row == 0:
                faces.append((0, 1+j, 1+i))
            elif row == len(section)-2:
                faces.append((lo+i, lo+j, top))
            else:
                faces.append((lo+i, lo+j, lo+n+j, lo+n+i))
    obj = _mesh(name, at, vertices, faces, material)
    if bands:
        obj.data.materials.append(bands[0])
    for face in obj.data.polygons:
        face.use_smooth = True
        if bands and face.index // n in bands[1]:
            face.material_index = 1
    return obj


def material(name, color, rough=.63, glow=0.):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1.)
    node = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    node.inputs['Base Color'].default_value = m.diffuse_color
    node.inputs['Roughness'].default_value = rough
    if glow:
        node.inputs['Emission Color'].default_value = m.diffuse_color
        node.inputs['Emission Strength'].default_value = glow
        # 只拍见这些微小的亮面；柔光由灯具给，不让数百扇窗口抢走路径采样。
        m.cycles.emission_sampling = 'NONE'
    return m


def empty(name, parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.empty_display_size = .65
    o.parent = parent
    return o


def mesh(name, parent, pts, faces, mats):
    data = bpy.data.meshes.new(name)
    data.from_pydata(pts, [], faces)
    for m in mats:
        data.materials.append(m)
    o = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    return o


def ramp(f, start, end):
    u = min(1., max(0., (f - start) / (end - start)))
    return u*u*(3 - 2*u)
