extends RefCounted
## Metres and seconds. +Y up, vehicle +X forward, +Z on its right.
## Project point velocity relative to the supporting surface, not speed magnitude.

static func speed_at(linear: Vector3, angular: Vector3, arm_from_com: Vector3,
        forward: Vector3, surface_velocity: Vector3) -> float:
    return (linear + angular.cross(arm_from_com) - surface_velocity).dot(forward.normalized())


## Signed Ackermann steering about +Y. Curvature belongs to the rear axle
## midpoint. Use inside the normal steering envelope (1 + curvature*z > 0).
static func steer(wheelbase: float, z: float, curvature: float) -> float:
    return atan2(wheelbase * curvature, 1.0 + z * curvature)


## One state per independently rotating wheel or driven belt.
## Equivalent mass = inertia / radius^2. Positive rim means forward rolling.
class Roller:
    var rim := 0.0
    var distance := 0.0
    var _mass: float

    func _init(equivalent_mass: float):
        _mass = equivalent_mass

    func reset() -> void:
        rim = 0.0
        distance = 0.0

    ## Returns signed forward force on the chassis in N. Torque inputs are
    ## expressed as force at the rim. Contact budget is zero while airborne.
    ## Surface speed is the velocity of the carrier in the rolling direction.
    func advance(dt: float, surface_speed: float, motor: float, brake: float,
            traction_limit: float, stiffness: float = 14000.0) -> float:
        if not (is_finite(dt) and is_finite(_mass) and is_finite(surface_speed)
                and is_finite(motor) and is_finite(brake) and is_finite(traction_limit)
                and is_finite(stiffness)):
            return 0.0
        if dt <= 0.0 or _mass <= 0.0 or brake < 0.0 or traction_limit < 0.0 or stiffness <= 0.0:
            return 0.0
        var step := dt / _mass
        var free := move_toward(rim + motor * step, 0.0, brake * step)
        # Implicit linear contact for a frozen carrier velocity within this step.
        var demand := (free - surface_speed) / (step + 1.0 / stiffness)
        var force := clampf(demand, -traction_limit, traction_limit)
        rim = free - force * step
        distance += rim * dt
        return force
