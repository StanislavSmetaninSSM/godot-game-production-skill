extends RefCounted
## One instance per take. Call once from frame_post_draw, on the main thread.
## Capture the stamp at callback entry, before this query. Never wait here.
var rows: Array = []
var first_mismatch := -1

func observe(stamp_us: int, draw: int, physics: int, character_us: int,
        world_us: int, effects_us: int, objects: int, effects: int) -> void:
    if (draw != rows.size() or physics != draw) and first_mismatch < 0:
        first_mismatch = rows.size()
    rows.append([stamp_us, draw, physics, character_us, world_us, effects_us,
        RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
        RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME),
        RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED),
        objects, effects])
