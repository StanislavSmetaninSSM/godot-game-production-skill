extends RefCounted
## Y-up platform helpers. Queries belong in the physics tick.
## candidate uses proposed XZ and the previous supported Y.
static func floor_at(space: PhysicsDirectSpaceState3D, candidate: Vector3,
        rise: float, drop: float, mask: int, min_up: float = 0.65) -> Dictionary:
    if (space == null or not candidate.is_finite() or mask <= 0
            or not is_finite(rise) or not is_finite(drop) or rise <= 0 or drop <= 0
            or not is_finite(min_up) or min_up <= 0 or min_up > 1):
        return {}
    var top := candidate + Vector3.UP * rise
    var bottom := candidate - Vector3.UP * drop
    var query := PhysicsRayQueryParameters3D.create(top, bottom, mask)
    query.hit_back_faces = false
    var hit := space.intersect_ray(query)
    if hit.is_empty() or hit.normal.y < min_up:
        return {}
    return hit

## Azimuth relative to the unrolled camera on the ground plane.
## Zero faces the viewer, positive goes towards screen right.
static func azimuth(heading: Vector3, camera_basis: Basis) -> float:
    var v := Vector2(heading.x, heading.z)
    var toward := Vector2(camera_basis.z.x, camera_basis.z.z)
    if (not heading.is_finite() or not camera_basis.is_finite()
            or v.length_squared() < 1e-10 or toward.length_squared() < 1e-10):
        return NAN
    return atan2(v.cross(toward), v.dot(toward))

## 0 near, 2 right, 4 far, 6 left. -1 means unknown.
## Use a retained WORLD heading during a camera orbit, even at rest.
static func octant(heading: Vector3, camera_basis: Basis, prior: int,
        margin_deg: float = 3.0) -> int:
    if (not heading.is_finite() or not camera_basis.is_finite()
            or prior < -1 or prior > 7 or not is_finite(margin_deg)
            or margin_deg < 0 or margin_deg >= 22.5):
        return -1
    if Vector2(camera_basis.z.x, camera_basis.z.z).length_squared() < 1e-10:
        return -1
    if Vector2(heading.x, heading.z).length_squared() < 1e-10:
        return prior
    var angle := azimuth(heading, camera_basis)
    var sector := TAU / 8.0
    if prior >= 0 and absf(angle_difference(prior * sector, angle)) <= sector / 2.0 + deg_to_rad(margin_deg):
        return prior
    return posmod(roundi(angle / sector), 8)

## Probe one in-frame witness, not the whole sprite. Return {} for invalid
## coverage. Restrict the mask to real occluders and omit the observer.
static func sight(space: PhysicsDirectSpaceState3D, camera: Camera3D,
        witness: Vector3, mask: int, skin: float = 0.002) -> Dictionary:
    if (space == null or camera == null or not camera.is_inside_tree() or mask <= 0
            or not witness.is_finite() or not is_finite(skin) or skin < 0
            or camera.is_position_behind(witness) or not camera.is_position_in_frustum(witness)):
        return {}
    var pixel := camera.unproject_position(witness)
    var direction := camera.project_ray_normal(pixel)
    var start := camera.project_ray_origin(pixel)
    # Perspective rays originate at the eye. Skip geometry clipped by near.
    if camera.projection != Camera3D.PROJECTION_ORTHOGONAL:
        var forward := -camera.get_camera_transform().basis.z.dot(direction)
        if forward <= 0:
            return {}
        start += direction * (camera.near / forward)
    var distance := (witness - start).dot(direction)
    if distance <= skin:
        return {}
    var query := PhysicsRayQueryParameters3D.create(start, witness - direction * skin, mask)
    query.hit_from_inside = true
    var hit := space.intersect_ray(query)
    return {"clear": hit.is_empty(), "blocker": hit.get("collider"),
            "pixel": pixel, "distance": distance}
