"""Audit a flat, stationary-floor 60 Hz transition fixture. See 2d-transitions.md."""
import math
import statistics


def _require(condition, reason):
    if not condition:
        raise ValueError(reason)


def _number(x):
    return type(x) in (int, float) and math.isfinite(x)


def _vector(v, size):
    return isinstance(v, list) and len(v) == size and all(_number(x) for x in v)


def check(rows, commands, stride, height, events):
    """Compare a complete route to independent input and accepted-event schedules.

    The first observation starts on the floor with zero phase and no jump held.
    The fixture has no platform carry, coyote time, input buffering or air jumps.
    """
    _require(len(rows) == len(commands) >= 2, "missing ticks or commands")
    _require(_number(stride) and stride > 0 and _number(height) and height > 0, "bad scale")
    _require(set(events) == {"launch", "cut", "land"} and events["launch"]
             and len(events["launch"]) == len(events["land"]), "incomplete event contract")
    for seq in events.values():
        _require(all(type(t) is int and 0 <= t < len(rows) for t in seq)
                 and seq == sorted(set(seq)), "invalid expected edges")
    count = len(rows[0]["joints"])
    _require(count >= 12 and count % 2 == 0, "need head, hips and four limb ends")
    phase = 0.0
    floor, held, can_cut = True, False, False
    previous = None
    peak = [0.0] * (count // 2)
    turn_peak = 0.0
    for k, (r, cmd) in enumerate(zip(rows, commands)):
        _require(type(r["tick"]) is int and r["tick"] == k, f"tick {k}")
        _require(len(cmd) == 3 and _number(cmd[0]) and abs(cmd[0]) <= 1
                 and type(cmd[1]) is bool and type(cmd[2]) is bool
                 and r["command"] == cmd and all(type(a) is type(b) for a, b in zip(r["command"], cmd)),
                 f"command {k}")
        _require(all(_number(r[key]) for key in ("dx", "vy", "phase", "facing"))
                 and -1 <= r["facing"] <= 1 and 0 <= r["phase"] < 1
                 and _vector(r["root"], 2) and _vector(r["joints"], count), f"pose {k}")
        for label, times in events.items():
            _require(type(r[label]) is bool and r[label] == (k in times), f"{label} {k}")
        floor_now = r["floor"]
        _require(type(floor_now) is bool and r["land"] == (floor_now and not floor), f"contact {k}")
        if r["launch"]:
            _require(cmd[2] and not held and floor and not floor_now and r["vy"] < 0, f"launch {k}")
            can_cut = True
        if r["cut"]:
            _require(can_cut and held and not cmd[2] and not floor_now and r["vy"] <= 0, f"cut {k}")
        if floor_now or r["cut"] or r["vy"] >= 0:
            can_cut = False
        if floor_now and floor:
            phase = (phase + r["dx"] / stride) % 1
        _require(abs(math.remainder(phase - r["phase"], 1)) <= 0.0001, f"phase {k}")
        state = next((key for key in events if r[key]), None)
        if not state and not floor_now:
            state = "rise" if r["vy"] < 0 else "fall"
        allowed = {state} if state else {"turn", "brake", "idle", "walk", "run"}
        _require(r["state"] in allowed, f"state {k}")
        world = r["joints"]
        local = [(world[i] - r["root"][0], world[i+1] - r["root"][1]) for i in range(0, count, 2)]
        if previous is not None:
            last = rows[k-1]
            _require(abs(r["root"][0] - last["root"][0] - r["dx"]) < .002, f"travel {k}")
            delta = abs(r["facing"] - last["facing"])
            turn_peak = max(turn_peak, delta)
            _require(delta <= .26, f"instant mirror {k}")
            steps = [math.dist(a, b) for a, b in zip(local, previous)]
            for j, amount in enumerate(steps):
                _require(amount <= height * (.05 if j < 2 else .15), f"joint jump {k}/{j}")
                peak[j] = max(peak[j], amount)
            if abs(r["dx"]) > .001 or not floor_now or state or delta > .001:
                _require(max(steps[:6]) > .0001, f"frozen body {k}")
        previous, floor, held = local, floor_now, cmd[2]
    _require(floor, "unfinished flight")
    return {"ticks": len(rows), "max_joint_step": peak, "max_facing_step": turn_peak}


def display(draws, rows, cycles=3):
    """Post-draw rows are [microseconds, tick, world joint array], through next start."""
    n = len(rows)
    _require(n >= 2 and type(cycles) is int and cycles > 0 and draws, "empty display")
    _require(all(type(r["tick"]) is int and r["tick"] == i for i, r in enumerate(rows)),
             "reference order")
    size = len(rows[0]["joints"])
    _require(size >= 12 and size % 2 == 0, "reference shape")
    times, indices = [], []
    last_us, last_k = -1, None
    for i, (us, k, pose) in enumerate(draws):
        _require(type(us) is int and us > last_us and type(k) is int and 0 <= k < n, f"draw {i}")
        _require(_vector(pose, size) and _vector(rows[k]["joints"], size)
                 and math.dist(pose, rows[k]["joints"]) <= .002, f"rendered pose {i}")
        if k != last_k:
            _require(k == len(times) % n, f"missed tick before draw {i}")
            times.append(us)
            indices.append(i)
        last_us, last_k = us, k
    _require(len(times) == cycles * n + 1 and indices[-1] == len(draws)-1, "incomplete wrap")
    reports = []
    for start in range(0, cycles*n, n):
        stop = start + n
        duration = (times[stop] - times[start]) / 1e6
        _require(abs(duration - n/60) <= .1, "cycle duration")
        gaps = sorted((times[j+1] - times[j])/1000 for j in range(start, stop))
        reports.append({"ticks": n, "seconds": duration, "repeats": indices[stop]-indices[start]-n,
                        "median_ms": statistics.median(gaps), "p95_ms": gaps[math.ceil(.95*n)-1],
                        "worst_ms": gaps[-1]})
    return reports
