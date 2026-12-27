extends RefCounted
## Optional one-shot placement for standalone 60 Hz demos. Call before warm-up.
## The returned origin locates the outer frame. Screen indices are Godot indices.

static func choose(areas: Array, rates: Array, primary: int, outer: Vector2i, requested: int = -1) -> Dictionary:
    if outer.x <= 0 or outer.y <= 0 or areas.size() != rates.size() or requested < -1:
        return {}
    var choice := {}
    var best := -1
    for i in areas.size():
        if requested >= 0 and requested != i:
            continue
        var area: Rect2i = areas[i]
        if area.size.x < outer.x or area.size.y < outer.y:
            continue
        # Prefer a matching 60 Hz display, then a spare matching display.
        # If no display matches, prefer the primary when it fits.
        var matched := absf(float(rates[i]) - 60.0) <= 0.5
        var rank := (3 if i != primary else 2) if matched else (1 if i == primary else 0)
        if rank > best:
            best = rank
            choice = {"screen":i, "origin":area.position + (area.size - outer) / 2}
    return choice


static func place(window: Window, requested: int = -1) -> Dictionary:
    if not is_instance_valid(window) or window.is_embedded() or window.mode != Window.MODE_WINDOWED:
        return {}
    if DisplayServer.get_name() == "headless":
        return {}
    var areas := []
    var rates := []
    for i in DisplayServer.get_screen_count():
        areas.append(DisplayServer.screen_get_usable_rect(i))
        rates.append(DisplayServer.screen_get_refresh_rate(i))
    var id := window.get_window_id()
    var outer := DisplayServer.window_get_size_with_decorations(id)
    var decision := choose(areas, rates, DisplayServer.get_primary_screen(), outer, requested)
    if decision.is_empty():
        return {}
    # Godot positions the client area. Account for the title bar and borders.
    var offset := window.position - DisplayServer.window_get_position_with_decorations(id)
    var target: Vector2i = decision.origin + offset
    window.position = target
    decision["requested_client"] = target
    decision["outer_size"] = outer
    decision["areas"] = areas
    decision["rates"] = rates
    return decision
