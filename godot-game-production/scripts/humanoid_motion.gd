extends RefCounted
## A continuous walk with one loaded hand. Angles in radians, time in seconds.
## Call once per simulation step. Keep a separate instance per actor.
var _state: Dictionary = {}

func reset() -> void:
    _state.clear()

func _follow(channel: String, target: float, seconds: float, delta: float) -> float:
    var value := lerpf(float(_state.get(channel, target)), target, 1.0 - exp(-delta/seconds))
    _state[channel] = value
    return value

## Right landing at phase 0, left at PI. attention contains yaw and pitch.
## effort and recovery are signed [-1,1], readiness is [0,1].
## Returns controls, not bone transforms. Map these to the rig before solving IK.
func sample(delta: float, phase: float, effort: float, attention: Vector2,
        readiness: float, recovery: float, breath: float) -> Dictionary:
    if not attention.is_finite() or delta <= 0.0:
        return {}
    for value in [delta, phase, effort, readiness, recovery, breath]:
        if not is_finite(value):
            return {}
    var load := _follow("load", clampf(readiness, 0.0, 1.0), .156, delta)
    var energy := _follow("effort", clampf(effort, -1.0, 1.0), .122, delta)
    var relax := _follow("rest", clampf(recovery, -1.0, 1.0), .202, delta)
    var air := clampf(breath, -1.0, 1.0)
    var gaze := Vector2(_follow("look", clampf(attention.x, -.76, .76), .075, delta),
                        _follow("pitch", clampf(attention.y, -.32, .32), .087, delta))
    var turn := _follow("turn", gaze.x*.32, .201, delta)
    var transfer := sin(phase-.17)
    var beat := cos(phase-.135)
    var carry := _follow("carry", beat, .082, delta)
    var bend := _follow("bend", carry, .073, delta)
    var stance := (.012*energy-.023*load+.013*air)
    var hip := Vector3(.008*transfer*(energy-load)+.005*load,
        stance*.27, .009*relax-.006*load)
    var pelvis := Vector3(0.0, (.053+.014*energy)*cos(phase)+.16*turn,
        -(.024+.011*load)*transfer-.009*relax)
    var chest := Vector3(-.041+stance+.009*cos(2*phase-.43),
        turn-(.103+.03*energy-.046*load)*carry+.022*relax,
        (.028+.016*energy)*transfer-.035*load+.017*relax)
    var head := Vector3(-.017+.011*sin(2*phase-.72)+gaze.y, gaze.x+.022*carry,
        .014*transfer+.048*gaze.x)
    # Free arm follows shoulder rotation. Elbow recovery lags the backswing.
    var free := -.25+(.333+.116*energy-.158*load)*carry+.138*relax
    free += (.067*relax+.042*load)*sin(2*phase-.4)+.128*load
    var elbow := .66+.15*bend+.31*load-.15*relax+.16*energy*sin(phase-.66)
    var loaded := -.155-(.224+.066*energy-.157*load)*carry+.248*load-.104*relax
    var support := .75+.246*load+.06*relax+.073*sin(phase+.48)*(.48-load)
    # Set this orientation on the carrying wrist. The prop stays rigidly socketed.
    var target := -.36+.55*load+.127*relax-(.135-.065*load)*carry+.043*air
    var blade := _follow("blade", target, .088, delta)
    return {hip=hip, pelvis=pelvis, chest=chest, head=head, gaze=gaze, turn=turn,
        free=free, elbow=elbow, loaded=loaded, support=support, load=load, rest=relax,
        blade=blade, blade_target=target}
