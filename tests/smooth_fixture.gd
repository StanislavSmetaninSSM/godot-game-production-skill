extends SceneTree
const Motion = preload("res://motion_2d.gd")
var bar: ColorRect

func _initialize():
    test.call_deferred()

func pose(i: int, seconds: float) -> bool:
    assert(is_equal_approx(seconds,i/60.0))
    bar.position = Vector2(i,3)
    return true

func test():
    var screen := SubViewport.new()
    screen.size=Vector2i(80,16)
    screen.transparent_bg=true
    screen.render_target_update_mode=SubViewport.UPDATE_ALWAYS
    root.add_child(screen)
    bar=ColorRect.new()
    bar.size=Vector2(6,8)
    screen.add_child(bar)
    var sprite := AnimatedSprite2D.new()
    root.add_child(sprite)
    sprite.position=Vector2(64,32)
    for length in [24,60]:
        var library = await Motion.bake(screen,pose,"move",length)
        assert(library is SpriteFrames and library.get_frame_count("move")==length)
        assert(library.get_animation_speed("move")==60)
        sprite.sprite_frames=library
        sprite.animation="move"
        var rows: Array=[]
        for i in range(length*2):
            sprite.frame=i%length
            await RenderingServer.frame_post_draw
            rows.append(Motion.sample(sprite,i,roundi(i*1000000.0/60)))
        var good=Motion.check(rows,"move",length,2)
        assert(good.ok and good.unique==length and good.holds==0)
        for key in ["tick","us","clip","slot","id","size"]:
            var bad=rows.duplicate(true)
            bad[1][key]=bad[0][key] if key!="clip" and key!="size" else "wrong"
            assert(not Motion.check(bad,"move",length,2).ok)
        for cell in ["bogus","0x12","-3x1","02x9","4x6x8"]:
            var bad_size=rows.duplicate(true)
            for row in bad_size: row.size=cell
            assert(not Motion.check(bad_size,"move",length,2).ok)
        var case_alias=rows.duplicate(true)
        for tick in [1,1+length]:
            case_alias[tick].id=rows[0].id.to_upper()
        assert(not Motion.check(case_alias,"move",length,2).ok)
        var skipped=rows.duplicate(true)
        skipped.remove_at(3)
        assert(not Motion.check(skipped,"move",length,2).ok)
        assert(not Motion.check(rows,"move",length,1).ok)
        var scrambled=rows.duplicate(true)
        scrambled[length+2].id=rows[11].id
        assert(not Motion.check(scrambled,"move",length,2).ok)
        var empty=rows.duplicate(true)
        empty[0]={}
        assert(not Motion.check(empty,"move",length,2).ok)
        var duplicate=rows.duplicate(true)
        for j in [0,length]:
            duplicate[j+9].id=duplicate[j+1].id
        assert(not Motion.check(duplicate,"move",length,2).ok)
        var stepped=rows.duplicate(true)
        var stride:=4 if length==24 else 5
        for j in stepped.size():
            stepped[j]=rows[j-j%stride].duplicate()
            stepped[j].tick=rows[j].tick
            stepped[j].us=rows[j].us
        var control=Motion.check(stepped,"move",length,2)
        assert(not control.ok and control.unique==length/stride)
        assert(control.holds==2*length-2*length/stride)
        var image=library.get_frame_texture("move",0).get_image()
        for i in length:
            image.set_pixel(79,0,Color(i*.01,0,0,0))
            library.set_frame("move",i,ImageTexture.create_from_image(image))
        var sparse=[]
        for i in length*2:
            sprite.frame=i%length
            sparse.append(Motion.sample(sprite,i,roundi(i*1000000./60)))
        var result=Motion.check(sparse,"move",length,2)
        assert(not result.ok and result.unique==1 and result.holds==length*2-1)
        image.fill(Color.TRANSPARENT)
        library.set_frame("move",sprite.frame,ImageTexture.create_from_image(image))
        assert(Motion.sample(sprite,0,0).is_empty())
    print("SMOOTH_FIXTURE_COMPLETE")
    quit()
