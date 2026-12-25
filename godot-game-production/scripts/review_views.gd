extends RefCounted
## Fixed stations around a subject. Order is low, level, high, then a close approach.
## Keep world transforms, pose and exposure identical across revisions.
static func orbit(center: Vector3, radius: float, steps: int = 12) -> PackedVector3Array:
    var result := PackedVector3Array()
    if not center.is_finite() or not is_finite(radius) or radius <= 0.0 or steps < 4 or steps > 360:
        return result
    for elevation in [-0.25, 0.0, 0.56]:
        for k in steps:
            var azimuth := TAU * k / steps
            var normal := Vector3(sin(azimuth)*cos(elevation), sin(elevation), cos(azimuth)*cos(elevation))
            result.append(center + radius * normal)
    result.append(center + Vector3(0.0, 0.04, 0.54) * radius)
    return result
