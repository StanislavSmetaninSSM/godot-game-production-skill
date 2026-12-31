extends SceneTree
const View = preload("res://height_view.gd")
var failed := false

func expect(test: bool, label: String):
    if not test:
        failed = true
        printerr(label)

func _initialize():
    run.call_deferred()

func box(pos: Vector3, size: Vector3, layer: int):
    var body := StaticBody3D.new()
    var shape := CollisionShape3D.new()
    shape.shape = BoxShape3D.new()
    shape.shape.size = size
    body.position = pos
    body.collision_layer = layer
    body.add_child(shape)
    root.add_child(body)
    return body

func run():
    var lower = box(Vector3(0,-.25,0), Vector3(12,.5,9), 1)
    var upper = box(Vector3(0,2.25,0), Vector3(5,.5,2), 2)
    var post = box(Vector3(0,1,2), Vector3(.6,2,.6), 4)
    var cam := Camera3D.new()
    root.add_child(cam)
    cam.position = Vector3(0,1,7)
    cam.current = true
    await physics_frame
    await physics_frame
    var space = root.world_3d.direct_space_state
    var p = View.floor_at(space, Vector3.ZERO, .15, .15, 3)
    expect(p.get("collider") == lower, "bridge stole low support")
    expect(View.floor_at(space, Vector3(0,2.46,0), .12, .1, 3).get("collider") == upper, "high deck")
    expect(View.floor_at(space, Vector3(3,2.5,0), .1,.1,3).is_empty(), "drop at rim")
    expect(View.floor_at(space, Vector3(0,2.5,0), .1,.1,1).is_empty(), "wrong layer")
    expect(View.floor_at(space, Vector3.ZERO, NAN,.1,3).is_empty(), "bad bounds")
    for projection in [Camera3D.PROJECTION_ORTHOGONAL,Camera3D.PROJECTION_PERSPECTIVE]:
        cam.projection = projection
        var seen = View.sight(space,cam,Vector3(0,1,0),4)
        expect(seen.get("blocker")==post,"post")
        expect(View.sight(space,cam,Vector3(0,1,3),4).get("clear")==true,"near")
        expect(View.sight(space,cam,Vector3(0,1,9),4).is_empty(),"behind")
        expect(View.sight(space,cam,Vector3(99,1,0),4).is_empty(),"offscreen")
    for i in 8:
        var v = Vector3.BACK.rotated(Vector3.UP, i*PI/4)
        expect(View.octant(v,Basis.IDENTITY,-1)==i, "octant")
        expect(View.octant(v,Basis(Vector3.UP,PI/4),(i+4)%8)==(i+7)%8, "rotated")
    expect(View.octant(Vector3.UP,Basis.IDENTITY,5)==5,"idle")
    expect(View.octant(Vector3.BACK.rotated(Vector3.UP,deg_to_rad(23)),Basis.IDENTITY,0)==0,"jitter")
    expect(View.octant(Vector3.BACK.rotated(Vector3.UP,deg_to_rad(28)),Basis.IDENTITY,0)==1,"switch")
    expect(View.octant(Vector3.BACK,Basis(Vector3.RIGHT,PI/2),1)==-1,"ambiguous")
    if not failed:print("HEIGHT PASS")
    quit(1 if failed else 0)
