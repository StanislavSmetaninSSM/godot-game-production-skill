# Tracked and mixed civilian vehicles

Use inside [3D production](production.md) for a visible crawler, mixed chassis, modular equipment or motion check. A vehicle mentioned as scenery in a gameplay bug is no reason to rebuild it. Keep assets editable and the approved silhouette legible.

## Decide what stays

For a bus on tracks, pin the roof line, cabin width, wheel openings, door sill, passenger floor, windows and body overhang to a dimensioned side and front view. Record any missing underside as an estimate. Build the body or reuse the approved host first. Mark suspension volume and passenger access. Test the closest and smallest planned cameras. If the contract protects the body, fit within the available space or report the conflict.

Assign each added assembly a local origin, supported contact, motion axis, travel envelope and owner. A luggage rack must clear both the open hatch and the raised roof. Fit a snow groomer's carrier and the cabin separately. Check for unsupported gaps with a section view and [contact samples](tools.md), then sweep the moving pieces. A fixed parent relationship supplies no clearance guarantee. A mixed wheeled and tracked vehicle needs support heights for both sets at level, compression, unloading and transitions.

## Build a closed run

1. In one side plane, mark ground, wheel axes, support radii and the loaded and unloaded heights. Distinguish the track center curve from its outside tread. Offset the curve by half the thickness from rolling surfaces. Join arcs with tangents. Maintain ground contact along the lower run and clearance on the return. Use a front view to check left and right spacing, roller width and the body's turning envelope.
2. Measure the evaluated length L in world units. For design pitch p, try adjacent integer counts around L/p. For a 6.12 m loop with 90 mm pitch use 68 links. If pitch is fixed, adjust the return curve within approved slack. For adjustable pitch distribute the residual uniformly using L/N. Never hide the residual in the closing link.
3. Sample by arc length, not curve parameter. Place N centers from zero up to but excluding L. At both bends compare the tangent, cross-track axis and outward normal. Check the last-to-first gap, overlap on the inside, tread direction and UV orientation after mirroring. Sample suspension changes separately from simple belt travel.

## Verify motion

For a level no-slip preview with center speed v, yaw rate w in radians per second and center spacing B, compare side speeds v − wB/2 and v + wB/2. Choose the sign convention of the actual project. At 3 m/s, 0.5 rad/s and 2 m spacing the pair is 2.5 and 3.5 m/s. Reverse the turn and verify that they swap. At a pivot they have opposite signs. On grades or mixed support, use measured motion at each contact. Skid steering can involve lateral slip.

Integrate signed distance over time and wrap by loop length. For a repeating tread, preserve phase modulo pitch. The lower surface moves rearward relative to a forward-moving chassis. Compare one painted link to stationary ground marks at normal speed and frame by frame. Check wheel angle against travel divided by radius. Test start, stop, reversal, both turns and the loop seam. Explain any intended slip separately from a drifting UV or a swapped sign.

| Camera | Representation | Delivery check |
| --- | --- | --- |
| Distant | Continuous band with scrolling tread | Rebuild the shader parameter in Godot. Preserve contact height and phase through the LOD switch. |
| Medium | Repeated links on an evaluated guide | Verify instance realization or rebuild placement with MultiMesh. Measure actual render submissions. |
| Close | Explicit links with evaluated local motion | Check exported node count, keys, one intermediate pose, closure and both sides after fresh import. |

Keep collision proxies independent of decorative links. Inspect step clearance, camera, door use and traversability at the worst budgeted instance count. Blender constraints or driver motion alone cannot establish target playback.
