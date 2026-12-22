extends SceneTree

func _initialize():
    assert(ResourceLoader.exists("res://character_contact.gd"), "Missing contact solver")
    var solver = load("res://character_contact.gd").new()
    var mesh := ArrayMesh.new()
    var data := []
    data.resize(Mesh.ARRAY_MAX)
    data[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(0,-.3,0), Vector3(1,.8,0), Vector3(0,.1,1)])
    data[Mesh.ARRAY_NORMAL] = PackedVector3Array([Vector3.UP,Vector3.UP,Vector3.UP])
    mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, data)
    assert(solver.bind_mesh(mesh, PackedInt32Array([0])))
    var verts = mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
    for sign_side in [1, -1, 1]:
        var corrected = solver.resolve(Plane(Vector3.UP,0),sign_side,.02,.1)
        assert(corrected != null)
        var points = corrected.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
        for i in 3:
            assert(points[i].y * sign_side >= .01)
            if verts[i].y * sign_side > .11:
                assert(verts[i]==points[i])
        assert(verts==mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX])
    assert(solver.resolve(Plane(Vector3.ZERO,0),1,.02,.1)==null)
    assert(solver.resolve(Plane(Vector3.UP,NAN),1,.02,.1)==null)
    assert(solver.resolve(Plane(Vector3.UP,0),0,.02,.1)==null)
    assert(solver.resolve(Plane(Vector3.UP,0),1,-.1,.1)==null)
    assert(solver.resolve(Plane(Vector3.UP,0),1,.1,0.)==null)
    assert(not solver.bind_mesh(mesh,PackedInt32Array([1])))
    assert(solver.resolve(Plane(Vector3.UP,0),1,.02,.1)==null)
    var host := Node2D.new()
    root.add_child(host)
    var cape := Polygon2D.new()
    var belt := Polygon2D.new()
    var lock := Polygon2D.new()
    for obj in [cape,belt,lock]:
        host.add_child(obj)
    belt.z_index=3
    lock.z_index=8
    for rear in [false,true,false]:
        assert(solver.place_cover(cape,[belt],[lock],rear,1,6))
        assert(cape.z_index < lock.z_index and (belt.z_index < cape.z_index)==rear)
        assert(belt.visible)
    assert(not solver.place_cover(cape,[belt],[lock],true,1,3))
    assert(not solver.place_cover(cape,[belt],[lock],true,1,8))
    assert(not solver.place_cover(cape,[belt],[lock],true,1,9999))
    assert(cape.z_index==1)
    host.free()
    print("CONTACT_OK")
    quit()
