extends RefCounted
## Horizontal runs on a square grid. One atlas row per compatible material.
## Column bits: 1 = left neighbour, 2 = right neighbour. Base tiles only.

static func _row(layer: TileMapLayer, source: int, edits: Dictionary, cell: Vector2i) -> int:
    if edits.has(cell):
        return edits[cell]
    if layer.get_cell_source_id(cell) != source:
        return -1
    return layer.get_cell_atlas_coords(cell).y


## Set Vector2i cells to integer row indices (-1 erases). Validate the affected
## neighbourhood before writing. Physics is observable after the layer flush.
static func apply(layer: TileMapLayer, source: int, edits: Dictionary) -> bool:
    if layer == null or layer.tile_set == null or source < 0 or not layer.tile_set.has_source(source):
        return false
    var atlas := layer.tile_set.get_source(source) as TileSetAtlasSource
    if atlas == null or layer.tile_set.tile_shape != TileSet.TILE_SHAPE_SQUARE:
        return false
    var dirty := {}
    for p in edits:
        if typeof(p) != TYPE_VECTOR2I or typeof(edits[p]) != TYPE_INT or edits[p] < -1:
            return false
        if layer.get_cell_source_id(p) not in [-1, source]:
            return false
        for offset in [Vector2i.LEFT, Vector2i.ZERO, Vector2i.RIGHT]:
            dirty[p + offset] = true
    var patch := {}
    for p in dirty:
        if layer.get_cell_source_id(p) == source and layer.get_cell_alternative_tile(p) != 0:
            return false
        var row := _row(layer, source, edits, p)
        if row < 0:
            if edits.has(p):
                patch[p] = Vector2i(-1, -1)
            continue
        var mask := int(_row(layer, source, edits, p + Vector2i.LEFT) == row)
        mask += 2 * int(_row(layer, source, edits, p + Vector2i.RIGHT) == row)
        var coord := Vector2i(mask, row)
        if coord.y != row or not atlas.has_tile(coord):
            return false
        patch[p] = coord
    for p in patch:
        if patch[p].y < 0:
            layer.erase_cell(p)
        elif layer.get_cell_atlas_coords(p) != patch[p]:
            layer.set_cell(p, source, patch[p])
    return true
