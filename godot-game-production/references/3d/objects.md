# Props, products, moving assemblies and breakable scenery

## Build to a function

Identify a prop's contact points first. Hold a cup against a hand proxy, open a chest near a wall, sit at a table or place a lamp beside a book. Choose the faces that dominate the actual shot. Block the complete object and the empty spaces that distinguish it, including the handle opening and space beneath the lid.

For everyday products, separate shell, lid, recessed panel and control surface. Plan seams around the shell split and show where a button travels. Check corner radius against nearby thickness and keep a flat highlight plane. Solve a recess through actual depth where the viewer sees parallax. A surface graphic can supply markings and fine grooves. Test a screen in its off and lit states. Distinguish emissive appearance from an actual light illuminating nearby objects.

Use direct meshes for silhouette breaks, cutouts and stylized bevels. Bake small relief when a detailed source adds value at the player's distance. For hybrid work match the low shape before baking. A broad missing corner will still be missing in profile. Inspect bevel overlap and normals after nonuniform scale. Avoid gratuitous smoothing of designed planes.

## Attachments and articulation

List each moving part, its structural parent, rest transform, pivot in parent space, travel limit, contact surface and protected clearances. A lid has an axis and a seat. A folding lamp has rigid segments and a cable whose path tolerates the motion. A service robot needs stable support, reachable joints and room for its carried load. Test rest, extremes and intermediate states. For a continuously moving part sample the arc near obstacles, with finer spacing where clearance narrows. Sampled positions cannot prove a continuous sweep.

For a pasted-on component diagnose seating, missing recess, wrong scale, incompatible curvature, material response or an accidental outline tangent. Check neutral, oblique and close views. Measure only the relevant pairs with [the audit](tools.md). A shared parent proves no physical connection. An intentional insertion may intersect. Evaluate the functional relation before reshaping. Keep the original pivot when changing a trim mesh.

## Vehicles

Place the ground line, axle centers, wheelbase, tire radius and track before the body. Compare side stance, front track and roof envelope. Trace continuous body curvature with sparse control loops. Fit arches around steering lock and suspension compression, then test loaded and unloaded positions. Distinguish a tire contact patch from a chassis collision proxy. Keep hubs centered and test a complete rotation for wobble. Validate entry openings and camera clearance before detailing.

For a tracked utility machine define a closed path around the running gear, choose repeat pitch from path length and count, then inspect the return at both ends. Compare moving geometry for close shots with animated texture travel at distance. At turns test side-specific movement and visible sliding against the ground.

## Breakable environment pieces

Capture the intact prop first. Choose splitting along grain for timber, panels for a cabinet, irregular chunks for masonry. Make a small number of identifiable gameplay pieces, reserving minor fragments for bounded effects. Give exposed interiors appropriate thickness, UVs and separate material response. Assign stable piece IDs, parent-relative rest transforms and simple collision proxies. Assemble the pieces back to rest and check silhouette, gaps, internal z-fighting and mass distribution.

In Godot let the gameplay state owner switch intact and broken collisions exactly once. Verify unaffected neighbors, fragments settling, pool reuse, repeated break/reset, save/load if applicable and the worst simultaneous count. Source physics or constraints do not supply game behavior. Keep edits confined to the requested feature.

## Decide the boundary of a repair

A product screen defect starts at its panel, source artwork, UV and state. Preserve the case unless the seam or recess is faulty. For a sculpt defect isolate the affected volume before topology changes. For a fit defect inspect the intended mating surfaces in a section and sample affected poses. Mark clearance, insertion, flush contact or intentional separation explicitly. A nearest sample can miss a collision elsewhere. Keep a before view and a second oblique view and change the smallest responsible part.

For a tracked chassis or mixed vehicle continue with [vehicles](vehicles.md). On a stationary product, a moving panel alone does not justify the vehicle workflow.
