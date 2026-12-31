extends RefCounted
## Small static planar visibility graph. Rebuild on obstacle changes.
## Inflated solid AABBs conservatively bound a disc. Empty means no safe route found.
var _area: Rect2
var _walls: Array[Rect2] = []
var _vertices: Array[Vector2] = []
var _links: Array = []
var _valid := false

func _init(bounds: Rect2, walls: Array, radius: float, margin: float):
    if (not bounds.is_finite() or not is_finite(radius) or radius <= 0
            or not is_finite(margin) or margin <= 0):
        return
    _area = bounds.grow(-radius)
    if not _area.has_area() or not _area.is_finite():
        return
    for wall in walls:
        if (typeof(wall) != TYPE_RECT2 or not wall.is_finite() or not wall.has_area()
                or not wall.grow(radius+margin).is_finite()):
            return
        _walls.append(wall.grow(radius))
    _valid = true
    for wall in _walls:
        var r := wall.grow(margin)
        for p in [r.position, Vector2(r.end.x,r.position.y), r.end, Vector2(r.position.x,r.end.y)]:
            if clear(p,p) and not _vertices.has(p):
                _vertices.append(p)
                _links.append([])
    for i in _vertices.size():
        for j in i:
            if clear(_vertices[i],_vertices[j]):
                _links[i].append(j)
                _links[j].append(i)

## Closed segment and closed obstacle. Touching a forbidden box is unsafe.
func clear(a: Vector2, b: Vector2) -> bool:
    if (not _valid or not a.is_finite() or not b.is_finite()
            or not _area.has_point(a) or not _area.has_point(b)):
        return false
    var d := b-a
    for wall in _walls:
        var lo := 0.0
        var hi := 1.0
        for axis in 2:
            var u: float = wall.position[axis]-a[axis]
            var v: float = wall.end[axis]-a[axis]
            if d[axis] == 0.0:
                if u > 0.0 or v < 0.0:
                    lo = INF
                    break
            else:
                u /= d[axis]
                v /= d[axis]
                lo = maxf(lo,minf(u,v))
                hi = minf(hi,maxf(u,v))
        if lo <= hi:
            return false
    return true

## Dijkstra from the visible start corners. Result excludes start and includes goal.
func route(start: Vector2, goal: Vector2) -> PackedVector2Array:
    var result := PackedVector2Array()
    if clear(start,goal):
        result.append(goal)
        return result
    if not clear(start,start) or not clear(goal,goal):
        return result
    var cost := PackedFloat64Array()
    var parent := PackedInt32Array()
    var done := PackedByteArray()
    for v in _vertices:
        cost.append(start.distance_to(v) if clear(start,v) else INF)
        parent.append(-1)
        done.append(0)
    var best := INF
    var last := -1
    for iteration in _vertices.size():
        var next := -1
        var shortest := best
        for i in _vertices.size():
            if done[i] == 0 and cost[i] < shortest:
                shortest = cost[i]
                next = i
        if next < 0:
            break
        done[next] = 1
        var v := _vertices[next]
        var total := shortest + v.distance_to(goal)
        if total < best and clear(v,goal):
            best = total
            last = next
        for neighbor in _links[next]:
            var c := shortest + v.distance_to(_vertices[neighbor])
            if c < cost[neighbor]:
                cost[neighbor] = c
                parent[neighbor] = next
    if last >= 0:
        result.append(goal)
        while last >= 0:
            result.append(_vertices[last])
            last = parent[last]
        result.reverse()
    return result
