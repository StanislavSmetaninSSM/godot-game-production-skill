extends RefCounted
## Local cell coordinates in [0,1]. Heights are h00,h10,h01,h11.
## The rendered and collision triangles must share the 10 to 01 diagonal.
static func surface(uv: Vector2, h: Vector4) -> float:
    if not uv.is_finite() or not h.is_finite() or uv.x < 0 or uv.y < 0 or uv.x > 1 or uv.y > 1:
        return NAN
    if uv.x + uv.y <= 1.0:
        return h.x + uv.x * (h.y - h.x) + uv.y * (h.z - h.x)
    return h.w + (1.0 - uv.x) * (h.z - h.w) + (1.0 - uv.y) * (h.y - h.w)

## Conservative rectangular aperture check in metres. Size is width, height, length.
## Use the effective uphill envelope including load, bounce and any ground offset.
static func fits(opening: Vector2, size: Vector3, yaw_rad: float, offset: float, margin: float) -> bool:
    if not opening.is_finite() or not size.is_finite() or not is_finite(yaw_rad):
        return false
    if not is_finite(offset) or not is_finite(margin) or margin < 0 or size[size.min_axis_index()] <= 0:
        return false
    var span := absf(cos(yaw_rad)) * size.x + absf(sin(yaw_rad)) * size.z
    return span + 2.0 * (absf(offset) + margin) <= opening.x and size.y + margin <= opening.y

## Keep the previous detail state in the band. Bad thresholds retain full geometry.
static func detailed(distance: float, was_near: bool, enter: float, leave: float) -> bool:
    if not is_finite(distance) or not is_finite(enter) or not is_finite(leave) or enter < 0 or leave <= enter:
        return true
    return distance < leave if was_near else distance <= enter
