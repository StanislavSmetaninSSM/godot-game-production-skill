extends RefCounted
## Walk geometry. All distances must share units and one reference frame.
## In a plane with forward +X and up +Y, positive pitch lifts the toe.
## Return ankle relative to a stationary flat-foot origin on the floor.
static func rocker(pitch: float, heel: float, toe: float, depth: float) -> Vector2:
    if not is_finite(pitch) or absf(pitch) >= PI/2 or not _size(heel) or not _size(toe) or not _size(depth):
        return Vector2.INF
    var pivot := Vector2(toe if pitch < 0.0 else -heel, -depth)
    return Vector2(pivot.x, 0) - pivot.rotated(pitch)

## Analytic three-link solve. The tip is a planted or swinging paw landmark.
## Project forward off the root-tip line. Positive distal tilt moves the paw
## ahead of its wrist/hock. Use pole_sign -1 for elbow, +1 for stifle.
## Impossible reach, bad dimensions and degenerate planes return no result.
static func chain(root: Vector3, tip: Vector3, forward: Vector3, pole_sign: float,
        upper: float, lower: float, distal: float, tilt: float) -> PackedVector3Array:
    var none := PackedVector3Array()
    if not root.is_finite() or not tip.is_finite() or not forward.is_finite() or not is_finite(tilt):
        return none
    if absf(pole_sign) != 1.0 or not _size(upper) or not _size(lower) or not _size(distal):
        return none
    var axis := (tip - root).normalized()
    if axis.is_zero_approx():
        return none
    var across := forward.slide(axis)
    if across.length_squared() < 1e-10:
        return none
    var wrist := tip - distal * (axis * cos(tilt) + across.normalized() * sin(tilt))
    var span := root.distance_to(wrist)
    if span >= upper + lower or span <= absf(upper - lower):
        return none
    var line := (wrist - root) / span
    var pole := axis.cross(across).cross(line).normalized()
    var projection := (upper*upper - lower*lower + span*span) / (2.0 * span)
    var square := upper*upper - projection*projection
    if square <= 0.0 or not is_finite(square):
        return none
    var hinge := root + projection * line + pole_sign * sqrt(square) * pole
    return PackedVector3Array([root, hinge, wrist, tip])

## Soft maximum for two required pelvis drops. Keep a small knee reserve
## when both legs constrain the pelvis. Inputs are measured positive down.
static func settle(a: float, b: float, transition: float) -> float:
    if not is_finite(a) or not is_finite(b) or not _size(transition):
        return INF
    return .5 * (a + b + sqrt((a-b)*(a-b) + transition*transition))

static func _size(x: float) -> bool:
    return is_finite(x) and x > 0.0

## Positive boot angle points down in side-view art. At step boundaries
## the swinging leg becomes the other leg's support without a pitch cut.
static func boot_pitch(swing_turn: bool, u: float, accent: float, land: float, push: float) -> float:
    if not is_finite(u) or u < 0.0 or u > 1.0 or not is_finite(accent) or not _size(land) or not _size(push):
        return INF
    if not swing_turn:
        return -land*(1.0-smoothstep(0.0,.19,u)) + push*smoothstep(.74,1.0,u)
    var arc := smoothstep(.06,.31,u) * (1.0-smoothstep(.31,.68,u))
    return lerpf(push,-land,smoothstep(.26,.83,u)) + (.11+.105*clampf(accent,0.,1.))*arc

## A dimensionless early-stance compression envelope for the new support.
static func accept(step_fraction: float) -> float:
    return smoothstep(0.,.145,step_fraction) * (1.-smoothstep(.145,.44,step_fraction))

## Signed separation of two mesh cross sections along a forward axis.
## A nonpositive gap flags a possible fold. Invalid input returns -INF.
static func section_gap(a: PackedVector3Array, b: PackedVector3Array, axis: Vector3) -> float:
    if a.size() < 3 or b.size() < 3 or not axis.is_finite() or axis.is_zero_approx():
        return -INF
    var direction := axis.normalized()
    var end_a := -INF
    var start_b := INF
    for p in a:
        if not p.is_finite():
            return -INF
        end_a = maxf(end_a, (p - a[0]).dot(direction))
    for p in b:
        if not p.is_finite():
            return -INF
        start_b = minf(start_b, (p - a[0]).dot(direction))
    var gap := start_b - end_a
    return gap if is_finite(gap) else -INF
