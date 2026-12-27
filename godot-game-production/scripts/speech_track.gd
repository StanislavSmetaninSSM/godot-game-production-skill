extends RefCounted
## Timed speech only. The actor owns expression, gaze and final mouth geometry.
## Times are milliseconds from the first decoded PCM frame, not render frames.
const SHAPES = {
    # jaw, seal, rounding, width, lower lip to teeth, tongue, speech influence
    "rest": [0.,0.,0.,0.,0.,0.,0.],
    "M": [0.,1.,0.,0.,0.,0.,1.],
    "F": [.13,0.,0.,.38,1.,0.,1.],
    "A": [.95,0.,0.,.30,0.,0.,1.],
    "E": [.53,0.,0.,.74,0.,0.,1.],
    "I": [.28,0.,0.,1.,0.,0.,1.],
    "O": [.76,0.,.79,0.,0.,0.,1.],
    "U": [.34,0.,1.,0.,0.,0.,1.],
    "S": [.16,0.,.08,.52,.42,0.,1.],
    "L": [.37,0.,0.,.32,0.,1.,1.],
    "SH": [.24,0.,.51,.05,.52,0.,1.],
    "K": [.38,0.,.06,.08,0.,.18,1.]
}
const KEYS = ["jaw","seal","rounding","width","teeth","tongue","active"]
const RELEASE_MS = 90.0
var _times := PackedFloat64Array()
var _poses := []
var _end := 0.0
var _cut := -1.0
var _held := {}

static func digest(pcm: PackedByteArray) -> String:
    var h := HashingContext.new()
    h.start(HashingContext.HASH_SHA256)
    h.update(pcm)
    return h.finish().hex_encode()

func bind_audio(cues: Array, sha256: String, pcm: PackedByteArray, duration_s: float) -> bool:
    # Fail closed even when replacing a line in flight.
    _times.clear()
    _poses.clear()
    _cut = -1.0
    _held.clear()
    if not is_finite(duration_s) or duration_s <= 0 or cues.size() < 2:
        return false
    if pcm.is_empty() or digest(pcm) != sha256:
        return false
    var times := PackedFloat64Array()
    var poses := []
    var last := -1.0
    for c in cues:
        if not c is Array or c.size() != 2 or not typeof(c[0]) in [TYPE_INT, TYPE_FLOAT]:
            return false
        var ms := float(c[0])
        if not is_finite(ms) or ms < 0 or ms <= last or ms > duration_s * 1000.0 + .001:
            return false
        if not c[1] is String or not SHAPES.has(c[1]):
            return false
        last = ms
        times.append(ms)
        poses.append(c[1])
    if times[0] != 0 or poses[0] != "rest" or poses[-1] != "rest":
        return false
    _times = times
    _poses = poses
    _end = duration_s * 1000.0
    return true

static func _blend(a: Array, b: Array, weight: float) -> Dictionary:
    var result := {}
    for i in KEYS.size():
        result[KEYS[i]] = lerpf(a[i], b[i], weight)
    return result

func sample(seconds: float) -> Dictionary:
    var ms := 1000.0 * seconds
    if not is_finite(ms) or ms < 0 or _times.is_empty():
        return _blend(SHAPES.rest, SHAPES.rest, 0.)
    if _cut >= 0:
        var fade := 1.0 - smoothstep(_cut, _cut + RELEASE_MS, ms)
        var result := {}
        for k in KEYS:
            result[k] = _held[k] * fade
        return result
    if ms >= _end or ms >= _times[-1]:
        return _blend(SHAPES.rest, SHAPES.rest, 0.)
    var j := maxi(1, _times.bsearch(ms))
    var a := _times[j-1]
    var b := _times[j]
    # Hold through long gaps, anticipate a consonant, hit even brief closures.
    var start := maxf(a, b - 110.)
    if _poses[j] == "rest":
        start = a
        b = minf(b, a + 100.)
    return _blend(SHAPES[_poses[j-1]], SHAPES[_poses[j]], smoothstep(start, b, ms))

func cancel(seconds: float) -> void:
    # Continue advancing this local clock after stopping the audio device.
    if _cut < 0 and is_finite(seconds):
        _held = sample(seconds)
        _cut = maxf(0., seconds * 1000.0)
