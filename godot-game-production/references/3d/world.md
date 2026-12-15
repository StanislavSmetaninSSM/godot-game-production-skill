# World building, roads and vegetation

## Space before kit pieces

Use a player proxy, the game camera and one known dimension. For a building, model the footprint, roofline, approach, entrance, circulation, landings and useful windows as a whole. Traverse the route in both directions. Look for confusing silhouettes, blocked sightlines, camera clipping and stairs whose visual tread disagrees with collision. Check a low and a high angle when elevation matters.

Derive modules from repeated bays only after the whole structure reads. Write down grid unit, wall thickness, floor-to-floor height, pivot and forward convention, connector locations and permissible spans. Separate standard pieces, matching variants, unique corners, focal pieces and surface-only variations. Assemble a straight run, inside and outside corners, a closed loop and an opening with its frame. Verify closure, normals, light leaks and accessible navigation. Avoid cumulative rounding by placing connectors in the same grid space.

For trim and panels use linked source meshes and non-destructive bevels where repeated. Test trim continuity across material seams and LODs. Keep gutters, posts and brackets attached to a plausible support. Use a single example of each street fixture in context beside a standing player. Verify bench seat height, entry reach, sign height and pole contact on a slope. Test repeated props for shared material edits, tiling, collision density and visibility from behind.

## Roads and continuous geometry

1. Define a connected centerline graph. At each branch state elevation, lane or path width, shoulder, curb, slope and where paths merge. Mark crossings and height changes explicitly. Use segment length or curvature to determine subdivisions.
2. Evaluate cross-sections in a stable local frame. For ground-bound paths project the tangent onto the terrain plane, derive a lateral direction and keep its orientation continuous. Handle zero-length edges, vertical steps and hairpins as distinct transitions. Clamp sharp joins or insert bevels to avoid folded inner edges.
3. At a junction trim the incoming strips, share exact boundary positions and build a connector patch. Carry curb breaks, ramps and accessibility across it. A crossing at a different elevation may be a bridge, with no connection.
4. Advance the longitudinal UV by accumulated length. Select seams intentionally at junctions. Patch the ground and normals after grading. Inspect painted lines for stretch, flickering or sliding.
5. Traverse the steepest approach, tightest turn and every connection with the actual collision body and a navigation agent. Check the camera and distant seams under oblique light.

## Vegetation from structure

- Establish root, trunk lean, taper and attachment heights. Sketch large branch directions and crown voids. Hide leaves and compare the massing from two angles. A small number of related branch families produces a recognizable growth pattern.
- Create a trial leaf cluster with a defined attachment, primary axis and depth. Use geometry for close parallax and important contour breaks. For a dense interior compare a bent card or baked cluster. Trim empty card corners. Check backfaces, alpha cost, shadows, texture mip edges and a side-on view.
- Organize variation around age, lean, crown ratio, branch loss and region. Vary meadow density with clumps and clearings, keep paths readable and embed roots in slopes. Define whether bushes occlude, block movement or merely decorate.
- For wind, keep the base fixed, concentrate displacement at flexible ends and desynchronize adjacent clumps without tearing a common branch. Check the strongest gust against clearance and culling bounds. Keep collision stable where the game requires it.

## Procedural production inside Godot

Describe a small family through [the production grammar](../procedural-art.md). Store units, named roles, ranges, disallowed combinations and separate random streams for layout, geometry and color. A material variation must not relocate a tree. Keep authored exceptions addressable by stable ID. Store the source recipe, then generate visual and collision resources from the same approved parameters. Preserve a hand-edited parent scene across regeneration.

Compare one authored mesh, shared mesh instances and grouped MultiMesh patches at the worst visible density. Test culling at patch edges and LOD transitions while moving. Profile frame time, draw calls, shadow passes, alpha overdraw and memory in the target renderer. Include the canonical, random, boundary and worst-observed cases, retaining failed samples. Record visibility and navigation independently.

## Scope a ramp change

Determine whether the request concerns roof pitch, a road transition, a traversable incline or an animation signal. Keep a roof anchored to ridge, footprint and eaves. On a road preserve crossfall, lane width and the elevation at each join. For a traversal defect compare the rendered surface with collision, navigation and floor detection in both directions before editing geometry. A missed trigger with correct contact belongs to the signal or state owner.
