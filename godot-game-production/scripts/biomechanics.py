"""Measure a visible limb in its support frame. No force or health estimates."""
from math import acos, degrees, dist, fsum, isfinite
from numbers import Real


def _number(value):
    return isinstance(value, Real) and not isinstance(value, bool) and isfinite(value)


def _point(coords, dimension):
    if not isinstance(coords, (list, tuple)) or len(coords) != dimension:
        raise ValueError("wrong coordinate dimension")
    if not all(_number(v) for v in coords):
        raise ValueError("nonfinite coordinate")
    return tuple(coords)


def _flex(a, b, c):
    ab, bc = dist(a, b), dist(b, c)
    cosine = fsum((x-y)/ab * ((y-z)/bc) for x, y, z in zip(a, b, c))
    return degrees(acos(min(1., max(-1., cosine))))


def inspect_limb(rows, lengths, *, first, count):
    """Measure one continuous walking limb, one sample per integer tick.

    Each row supplies tick, ordered joints and currently planted anchors.
    Use stable names for the same physical landmarks, including both endpoints
    on flat support. All points share 2D or 3D axes, scale and support space.
    Lengths are declared rest spans, not averages fitted to the take.
    Returns observed landing ticks, absolute span errors and drift in scene
    units, plus adjacent-frame changes in unsigned flexion in degrees.
    Check anatomical bend direction separately with a rig-specific pole.
    """
    if type(first) is not int or type(count) is not int or count < 2 or len(rows) != count:
        raise ValueError("incomplete interval")
    if len(lengths) < 2 or not all(_number(v) and v > 0 for v in lengths):
        raise ValueError("need positive reference lengths")
    anchors = {}
    errors = [0.] * len(lengths)
    changes = [0.] * (len(lengths)-1)
    previous = None
    dimension = None
    drift = 0.
    landings = []
    held = 0
    for tick, row in enumerate(rows, first):
        if not isinstance(row, dict) or type(row.get('tick')) is not int or row['tick'] != tick:
            raise ValueError("missing or duplicate tick")
        raw, fixed = row.get('joints'), row.get('anchors')
        if not isinstance(raw, (list, tuple)) or len(raw) != len(lengths)+1:
            raise ValueError("incomplete chain")
        if dimension is None:
            if not isinstance(raw[0], (list, tuple)) or len(raw[0]) not in (2, 3):
                raise ValueError("need 2D or 3D points")
            dimension = len(raw[0])
        chain = [_point(p, dimension) for p in raw]
        for i, baseline in enumerate(lengths):
            span = dist(chain[i], chain[i+1])
            if not isfinite(span) or span <= 0:
                raise ValueError("collapsed or invalid segment")
            errors[i] = max(errors[i], abs(span-baseline))
        angles = [_flex(*chain[i:i+3]) for i in range(len(changes))]
        if previous is not None:
            changes = [max(high, abs(a-b)) for high, a, b in zip(changes, angles, previous)]
        previous = angles
        if not isinstance(fixed, dict) or any(not isinstance(k, str) or not k for k in fixed):
            raise ValueError("missing or invalid contact map")
        if fixed and not anchors and tick > first:
            landings.append(tick)
        continuing = {}
        for key, point in fixed.items():
            current = _point(point, dimension)
            start = anchors.get(key, current)
            if key in anchors:
                held += 1
                drift = max(drift, dist(current, start))
            continuing[key] = start
        anchors = continuing
    if len(landings) < 2 or not held:
        raise ValueError("no complete walking cycle or sustained contact")
    return dict(landings=landings, length_errors=errors, peak_angle_change=changes,
                max_drift=drift, hold_observations=held)

def inspect_shell(vertices, triangles, *, quantum):
    """Check one indexed triangle shell for exposed edges after seam welding.

    Round coordinates onto the caller's grid (in model units). This is an
    edge and face-connectivity test only. It does not prove attachment to the
    parent, lack of self-intersection, outward orientation or surface quality.
    """
    if not _number(quantum) or quantum <= 0 or not vertices or not triangles:
        raise ValueError("expected a mesh and a positive weld grid")
    keys = {}
    ids = []
    for vertex in vertices:
        scaled = [x / quantum for x in _point(vertex, 3)]
        if not all(map(isfinite, scaled)):
            raise ValueError("coordinates too large for weld grid")
        key = tuple(round(x) for x in scaled)
        ids.append(keys.setdefault(key, len(keys)))
    coords = list(keys)
    edges = {}
    neighbours = {}
    collapsed = 0
    for face_id, face in enumerate(triangles):
        if (not isinstance(face, (list, tuple)) or len(face) != 3 or
                any(type(i) is not int or i < 0 or i >= len(ids) for i in face)):
            raise ValueError("invalid triangle indices")
        a, b, c = (ids[i] for i in face)
        u = [x-y for x, y in zip(coords[b], coords[a])]
        v = [x-y for x, y in zip(coords[c], coords[a])]
        if all(u[i]*v[i-1] == u[i-1]*v[i] for i in range(3)):
            collapsed += 1
            continue
        neighbours[face_id] = set()
        for x, y in ((a, b), (b, c), (c, a)):
            uses = edges.setdefault((min(x, y), max(x, y)), [])
            if uses:
                other = uses[0][0]
                neighbours[face_id].add(other)
                neighbours[other].add(face_id)
            uses.append((face_id, x < y))
    components = 0
    pending = set(neighbours)
    while pending:
        stack = [pending.pop()]
        components += 1
        while stack:
            fresh = pending.intersection(neighbours[stack.pop()])
            stack.extend(fresh)
            pending.difference_update(fresh)
    boundary = sum(len(e) == 1 for e in edges.values())
    bad = sum(len(e) > 2 or (len(e) == 2 and e[0][1] == e[1][1]) for e in edges.values())
    return dict(boundary_edges=boundary, invalid_edges=bad, collapsed=collapsed,
                components=components, closed=components == 1 and not (collapsed or boundary or bad))

def inspect_skin(vertices, triangles, trunk, limbs):
    """Check that labeled regions of one indexed surface share edges.

    Supply the torso vertices including each socket rim. Each nonempty
    limb region contains the remaining vertices on its side of that rim.
    Regions must be disjoint. No coordinate welding is performed. Exclude
    unrelated geometry. Use inspect_shell separately for closedness.
    """
    if not vertices or not triangles or not limbs:
        raise ValueError("missing mesh or limb regions")
    for p in vertices:
        _point(p, 3)
    labels = {}
    for region, group in enumerate([trunk, *limbs]):
        if not group:
            raise ValueError("empty region")
        for v in group:
            if type(v) is not int or v in labels or not 0 <= v < len(vertices):
                raise ValueError("overlap or invalid region vertex")
            labels[v] = region
    owners = {}
    covered = set()
    neighbours = []
    for index, face in enumerate(triangles):
        if (not isinstance(face, (list, tuple)) or len(face) != 3 or
                any(type(v) is not int or not 0 <= v < len(vertices) for v in face)):
            raise ValueError("invalid triangle")
        a, b, c = face
        if len({a, b, c}) != 3:
            raise ValueError("repeated vertex")
        covered.update(face)
        neighbours.append(set())
        for u, v in ((a, b), (b, c), (c, a)):
            uses = owners.setdefault((min(u, v), max(u, v)), [])
            if uses:
                neighbours[uses[0]].add(index)
                neighbours[index].add(uses[0])
            uses.append(index)
    seen = {0}
    stack = [0]
    while stack:
        new = neighbours[stack.pop()] - seen
        seen.update(new)
        stack.extend(new)
    counts = [0] * len(limbs)
    for (a, b), faces in owners.items():
        if len(faces) != 2 or labels.get(a) != 0 or labels.get(b) != 0:
            continue
        sides = [next(labels.get(v, -1) for v in triangles[i] if v not in (a, b))
                 for i in faces]
        if min(sides) == 0 and max(sides) > 0:
            counts[max(sides)-1] += 1
    linked = (len(seen) == len(triangles) and covered == set(labels)
              and all(len(v) <= 2 for v in owners.values()) and all(counts))
    return dict(linked=linked, shared_edges=counts)


def closed_border(edges):
    """Return whether the supplied undirected index pairs form one simple loop.

    Pass each shared edge once at a single attachment. Check seam membership,
    length, geometric folds and the two incident faces separately.
    """
    adjacent = {}
    for pair in edges:
        if not isinstance(pair, (tuple, list)) or len(pair) != 2:
            return False
        a, b = pair
        if type(a) is not int or type(b) is not int or min(a, b) < 0 or a == b:
            return False
        if b in adjacent.setdefault(a, set()):
            return False
        adjacent[a].add(b)
        adjacent.setdefault(b, set()).add(a)
    if not adjacent or any(len(indices) != 2 for indices in adjacent.values()):
        return False
    pending = [next(iter(adjacent))]
    seen = set()
    while pending:
        vertex = pending.pop()
        if vertex not in seen:
            seen.add(vertex)
            pending.extend(adjacent[vertex] - seen)
    return len(seen) == len(adjacent)
