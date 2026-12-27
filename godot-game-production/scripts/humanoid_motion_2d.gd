extends RefCounted
## Additive side-view arm angles in radians, facing +X. Phase gains PI per step.
## Feed continuous acting controls. Compose before FK, solve contacts afterwards.

static func cue(t: float, start: float, peak: float, release: float, end: float) -> float:
    if not (start < peak and peak <= release and release < end):
        return 0.0
    return smoothstep(start, peak, t) * (1.0 - smoothstep(release, end, t))


## Phase zero is the back of this arm's swing. Drive changes recovery timing,
## fold biases the elbow, tuck progressively gathers the forearm towards the chest.
## Returns upper and forearm corrections to absolute angles, then wrist relative to forearm.
static func free_arm(phase: float, drive: float, fold: float, tuck: float) -> Vector3:
    if not Vector3(phase, drive, fold).is_finite() or not is_finite(tuck):
        return Vector3.ZERO
    var d := clampf(drive, -1.0, 1.0)
    var f := clampf(fold, -1.0, 1.0)
    var h := clampf(tuck, 0.0, 1.0)
    # Move the reversal. Permit a wider return and a slower forward suspension.
    var p := phase - 0.18
    var arc := p - 0.34*d - 0.16*f*sin(p)
    var upper := (0.49 + 0.095*f)*cos(arc) - 0.49*cos(p)
    var lower := (0.39 + 0.07*d)*cos(arc - 0.46 - 0.24*f) - 0.39*cos(p - 0.46)
    var bend := f*(0.145 - 0.077*cos(arc - 0.78)) + 0.056*d*sin(2.0*arc - 1.1)
    return Vector3(upper + 0.23*bend - h*(0.25 + 0.32*cos(arc)),
                   lower - bend - h*(0.99 + 0.31*cos(arc - 0.42)),
                   0.09*d*sin(arc - 1.2) - 0.12*f + 0.19*h)


## Separate loaded arm. No free swing or direct prop displacement.
static func carry(phase: float, brace: float, lift: float) -> Vector2:
    if not Vector3(phase, brace, lift).is_finite():
        return Vector2.ZERO
    var b := clampf(brace, -1.0, 1.0)
    var h := clampf(lift, -1.0, 1.0)
    return Vector2(0.057*b*cos(phase - 0.9) - 0.085*h,
                   0.054*b*sin(phase - 1.5) - 0.151*h)
