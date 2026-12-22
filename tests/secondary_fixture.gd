extends SceneTree

const DT := 1.0/60

func guide(y: float, scale_factor: float) -> PackedVector3Array:
    var result := PackedVector3Array()
    for i in 7:
        result.append(Vector3(i*.13,y,0)*scale_factor)
    return result

func _initialize():
    var end := guide(.25,1.0)
    var rigid := end[-1].distance_to(guide(.25,1.0)[-1])
    print("RIGID_RESIDUAL ",rigid)
    assert(ResourceLoader.exists("res://secondary_chain.gd"), "Rigid attachment loses follow-through")
    var chain = load("res://secondary_chain.gd").new()
    for scale_factor in [1.0,120.0]:
        var initial := guide(0,scale_factor)
        assert(chain.reset(initial))
        var late := Vector3.ZERO
        var before := Vector3.ZERO
        for k in range(160):
            var target := guide(minf(.25,k*.0125),scale_factor)
            var saved := target.duplicate()
            assert(chain.step(target,DT,Vector3.ZERO))
            assert(saved==target and chain.points[0]==target[0])
            for i in range(1,7):
                var segment: Vector3 = chain.points[i]-chain.points[i-1]
                assert(absf(segment.length()-.13*scale_factor)<.00001*scale_factor)
                assert(segment.angle_to(Vector3.RIGHT)<=chain.cone+.0001)
                assert(chain.points[i].z==0)
            if k==20: before=chain.points[-1]
            if k==24: late=chain.points[-1]
        print("RESIDUAL ",before.distance_to(late)/scale_factor)
        assert(before.distance_to(late)>.002*scale_factor)
        assert(chain.points[-1].distance_to(initial[-1]+Vector3.UP*.25*scale_factor)<.001*scale_factor)
        assert(chain.reset(initial))
        for k in 50:
            assert(chain.step(initial,DT,Vector3.BACK*18*scale_factor))
        assert(chain.points[-1].z>.01*scale_factor)
        var snapshot: PackedVector3Array = chain.points.duplicate()
        assert(not chain.step(initial,DT,Vector3.ZERO,func(_a,_b,_i):return false))
        assert(chain.points==snapshot and not chain.reason.is_empty())
        var teleported := guide(200,scale_factor)
        assert(chain.reset(teleported) and chain.step(teleported,DT))
        assert(chain.points==teleported)
        assert(not chain.step(teleported,0.0))
        assert(not chain.step(teleported,.2))
        assert(not chain.step(teleported,DT,Vector3(NAN,0,0)))
        assert(not chain.step(PackedVector3Array(),DT))
        var wrong := initial.duplicate()
        wrong[1]*=3
        assert(not chain.step(wrong,DT))
        assert(not chain.reset(PackedVector3Array([Vector3.ZERO,Vector3.ZERO])))
        assert(not chain.step(initial,DT))
        assert(chain.reset(initial))
        chain.cone=0.21
        assert(chain.step(initial,DT,Vector3.UP*20000*scale_factor))
        assert((chain.points[1]-chain.points[0]).angle_to(Vector3.RIGHT)<.2101)
        chain.cone=.9
    print("SECONDARY_OK")
    quit()
