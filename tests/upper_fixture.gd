extends SceneTree

func _initialize():
    demo.call_deferred()

func clip(x,y):
    var a=Animation.new()
    a.loop_mode=Animation.LOOP_LINEAR
    for p in [^"Foot",^"Arm"]:
        var i=a.add_track(Animation.TYPE_POSITION_3D)
        a.track_set_path(i,p)
        for t in [0.,1.]:
            a.position_track_insert_key(i,t,Vector3(x if i==0 else y,0,0))
    return a

func demo():
    var rig=Node3D.new()
    root.add_child(rig)
    for id in ["Foot","Arm"]:
        var part=Node3D.new()
        part.name=id
        rig.add_child(part)
    var player=AnimationPlayer.new()
    rig.add_child(player)
    var library=AnimationLibrary.new()
    library.add_animation("Stride",clip(.75,0.))
    library.add_animation("Guard",clip(-3.,1.))
    player.add_animation_library("",library)
    var driver=load("res://upper_layer.gd") if FileAccess.file_exists("res://upper_layer.gd") else null
    for filtered in [false,true]:
        if filtered and driver==null:
            print("MISSING_UPPER_DRIVER")
            quit(1)
            return
        var graph=AnimationNodeBlendTree.new()
        var mixer=driver.filtered([^"Arm"]) if filtered else AnimationNodeBlend2.new()
        graph.add_node("Action",mixer)
        for i in 2:
            var sample=AnimationNodeAnimation.new()
            sample.animation=["Stride","Guard"][i]
            graph.add_node(sample.animation,sample)
            graph.connect_node("Action",i,sample.animation)
        graph.connect_node("output",0,"Action")
        var tree=AnimationTree.new()
        rig.add_child(tree)
        tree.anim_player=tree.get_path_to(player)
        tree.tree_root=graph
        tree.callback_mode_process=AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
        tree.active=true
        for w in [0.,.5,1.]:
            tree.set("parameters/Action/blend_amount",w)
            tree.advance(1./60)
            assert(is_equal_approx(rig.get_node("Arm").position.x,w))
            if filtered:assert(is_equal_approx(rig.get_node("Foot").position.x,.75))
        if not filtered:
            assert(rig.get_node("Foot").position.x==-3.)
            print("UNFILTERED_REPRODUCED")
        tree.active=false
        tree.free()
    for paths in [[],[^""],[^"Arm",^"Arm"],["not a NodePath"],[^"/root/Part"]]:
        assert(driver.filtered(paths)==null)
    var action=driver.new()
    assert(not action.step(0,true).ok)
    assert(not action.setup(0,12,5))
    assert(not action.setup(12,12,0))
    for release in [9,10,11,31]:
        assert(action.setup(12,12,10))
        var events=[]
        var last=0.
        for k in 60:
            var held=k>=1 and k<release or k>=release+2
            assert(not action.step(k+1,held).ok)
            var sample=action.step(k,held)
            assert(sample.ok and absf(last-sample.weight)<=.1251)
            if sample.event:events.append(k)
            if k==release:assert(sample.age==0 and sample.weight<last)
            last=sample.weight
            assert(not action.step(k,held).ok)
        assert(events==([10,release+11] if release>10 else [release+11]))
    print("UPPER_CHECKS_OK")
    quit()
