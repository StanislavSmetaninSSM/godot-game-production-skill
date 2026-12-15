extends SceneTree
## Invoked by godot_probe.py on a trusted project. No project files are rewritten.

var destination: String
var stage: String
var events: Array = []


func _initialize() -> void:
    var args := OS.get_cmdline_user_args()
    if args.size() != 2 or args[0] not in ["resources", "runtime"]:
        quit(2)
        return
    stage = args[0]
    destination = args[1]
    if _errors_disabled():
        _finish({"failure": "Godot error output disabled"})
        return
    if stage == "resources":
        _scan.call_deferred()
    else:
        _observe.call_deferred()


func _errors_disabled() -> bool:
    return not Engine.print_error_messages or ProjectSettings.get_setting_with_override("application/run/disable_stderr")


func _finish(data: Dictionary) -> void:
    if _errors_disabled():
        data["failure"] = "Godot error output disabled"
    var file := FileAccess.open(destination.path_join(stage + ".json"), FileAccess.WRITE)
    if not file:
        quit(2)
        return
    file.store_string(JSON.stringify(data, "", true, true))
    file.close()
    quit(2 if data.has("failure") else 0)


func _scan() -> void:
    var todo := ["res://"]
    var report := {"checked": 0, "missing": [], "relocations": [], "unresolved_uids": []}
    while not todo.is_empty():
        var path: String = todo.pop_back()
        var folder := DirAccess.open(path)
        if not folder:
            report.missing.append(path)
            continue
        if path != "res://" and folder.file_exists(".gdignore"):
            continue
        for sub in folder.get_directories():
            if folder.is_link(sub):
                report.missing.append("Unscanned link " + path.path_join(sub))
            elif not sub.begins_with("."):
                todo.append(path.path_join(sub))
        for item in folder.get_files():
            if item.get_extension().to_lower() not in ["gd", "tscn", "scn", "tres", "res"]:
                continue
            var resource := path.path_join(item)
            report.checked += 1
            if folder.is_link(item):
                report.missing.append("Unscanned link " + resource)
                continue
            for dep in ResourceLoader.get_dependencies(resource):
                var fields := dep.split("::")
                var stored: String = fields[0]
                var target := stored
                if stored.begins_with("uid://"):
                    var uid := ResourceUID.text_to_id(stored)
                    var fallback: String = fields[2] if fields.size() > 2 else ""
                    if ResourceUID.has_id(uid):
                        target = ResourceUID.get_id_path(uid)
                        if fallback != "" and fallback != target:
                            report.relocations.append({"source":resource,"uid":stored,"stored":fallback,"resolved":target})
                    else:
                        report.unresolved_uids.append({"source":resource,"uid":stored,"stored":fallback})
                        target = fallback
                if target.is_empty() or not ResourceLoader.exists(target):
                    report.missing.append({"source":resource,"dependency":dep,"resolved":target})
            var loaded := ResourceLoader.load(resource)
            if not loaded or (loaded is GDScript and not loaded.can_instantiate() and not loaded.is_abstract()):
                report.missing.append(resource)
    _finish(report)


func _input_action(action: String, down: bool, strength: float) -> void:
    var event := InputEventAction.new()
    event.action = action
    event.pressed = down
    event.strength = strength if down else 0.0
    Input.parse_input_event(event)
    Input.flush_buffered_events()


func _observe() -> void:
    var plan: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(destination.path_join("plan.json")))
    var scene := load(plan.scene) as PackedScene
    if not scene:
        _finish({"failure": "Scene unavailable"})
        return
    if change_scene_to_packed(scene) != OK:
        _finish({"failure": "Scene creation failed"})
        return
    await scene_changed
    var actor := current_scene
    var count := int(plan.ticks)
    var actions := {}
    var checks := {}
    for table in [plan.inputs, plan.checks]:
        var schedule := actions if is_same(table, plan.inputs) else checks
        for i in table.size():
            var row: Dictionary = table[i]
            if row.has("action") and not InputMap.has_action(row.action):
                _finish({"failure": "Unknown action " + str(row.action)})
                return
            var tick := int(row.tick)
            if not schedule.has(tick):
                schedule[tick] = []
            schedule[tick].append(i)
    var pending := []
    var first_frame := Engine.get_physics_frames()
    for tick in range(count + 1):
        if Engine.get_physics_frames() != first_frame + tick:
            _finish({"failure": "Unexpected physics frame count"})
            return
        if _errors_disabled():
            _finish({"failure": "Godot error output disabled"})
            return
        if not is_instance_valid(actor) or not actor.is_inside_tree():
            _finish({"failure":"Scene exited during test"})
            return
        # Observe the preceding step before changing the input state for the next one.
        if tick > 0:
            for i in checks.get(tick - 1, []):
                var check: Dictionary = plan.checks[i]
                var value: Variant
                if check.has("action"):
                    value = Input.is_action_pressed(check.action)
                else:
                    var target := actor.get_node_or_null(NodePath(check.node))
                    if target and target != actor and not actor.is_ancestor_of(target):
                        _finish({"failure":"Check escaped scene"})
                        return
                    if check.has("exists"):
                        value = target != null
                    elif target:
                        value = target.get_indexed(NodePath(check.property))
                if typeof(value) not in [TYPE_BOOL, TYPE_STRING, TYPE_INT, TYPE_FLOAT] or (typeof(value) == TYPE_FLOAT and not is_finite(value)):
                    _finish({"failure":"Missing or unsupported value for check %d" % i})
                    return
                events.append([tick - 1, "check", i, value])
        for i in pending:
            _input_action(plan.inputs[i].action, false, 0.0)
            events.append([tick, "up", i])
        pending.clear()
        if tick == count:
            break
        for i in actions.get(tick, []):
            var step: Dictionary = plan.inputs[i]
            _input_action(step.action, step.event != "release", step.get("strength", 1.0))
            events.append([tick, step.event, i])
            if step.event == "tap":
                pending.append(i)
        # Godot timestamps new action edges for the next physics step.
        # A physics timer expires after node callbacks, unlike the physics_frame signal.
        await create_timer(0.0, true, true, true).timeout
    # Stop scene callbacks before returning control to the main loop.
    if is_instance_valid(actor):
        actor.free()
    # Give a pending final-step quit its own exit code before declaring success.
    await physics_frame
    _finish({"ticks":count,"events":events})
