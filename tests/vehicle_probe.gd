extends SceneTree

const Drive=preload("res://vehicle_motion.gd")

func _init():
    var zero=Vector3.ZERO
    for rate in [-.5,.5]:
        for z in [-1.,1.]:
            var v=Drive.speed_at(Vector3(3.,0.,0.),Vector3.UP*rate,Vector3(0,0,z),Vector3.RIGHT,zero)
            assert(is_equal_approx(v,3.+rate*z))
            var steer=Drive.steer(2.,z,rate*.5)
            assert(is_equal_approx(tan(steer),rate/(1.+rate*.5*z)))
            assert(is_equal_approx(Drive.speed_at(zero,Vector3.UP*rate,Vector3(0,0,z),Vector3.RIGHT,zero),rate*z))
    assert(Drive.speed_at(zero,zero,zero,Vector3.RIGHT,Vector3(2,0,0))==-2.)
    var wheel=Drive.Roller.new(15.)
    var dt=1./60.
    var thrust=wheel.advance(dt,0.,600.,0.,100.)
    assert(is_equal_approx(thrust,100.) and wheel.rim>0.)
    assert(is_equal_approx(wheel.distance,wheel.rim*dt))
    assert(wheel.advance(dt,0.,600.,0.,0.)==0.)
    assert(wheel.rim>1.)
    for j in 15:
        wheel.advance(dt,0.,0.,2500.,0.)
    assert(wheel.rim==0.)
    wheel.reset()
    for j in 120:
        wheel.advance(dt,-3.,0.,0.,4000.)
    assert(absf(wheel.rim+3.)<.001 and wheel.distance < -5.8)
    var s=wheel.distance
    assert(wheel.advance(0.,3.,0.,0.,1.)==0. and wheel.distance==s)
    assert(wheel.advance(dt,NAN,0.,0.,1.)==0. and wheel.distance==s)
    assert(wheel.advance(dt,0.,10.,-1.,1.)==0. and wheel.distance==s)
    assert(Drive.Roller.new(0.).advance(dt,0.,80.,0.,100.)==0.)
    wheel.reset()
    for j in 120:
        var f=wheel.advance(dt,0.,-200.,0.,5000.)
        assert(f<=0.)
    assert(wheel.rim<0. and wheel.distance<0.)
    print("VEHICLE PASS")
    quit()
