extends SceneTree
const Relay = preload("res://prop_transfer.gd")
var failures = []

func check(condition, label):
    if not condition: failures.append(label)

func _initialize():
    run.call_deferred()

func run():
    var trials = 0
    for kind in [2, 3]:
        for event in ["take", "give", "place"]:
            for fault in ["pass", "cancel", "loss", "refuse"]:
                for offset in [-1, 0, 1]:
                    var box = Node2D.new() if kind == 2 else Node3D.new()
                    root.add_child(box)
                    var relay = Relay.new()
                    var token = relay.bind_item(box, "rack")
                    var before = {"take":"rack", "give":"sender", "place":"receiver"}[event]
                    var after = {"take":"sender", "give":"receiver", "place":"shelf"}[event]
                    if event != "take": relay.commit(token,"rack","sender",true,true)
                    if event == "place": relay.commit(token,"sender","receiver",true,true)
                    var original = box.global_transform
                    var successes = 0
                    for k in range(-1, 2):
                        if k == offset:
                            if fault == "loss": box.free()
                            if fault == "cancel": relay.abort(token)
                            if fault == "refuse": relay.commit(token,before,after,false,true)
                        relay.poll()
                        if k == 0:
                            successes += int(relay.commit(token,before,after,true,true))
                            check(not relay.commit(token,before,after,true,true),"duplicate commit")
                    var accepted = fault == "pass" or offset > 0
                    var expected = after if accepted else before
                    var label = str([kind, event, fault, offset])
                    check(successes == int(accepted),label+" commit count")
                    if fault == "loss":
                        check(relay.holder == "" and not relay.current(),label+" orphan")
                    else:
                        check(relay.holder == expected and box.global_transform == original,label+" changed owner or snapped")
                        box.free()
                    relay.poll()
                    var replacement = Node2D.new() if kind == 2 else Node3D.new()
                    root.add_child(replacement)
                    var fresh = relay.bind_item(replacement, "rack")
                    check(not relay.commit(token,"rack","sender",true,true),label+" stale transfer")
                    check(not relay.commit(fresh,"rack","shelf",true,true),label+" skipped owner")
                    check(not relay.commit(fresh,"rack","sender",true,false),label+" missing second hand")
                    check(not relay.commit(fresh,"rack","sender",true,true),label+" late contact")
                    check(relay.bind_item(replacement,"rack")==-1,label+" second binding")
                    var other = Relay.new()
                    check(other.bind_item(replacement,"rack")==-1,label+" competing controller")
                    var latest = relay.begin()
                    replacement.queue_free()
                    check(not relay.commit(latest,"rack","sender",true,true),label+" delayed deletion")
                    check(not relay.poll() and relay.holder=="",label+" queued owner")
                    trials += 1
    print(JSON.stringify({trials=trials, failures=failures}))
    quit(int(not failures.is_empty()))
