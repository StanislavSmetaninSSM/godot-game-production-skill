extends Node3D


func fail(reason: String) -> void:
    push_error(reason)
    get_tree().quit(1)


func ready_view() -> void:
    get_viewport().msaa_3d = Viewport.MSAA_4X
    var camera := Camera3D.new()
    camera.projection = Camera3D.PROJECTION_ORTHOGONAL
    camera.size = 3.75
    add_child(camera)
    camera.position = Vector3(2.3, 2.75, 7.4)
    camera.look_at(Vector3(0.19, 1.42, 0))
    camera.current = true
    var env := Environment.new()
    env.background_mode = Environment.BG_COLOR
    env.background_color = Color("19394a")
    env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    env.ambient_light_color = Color("e1f1ff")
    env.ambient_light_energy = 0.43
    camera.environment = env
    var sun := DirectionalLight3D.new()
    add_child(sun)
    sun.rotation_degrees = Vector3(-40, -28, 0)
    sun.light_color = Color("ffefd9")
    sun.light_energy = 0.72
    sun.shadow_enabled = true
    var base := MeshInstance3D.new()
    var cylinder := CylinderMesh.new()
    cylinder.top_radius = 1.53
    cylinder.bottom_radius = 1.48
    cylinder.height = 0.15
    base.mesh = cylinder
    var surface := StandardMaterial3D.new()
    surface.albedo_color = Color("478a87")
    base.material_override = surface
    base.position.y = -0.075
    add_child(base)


func _ready() -> void:
    var packed := load("res://courier.glb") as PackedScene
    if not packed:
        fail("Cannot load GLB")
        return
    var fox := packed.instantiate()
    var second := packed.instantiate() as Node3D
    add_child(fox)
    add_child(second)
    second.position.x = -9.0
    var players := fox.find_children("*", "AnimationPlayer", true, false)
    if players.size() != 1:
        fail("Missing animation player")
        return
    var player := players[0] as AnimationPlayer
    var tail := fox.find_child("Tail", true, false) as Node3D
    var other := second.find_child("Tail", true, false) as Node3D
    if not tail or not other or not player.has_animation("Swish"):
        fail("Missing clip or part")
        return
    var initial := tail.transform
    var baseline := other.transform
    player.play("Swish")
    player.advance(0.5)
    player.pause()
    if initial.is_equal_approx(tail.transform) or not baseline.is_equal_approx(other.transform):
        fail("Clip failed or affected shared instance")
        return
    if "capture" in OS.get_cmdline_user_args():
        ready_view()
        await RenderingServer.frame_post_draw
        await RenderingServer.frame_post_draw
        var image := get_viewport().get_texture().get_image()
        if not image or image.save_png(ProjectSettings.globalize_path("res://").path_join("../godot.png")) != OK:
            fail("Missing capture")
            return
    print("LOCAL_3D_PLAYBACK_OK")
    get_tree().quit()
