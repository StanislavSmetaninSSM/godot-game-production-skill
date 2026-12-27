extends SceneTree
const Track=preload("res://speech_track.gd")
func _initialize():
    var track=Track.new()
    var cues=[[0,"rest"],[85,"M"],[122,"A"],[145,"U"],[250,"rest"]]
    var pcm=PackedByteArray([1,2,0,0])
    var sha=Track.digest(pcm)
    assert(not track.bind_audio(cues,sha,PackedByteArray([2,1,0,0]),.25))
    for bad in [[],[[0,"rest"],[250,"bad"]],[[0,"rest"],[50,"A"],[50,"rest"]],[[0,"A"],[250,"rest"]],[[0,"rest"],[260,"rest"]],[[0,"rest"],[12,"A"],[10,"rest"]],[[0,"rest"],[10,"A"]],[[0,"rest"],["22","M"],[250,"rest"]]]:
        assert(not track.bind_audio(bad,sha,pcm,.25))
    assert(track.bind_audio(cues,sha,pcm,.25))
    cues[1][1]="A"
    assert(track.sample(.085).seal==1.0)
    assert(track.sample(.122).jaw>.8)
    assert(track.sample(.145).rounding>.9)
    assert(track.sample(.108).seal>0 and track.sample(.108).jaw>0)
    var at=track.sample(.122)
    track.cancel(.122)
    assert(track.sample(.122)==at)
    assert(track.sample(.145).jaw>0 and track.sample(.145).rounding==at.rounding)
    assert(track.sample(.224).active==0)
    track.cancel(.25)
    assert(track.sample(.32).active==0)
    cues[1][1]="F"
    assert(track.bind_audio(cues,sha,pcm,.25))
    assert(track.sample(.085).teeth==1)
    assert(track.sample(.25).active==0)
    assert(not track.bind_audio([],sha,pcm,.25))
    assert(track.sample(.085).active==0)
    print("SPEECH_OK")
    quit(0)
