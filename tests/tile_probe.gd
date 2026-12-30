extends SceneTree

func _initialize():
    var tiles := TileSet.new()
    tiles.tile_size = Vector2i(24, 24)
    var atlas := TileSetAtlasSource.new()
    atlas.texture_region_size = tiles.tile_size
    atlas.texture = ImageTexture.create_from_image(Image.create(96, 72, false, Image.FORMAT_RGBA8))
    tiles.add_source(atlas, 9)
    for row in 3:
        for mask in 4:
            if row < 2 or mask == 0:
                atlas.create_tile(Vector2i(mask, row))
    var strip := TileMapLayer.new()
    strip.tile_set = tiles
    root.add_child(strip)
    var c := Vector2i(-3, -6)
    var a := c + Vector2i.LEFT
    var b := c + Vector2i.RIGHT
    var far := b + Vector2i.RIGHT
    for p in [c, a, b, far]:
        strip.set_cell(p, 9, Vector2i(3, 0))
    strip.erase_cell(c)
    assert(strip.get_cell_atlas_coords(a).x == 3)
    print("BASELINE stale mask after erase ", strip.get_cell_atlas_coords(a))
    var helper = load("res://tile_strip.gd")
    assert(helper != null)
    strip.clear()
    assert(helper.apply(strip, 9, {far:0, a:0, b:0, c:0}))
    assert(strip.get_cell_atlas_coords(a) == Vector2i(2,0))
    assert(strip.get_cell_atlas_coords(c) == Vector2i(3,0))
    assert(strip.get_cell_atlas_coords(far) == Vector2i(1,0))
    assert(helper.apply(strip, 9, {c:-1}))
    assert(strip.get_cell_source_id(c) == -1)
    assert(strip.get_cell_atlas_coords(a) == Vector2i(0,0))
    assert(strip.get_cell_atlas_coords(b) == Vector2i(2,0))
    assert(helper.apply(strip, 9, {c:1, b:1}))
    assert(strip.get_cell_atlas_coords(c) == Vector2i(2,1))
    assert(strip.get_cell_atlas_coords(b) == Vector2i(1,1))
    assert(strip.get_cell_atlas_coords(far) == Vector2i(0,0))
    assert(not helper.apply(strip, 9, {a:-1, c:2, b:2}))
    assert(not helper.apply(strip, 9, {c:-2}))
    assert(not helper.apply(strip, 9, {c:1.5}))
    assert(not helper.apply(strip, 2, {c:1}))
    assert(strip.get_cell_atlas_coords(a) == Vector2i(0,0))
    assert(strip.get_cell_atlas_coords(c) == Vector2i(2,1))
    print("TILE PASS")
    quit()
