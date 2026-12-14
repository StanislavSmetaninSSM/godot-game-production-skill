"""Build a closed mesh through artist-placed cross sections. Blender is optional."""

from math import cos, dist, isfinite, pi, sin, sqrt


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _unit(v):
    length = sqrt(_dot(v, v))
    if length < 1e-9 or not isfinite(length):
        raise ValueError("Separate coincident sections, split a cusp or choose another axis")
    return tuple(x / length for x in v)


def _cross(a, b):
    return tuple(a[i - 2] * b[i - 1] - a[i - 1] * b[i - 2] for i in range(3))


def _vector(values, n):
    if len(values) != n or not all(isfinite(x) for x in values):
        raise ValueError(f"Expected {n} finite components")
    return tuple(values)


def sections(centers, radii, sides=12, axis=None, rolls=None):
    """Return positions, outward polygons and per-corner UVs.

    radii gives two semi-axes per ring. rolls gives absolute twist in radians
    relative to the transported frame. UV caps share the unit square with the
    body. Re-pack islands for unique painting. No self-intersection test.
    """
    if type(sides) is not int or not 3 <= sides <= 256:
        raise ValueError("Use 3 to 256 sides")
    path = [_vector(p, 3) for p in centers]
    sizes = [_vector(p, 2) for p in radii]
    count = len(path)
    if count < 2 or count != len(sizes) or min(map(min, sizes)) <= 0:
        raise ValueError("Each of at least two stations needs two positive radii")
    angles = [0.0] * count if rolls is None else _vector(rolls, count)
    directions = []
    lengths = [0.0]
    for a, b in zip(path, path[1:]):
        directions.append(_unit(tuple(y - x for x, y in zip(a, b))))
        lengths.append(lengths[-1] + dist(a, b))
    tangents = [directions[0]]
    for a, b in zip(directions, directions[1:]):
        if _dot(a, b) < -0.99999:
            raise ValueError("Split a near reversal into separate paths")
        tangents.append(_unit(tuple(x + y for x, y in zip(a, b))))
    tangents.append(directions[-1])

    last = tangents[0]
    if axis is None:
        axis = min(((1, 0, 0), (0, 1, 0), (0, 0, 1)), key=lambda v: abs(_dot(v, last)))
    normal = _unit(_cross(last, _vector(axis, 3)))
    u = _cross(normal, last)
    circle = [(cos(2 * pi * j / sides), sin(2 * pi * j / sides)) for j in range(sides)]
    vertices, faces, uv = [], [], []
    for i, (center, t, (a, b), roll) in enumerate(zip(path, tangents, sizes, angles)):
        # Rotate in the plane of adjacent tangents via the half-angle bisector.
        d = 1 + _dot(last, t)
        if d < 1e-6:
            raise ValueError("Ambiguous section rotation")
        factor = _dot(u, t) / d
        u = _unit(tuple(x - factor * (y + z) for x, y, z in zip(u, last, t)))
        v = _cross(t, u)
        last = t
        for ca, sa in circle:
            du = a * ca * cos(roll) - b * sa * sin(roll)
            dv = a * ca * sin(roll) + b * sa * cos(roll)
            vertices.append(tuple(x + du * y + dv * z for x, y, z in zip(center, u, v)))
        if i:
            lo, hi = lengths[i - 1] / lengths[-1], lengths[i] / lengths[-1]
            for j in range(sides):
                l, r = (i - 1) * sides + j, (i - 1) * sides + (j + 1) % sides
                faces.append((l, r, r + sides, l + sides))
                uv.append(
                    ((j / sides, lo), ((j + 1) / sides, lo), ((j + 1) / sides, hi), (j / sides, hi))
                )
    for ring in [tuple(reversed(range(sides))), tuple(range(len(vertices) - sides, len(vertices)))]:
        faces.append(ring)
        uv.append(tuple(tuple(0.5 + 0.5 * x for x in circle[j % sides]) for j in ring))
    return vertices, faces, uv


def mesh_object(name, collection, centers, radii, **options):
    """Link a new Blender mesh in the chosen collection without editing selection."""
    import bpy

    vertices, faces, coords = sections(centers, radii, **options)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    layer = mesh.uv_layers.new(name="SectionUV")
    for poly, values in zip(mesh.polygons, coords):
        for index, value in zip(poly.loop_indices, values):
            layer.data[index].uv = value
        poly.use_smooth = poly.index < len(faces) - 2
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    return obj
