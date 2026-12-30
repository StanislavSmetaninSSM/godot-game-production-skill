# 2D tile levels in Godot 4

Use after establishing the approved art direction. Keep [gameplay evidence](gameplay-evidence.md) and [Godot checks](godot-checks.md) in force. A test course demonstrates a mechanic. The final game still needs its complete journey.

## Build the same kit into contrasting places

- Pick a grid size in world pixels and mark the playable surface and optical edge. Share a TileSet across rooms. Keep solid ground, jump-through decks and painted details on separate TileMapLayer nodes. Disable collisions on decoration. Check atlas positions and physics layers on the resource actually assigned. Do not let a second collider bridge broken tiles.
- Generate or paint source material to the game's palette. Separate painted detail from the full-width contact band. Keep support heights equal for caps and middles. Preserve the whole band when trimming transparent pixels. Enable atlas texture padding, avoid filtering across unrelated samples, and check at the game's real texture filter, stretch mode and fractional camera positions. Pixel art may need integer presentation or a fixed-resolution viewport.
- Define a collision polygon in tile-centred coordinates for each playable variant. For an unoffset square of side s a flat strip of depth d spans x from -s/2 to s/2 and y from -s/2 to -s/2+d. Set the one-way flag per polygon on jump-through variants only. Test the thinnest lip and fastest descent. Do not toggle the entire actor mask to fake passage.
- Choose joins by topology. In two dimensions author terrain sets, peering bits, corner and void variants. Use set_cells_terrain_connect or set_cells_terrain_path with explicit empty-terrain handling. Check convex/concave corners and removal on the final map. Missing combinations can produce unintended picks. For horizontal decks only, the smaller rule below is sufficient.

## Reusable strip edits

Copy [tile_strip.gd](../scripts/tile_strip.gd) into the project. Reserve one atlas source on an orthogonal square grid for single-cell base tiles, without transforms, alternatives or proxies. Coordinates must fit Godot's map limits. Assign one row to each compatible family. Columns 0, 1, 2 and 3 mean isolated, connected on left only, connected on right only and connected on both sides. An end cap faces the missing neighbour. Different rows never join. Place and edit through the same helper.

```gdscript
const Strip = preload("res://tile_strip.gd")

func repair(deck: TileMapLayer, cell: Vector2i, atlas_id: int, row: int) -> void:
    if not Strip.apply(deck, atlas_id, {cell: row}):
        push_error("Missing tile variant or invalid strip edit")
```

Submit all changes together as Vector2i keys with integer row values. Use -1 to erase. The helper validates the affected atlas entries and then writes the changed cells and their immediate neighbours. It leaves foreign sources alone and rejects overwriting them. It does not inspect art or physics shapes. Never put the edit inside assert in gameplay code. A successful call queues layer changes. Read physics on a subsequent physics tick after the update, with a bounded deadline. Avoid rebuilding a layer every frame.

## Fail visibly

1. Record the unedited atlas, the edited cell, both neighbours and a distant control. Remove a middle tile. After the layer update, require an actual gap at its centre, uninterrupted side support, new visible caps and unchanged controls. Restore it, repeat the queries and cross the repaired seam both ways. Also test a material replacement, a batch and an invalid atlas entry. A stale neighbour after erase_cell is a useful failure case.
2. Run a CharacterBody2D under normal gravity with move_and_slide. Record requested and measured travel, surface owner, contact height and floor state every physics tick. Cross each internal boundary both ways and reject stalls, lifts or snaps. Probe at and just either side of seams. Jump from below without a ceiling hit, clear the lip, land from above on the intended layer, traverse both ways and leave the edge. Include actual failure and recovery where requested.
3. Move a real Camera2D across the longest pan, turn around and sweep supported zoom limits. For each background layer, cover the viewport at minimum zoom plus pan and shake margins. Use overscan for finite paintings or enough repeated spans for a loop. Verify different scroll rates, both edges and layer joins in captured pixels. Test an unmistakable clear colour behind the scene and inspect the uncompressed sequence or an equivalent isolated pass for exposed pixels. A decorative backing can hide a visual hole, so also check the tile band against an isolated background.
4. Preserve before/during/after frames, a timed trace and an unmodified external [window check](../scripts/window_pacing.py) when targeting stable FPS. Reject missing frames, missing events and deliberately broken controls. Fixed-step recording alone cannot certify pacing. Repeat on a different layout or grid size.

Godot class references for [layer updates](https://docs.godotengine.org/en/stable/classes/class_tilemaplayer.html), [atlas padding](https://docs.godotengine.org/en/stable/classes/class_tilesetatlassource.html) and [collision polygons](https://docs.godotengine.org/en/stable/classes/class_tiledata.html).

## Lessons from the bridge and cave

- Pass the lowest ceiling at both headings and the largest zoom. Check the top of the visible silhouette separately from the collider. A lamp can merge with a turning character. A flexible aerial may need to fold before the low deck and spring back after clearing it. Check the rise, apex, return and walk-off as separate events.
- For finite backdrops, derive margins at both pan extremes. Also capture the identical run with only the tile layers over a contrasting clear colour. Check every internal join, use a deliberate gap as a positive control and inspect the actual new caps. Compare contact ownership and actual displacement with the command. At a rounded exit a centre ray can miss while the body still reports floor contact. Record unknown ownership separately. Bound this phase to the outer lip. Check every airborne step for descent and absence of support, then require the correct layer and height from the first landing tick onward. Inject a false landing to prove the test detects it.
- Record the physics index actually displayed for each completed draw. For a one-step-per-draw test require an uninterrupted sequence in addition to the window budget. A steady average can conceal one double step and a final hold. When timing varies, profile redraw work, cache unchanged geometry and consider pacing the final native-size viewport copy. Keep the same scene, sampling quality and measurement point. Retest on the target renderer.
