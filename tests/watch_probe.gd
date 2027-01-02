extends SceneTree
const Watch=preload("res://watch_state.gd")
const Path=preload("res://watch_path.gd")
var errors=0

func check(ok:bool, label:String):
    if not ok:
        push_error(label)
        errors+=1

func _initialize():
    var home=Vector2(0,3)
    var a=Vector2.ZERO
    var b=Vector2(2,1)
    var w=Watch.new([home,a],2,3,5,.05)
    check(w.advance(0,a,null,null).goal==home,"patrol")
    check(w.advance(1,a,null,b).state=="investigate","sound only")
    check(w.advance(2,a,home,b).goal==home,"vision wins")
    check(not w.advance(2,a,b,null).ok,"duplicate")
    check(not w.advance(3,a,Vector2.INF,null).ok,"invalid sight")
    check(w.advance(3,a,null,b).goal==home,"memory is frozen")
    check(w.advance(4,a,null,null).state=="search","lost")
    check(w.advance(5,a,b,null).state=="chase","reacquire")
    check(w.advance(6,a,null,null).goal==b,"new position")
    check(w.advance(7,a,null,null).state=="search","lost again")
    check(w.advance(8,a,null,b).state=="search","cannot extend")
    check(w.advance(9,a,null,null).state=="search","bounded")
    check(w.advance(10,a,null,null).state=="return","deadline")
    check(w.advance(11,home,null,null).goal==a,"resume")
    check(w.advance(12,a,null,null).goal==home,"loop")
    check(not w.advance(14,a,null,null).ok,"skipped step")
    check(not Watch.new([],2,3,5,.05).advance(0,a,null,null).ok,"empty")
    var silent=Watch.new([home,a],1,2,2,.05)
    for k in 5:
        var e=silent.advance(k,a,null,b if k==0 else null)
        if k==2:check(e.state=="search","sound timeout")
        if k==4:check(e.state=="return","blocked source")
    var arena=Rect2(-4,-4,8,8)
    var obstacle=Rect2(-.2,-1,.4,2)
    var map=Path.new(arena,[obstacle],.5,.03)
    var p=Vector2(-3,0)
    var q=Vector2(3,0)
    var path=map.route(p,q)
    check(path.size()==3 and path[-1]==q,"detour")
    for dest in path:
        check(map.clear(p,dest),"segment clear")
        p=dest
    check(not map.clear(a,q),"inside wall")
    check(not map.clear(q,Vector2(3.6,0)),"boundary")
    check(not map.clear(Vector2(-3,1.49),Vector2(3,1.49)),"grazing")
    check(map.route(q,Vector2.INF).is_empty(),"invalid target")
    var locked=Path.new(arena,[Rect2(-.2,-4,.4,8)],.5,.03)
    check(locked.route(Vector2(-3,0),q).is_empty(),"unreachable")
    check(not Path.new(arena,[obstacle],0.,.03).clear(q,q),"invalid radius")
    if errors==0:print("WATCH PASS")
    quit(errors)
