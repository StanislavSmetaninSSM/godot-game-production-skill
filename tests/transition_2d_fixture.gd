extends SceneTree
const Motion=preload("res://transition_2d.gd")

func _initialize():
    var m=Motion.new()
    assert(not m.setup(0,120,300))
    assert(not m.setup(180,300,120))
    assert(m.setup(180,120,300))
    var r=m.step(0,1,true,2,0,false,false)
    assert(r.ok and r.state=="walk" and is_equal_approx(r.phase,2./180))
    assert(not m.step(0,1,true,2,0,false,false).ok)
    assert(not m.step(2,1,true,2,0,false,false).ok)
    assert(not m.step(1,1,true,NAN,0,false,false).ok)
    r=m.step(1,1,true,5,0,false,false)
    assert(r.state=="run" and is_equal_approx(r.phase,7./180))
    r=m.step(2,0,true,3,0,false,false)
    assert(r.state=="brake" and r.sprint<1)
    r=m.step(3,-1,true,2,0,false,false)
    assert(r.state=="turn" and r.facing<1.0 and r.facing>0)
    var saved=r.phase
    r=m.step(4,-1,false,-1,-420,true,false)
    assert(r.state=="launch" and r.phase==saved and r.air>0)
    assert(not m.step(5,-1,false,-2,-300,true,false).ok)
    r=m.step(5,-1,false,-2,-98,false,true)
    assert(r.state=="cut" and r.phase==saved)
    assert(not m.step(6,-1,false,-2,-60,false,true).ok)
    assert(m.step(6,-1,false,-2,45,false,false).state=="fall")
    r=m.step(7,1,true,1,0,false,false)
    assert(r.state=="land" and r.land and r.phase==saved)
    assert(not m.step(8,1,true,2,0,false,false).land)
    assert(m.setup(180,120,300,-1,true,0.001))
    r=m.step(0,-1,true,-2,0,false,false)
    assert(r.phase>0.98 and r.phase<1 and r.facing==-1)
    assert(m.step(1,1,false,1,20,false,false).state=="fall")
    assert(m.step(2,1,true,0,0,false,false).land)
    assert(m.setup(180,180,450))
    for j in 17:
        var distances=[0,.5,1,1.5,2,1.5,1,.5,0,0,-.5,-1,-1.5,-2,-1.5,-1,-.5]
        r=m.step(j,signf(distances[j]),true,distances[j],0,false,false)
        assert(r.phase>=0 and r.phase<1, "phase escaped [0,1) on reversing to origin")
    assert(m.setup(180,180,450,1,true,-1e-18))
    assert(m.step(0,0,true,0,0,false,false).phase==0)
    # A fresh jump may interrupt any point of the landing compression.
    for delay in range(1,14):
        assert(m.setup(180,180,420))
        assert(m.step(0,0,false,0,-740,true,false).ok)
        assert(m.step(1,0,false,0,680,false,false).ok)
        assert(m.step(2,0,true,0,0,false,false).land)
        for j in range(1,delay):
            assert(m.step(2+j,0,true,0,0,false,false).ok)
        var previous: float = sin(PI * (delay-1)/12.0)
        for j in 8:
            r=m.step(2+delay+j,0,false,0,-740+30*j,j==0,false)
            assert(r.ok and (j!=0 or r.state=="launch"))
            assert(r.compression <= previous+0.00001 and previous-r.compression < 0.26,
                    "landing interrupted at %d" % delay)
            previous=r.compression
        assert(is_zero_approx(previous))
    print("TRANSITIONS_COMPLETE")
    quit()
