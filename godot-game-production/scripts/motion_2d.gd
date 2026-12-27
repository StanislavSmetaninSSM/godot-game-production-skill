## Offline Godot 4.7 fixture utilities. Use a dedicated, live, transparent viewport.
## See references/2d-smooth-motion.md for the sampling contract and limits.
extends RefCounted

const HZ := 60
const MAX_PIXELS := 33554432


## pose.call(index, time_seconds) must synchronously set the pose and return true.
## The caller owns the viewport and any subsequent saving or atlas packing.
static func bake(view: SubViewport, pose: Callable, clip: StringName, count: int) -> SpriteFrames:
    if (not is_instance_valid(view) or not view.is_inside_tree() or clip.is_empty()
            or not pose.is_valid() or not view.transparent_bg or count <= 0
            or view.render_target_update_mode != SubViewport.UPDATE_ALWAYS
            or view.render_target_clear_mode != SubViewport.CLEAR_MODE_ALWAYS):
        return null
    var size := view.size
    if size.x < 2 or size.y < 2 or count > MAX_PIXELS / size.x / size.y:
        return null
    var frames := SpriteFrames.new()
    frames.remove_animation(&"default")
    frames.add_animation(clip)
    frames.set_animation_speed(clip, HZ)
    frames.set_animation_loop(clip, true)
    for i in count:
        if not pose.is_valid() or pose.call(i, i / float(HZ)) != true:
            return null
        await RenderingServer.frame_post_draw
        if not is_instance_valid(view) or not view.is_inside_tree() or view.size != size:
            return null
        var image := view.get_texture().get_image()
        if image == null or image.is_empty() or image.get_used_rect().has_area() == false:
            return null
        frames.add_frame(clip, ImageTexture.create_from_image(image))
    return frames


## Sample an unmodified RGBA sprite texture in a controlled capture, after draw.
## Pass the actual controller tick and elapsed simulation microseconds.
static func sample(sprite: AnimatedSprite2D, tick: int, us: int) -> Dictionary:
    if not is_instance_valid(sprite) or not sprite.is_visible_in_tree():
        return {}
    var library := sprite.sprite_frames
    var clip := sprite.animation
    if not library or not library.has_animation(clip) or sprite.frame >= library.get_frame_count(clip):
        return {}
    var texture := library.get_frame_texture(clip, sprite.frame)
    if not texture:
        return {}
    var image := texture.get_image()
    if not image or image.is_empty():
        return {}
    if image.is_compressed() and image.decompress() != OK:
        return {}
    image.convert(Image.FORMAT_RGBA8)
    if not image.get_used_rect().has_area():
        return {}
    # Ignore RGB differences under zero alpha and ignore mipmaps.
    var size := image.get_size()
    var visible := Image.create_empty(size.x, size.y, false, Image.FORMAT_RGBA8)
    visible.fill(Color.TRANSPARENT)
    visible.blend_rect(image, Rect2i(Vector2i.ZERO, size), Vector2i.ZERO)
    var hash_ctx := HashingContext.new()
    hash_ctx.start(HashingContext.HASH_SHA256)
    hash_ctx.update(visible.get_data())
    return {"tick": tick, "us": us, "clip": String(clip), "slot": sprite.frame,
        "id": hash_ctx.finish().hex_encode(), "size": "%dx%d" % [size.x, size.y]}


## Strict constant-speed loops only. Start on slot zero, tick zero, elapsed zero.
## A pass covers texture cadence, never the artistic quality or display throughput.
static func check(rows: Array, clip: String, count: int, cycles: int) -> Dictionary:
    var errors: Array[String] = []
    var ids := {}
    var holds := 0
    var first: Array = []
    var previous := ""
    var size := ""
    var digest_format := RegEx.create_from_string("\\A[0-9a-f]{64}\\z")
    var cell_format := RegEx.create_from_string("\\A[1-9][0-9]*x[1-9][0-9]*\\z")
    if (count < 2 or cycles < 2 or clip.is_empty() or count > rows.size()
            or cycles > rows.size() or rows.size() != count * cycles):
        errors.append("expected at least two complete loops of the declared length")
    else:
        for i in rows.size():
            var row = rows[i]
            if (not row is Dictionary or not row.has_all(["tick","us","clip","slot","id","size"])
                    or not row.tick is int or not row.us is int or not row.slot is int
                    or not row.clip is String or not row.id is String or not row.size is String
                    or not digest_format.search(row.id) or not cell_format.search(row.size)):
                errors.append("missing or malformed observation at tick %d" % i)
                break
            if i == 0:
                size = row.size
            if (row.tick != i or row.us != roundi(i * 1000000.0 / HZ)
                    or row.clip != clip or row.slot != i % count or row.size != size):
                if errors.is_empty():
                    errors.append("unexpected time, clip, slot or cell at tick %d" % i)
            if row.id == previous:
                holds += 1
            previous = row.id
            ids[row.id] = true
            if i < count:
                first.append(row.id)
            elif row.id != first[i % count]:
                errors.append("loop content changed at tick %d" % i)
                break
    if holds or ids.size() != count:
        errors.append("unexpected holds or distinct texture count")
    return {"ok": errors.is_empty(), "errors": errors, "samples": rows.size(),
        "unique": ids.size(), "holds": holds}
