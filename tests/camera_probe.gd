extends SceneTree
const Route=preload("res://camera_route.gd")
var frames=0
var errors=0

func check(ok, label):
    if not ok:
        printerr("FAILED ",label)
        errors+=1

func block(center,size,layer):
    var b=StaticBody3D.new()
    b.position=center
    b.collision_layer=layer
    var c=CollisionShape3D.new()
    c.shape=BoxShape3D.new()
    c.shape.size=size
    b.add_child(c)
    root.add_child(b)

func _initialize():
    block(Vector3(0,2,5),Vector3(.8,5,.3),2)
    # A slim post missed by the central ray.
    block(Vector3(8.15,2,4),Vector3(.08,5,.6),2)
    block(Vector3(12,1,0),Vector3.ONE,2)
    block(Vector3(16,3.7,5.9),Vector3(4,1.8,.6),2)
    block(Vector3(20,1,0),Vector3.ONE,4)

func _physics_process(_dt):
    frames+=1
    if frames<2:return false
    var space=root.world_3d.direct_space_state
    var rig=Route.new(2,6.5,3.0,.23)
    var pivot=Vector3(0,1.3,0)
    check(rig.limit(space,pivot,Vector3.BACK)<4.8,"wall")
    check(rig.limit(space,pivot+Vector3.RIGHT*8,Vector3.BACK)<4.0,"width")
    check(rig.limit(space,pivot+Vector3.RIGHT*12,Vector3.BACK)==0,"overlap")
    check(rig.limit(space,pivot+Vector3.RIGHT*20,Vector3.BACK)==6.5,"mask")
    check(not rig.clear_path(space,Vector3(-1,1,5),Vector3(1,1,5)),"between frames")
    var views=[]
    for i in 151:
        var x=(i-75)*.05
        views.append({"pivot":Vector3(x,1.3,0),"yaw":0.})
    var take=rig.plan(space,views,20)
    check(take.ok,"pass")
    if take.ok:
        var rows=take.shots
        check(rows[75].length<5 and rows[75].length>4,"contact")
        check(rows[0].length==6.5 and rows[150].length==6.5,"recovery")
        for i in range(1,151):
            check(absf(rows[i].length-rows[i-1].length)<.11,"speed")
    var arch=rig.plan(space,[{"pivot":Vector3(16,1.3,0),"yaw":0.}],2)
    check(arch.ok and arch.shots[0].pitch<rig.pitch,"duck")
    check(not rig.plan(space,[],4).ok,"empty")
    check(not rig.plan(space,[{"pivot":Vector3(12,1,0),"yaw":0.}],4).ok,"blocked pivot")
    var turn=[]
    for i in 21:
        turn.append({"pivot":Vector3(24,1,0),"yaw":wrapf(deg_to_rad(170+i),-PI,PI)})
    var arc=rig.plan(space,turn,4)
    check(arc.ok and absf(arc.shots[10].yaw-PI)<.01,"wrap")
    check(not Route.new(2,6.5,3.0,0.).plan(space,turn,4).ok,"zero radius")
    check(not rig.plan(space,[{"pivot":Vector3.ZERO,"yaw":NAN}],4).ok,"non-finite angle")
    check(not rig.plan(space,[{"yaw":0.}],4).ok,"missing pivot")
    check(not Route.new(0,6.5,3.,.2).plan(space,turn,4).ok,"empty mask")
    var jump=[{"pivot":Vector3(-1,1,5),"yaw":0.},{"pivot":Vector3(1,1,5),"yaw":0.}]
    var cross=Route.new(2,1.,.5,.1)
    for row in jump:row.pivot.z=4.05
    check(not cross.plan(space,jump,1).ok,"skip through wall")
    if not errors:print("CAMERA PASS")
    quit(1 if errors else 0)
    return false
