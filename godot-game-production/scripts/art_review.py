"""Freeze comparable Godot captures, rank protected regions and recover one source."""
import hashlib
import io
import json
import math
from pathlib import Path
import re


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(root, name):
    require(isinstance(name, str) and name and "\\" not in name and ":" not in name
            and not set(name.split("/")) & {"", ".", ".."}, "expected relative path")
    root = root.resolve()
    path = (root / name).resolve()
    require(path.is_relative_to(root) and path.is_file(), "missing or external file: " + name)
    return path.read_bytes()


def capture(data, size):
    from PIL import Image
    import numpy as np
    with Image.open(io.BytesIO(data)) as im:
        require(im.format == "PNG" and im.mode in ("RGB", "RGBA") and im.n_frames == 1
                and list(im.size) == size, "expected one native RGB(A) PNG of declared size")
        require(im.convert("RGBA").getchannel("A").getextrema() == (255,255), "composite alpha first")
        return np.asarray(im.convert("RGB"))


def metrics(a, b):
    """RGB error in code values and absolute changes of three appearance signals."""
    import numpy as np
    def signals(rgb):
        luma = rgb @ np.array([.2126, .7152, .0722])
        gradient = sum(np.mean(np.abs(np.diff(luma, axis=i))) for i in (0,1)) / 2
        return np.array([(luma >= 240).mean()*100, luma.std(), gradient])
    bright, contrast, grain = np.abs(signals(a) - signals(b))
    return dict(rgb=float(np.abs(a.astype(float)-b).mean()), bright=float(bright),
                contrast=float(contrast), grain=float(grain))


def index(cases):
    require(isinstance(cases,list) and cases, "empty captures")
    found = {}
    for row in cases:
        require(isinstance(row,dict) and set(row)=={"id","file","size","view","pose","light","tick"},
                "incomplete or unknown capture fields")
        name = row["id"]
        require(isinstance(name,str) and re.fullmatch("[A-Za-z0-9_-]{1,80}",name)
                and name not in found, "invalid or repeated capture ID")
        require(all(isinstance(row[k],str) and row[k].strip() for k in ("view","pose","light","file"))
                and type(row["tick"]) is int and row["tick"] >= 0, "missing conditions")
        size = row["size"]
        require(isinstance(size,list) and len(size)==2 and all(type(n) is int and n>=2 for n in size),
                "invalid size")
        found[name] = row
    require(len({r["file"].casefold() for r in cases}) == len(cases), "capture path reused")
    return found


def check_regions(areas, size):
    require(isinstance(areas,list) and areas, "no protected areas")
    names = set()
    for a in areas:
        require(isinstance(a,dict) and set(a)=={"name","metric","limit","box"}
                and isinstance(a["name"],str) and a["name"].strip() and a["name"] not in names,
                "invalid or repeated test")
        names.add(a["name"])
        require(a["metric"] in ("rgb","bright","contrast","grain") and type(a["limit"]) in (int,float)
                and math.isfinite(a["limit"]) and a["limit"]>0, "invalid metric or limit")
        box = a["box"]
        require(isinstance(box,list) and len(box)==4 and all(type(v) is int for v in box), "invalid box")
        x,y,w,h = box
        require(min(x,y)>=0 and min(w,h)>=2 and x+w<=size[0] and y+h<=size[1], "region out of frame")


def freeze(root, cases, regions, sources, dest):
    """Create a new, non-overwriting baseline. Keep the returned digest separately."""
    rows = index(cases)
    require(isinstance(regions,dict) and rows.keys()==regions.keys(), "coverage mismatch")
    require(isinstance(sources,list) and all(isinstance(s,str) for s in sources), "invalid sources")
    names = [row["file"] for row in cases] + sources
    require(len(set(n.casefold() for n in names)) == len(names), "duplicate file")
    for key, row in rows.items():
        check_regions(regions[key], row["size"])
        capture(read(root,row["file"]), row["size"])
    dest.mkdir()
    hashes = {}
    for name in names:
        data = read(root,name)
        out = dest/"files"/name
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("xb") as f:
            f.write(data)
        hashes[name] = digest(data)
    data = json.dumps(dict(schema=1,cases=cases,regions=regions,sources=sources,hashes=hashes),
                      ensure_ascii=False,sort_keys=True,allow_nan=False,indent=2).encode()
    (dest/"index.json").write_bytes(data)
    return digest(data)


def baseline(base, key):
    data = read(base,"index.json")
    require(digest(data)==key, "baseline key mismatch")
    ledger = json.loads(data)
    require(ledger["schema"]==1, "unknown schema")
    return ledger


def trusted(base, ledger, name):
    data = read(base/"files",name)
    require(digest(data)==ledger["hashes"][name], "baseline changed: "+name)
    return data


def restore(base, key, name, output):
    """Recover exactly one frozen source to a new file, leaving live work alone."""
    ledger = baseline(base,key)
    require(name in ledger["sources"], "unknown source")
    data = trusted(base,ledger,name)
    with output.open("xb") as stream:
        stream.write(data)


def review(base, key, root, cases, out, keep=6):
    """Compare every declared observation. A score is a triage signal only."""
    require(type(keep) is int and keep>=1, "keep must be positive")
    ledger = baseline(base,key)
    old = index(ledger["cases"])
    new = index(cases)
    require(old.keys()==new.keys(), "coverage mismatch")
    results = []
    for name, ref in old.items():
        cur = new[name]
        require(dict(cur,file=ref["file"])==ref, "incomparable capture: "+name)
        a = capture(trusted(base,ledger,ref["file"]), ref["size"])
        data = read(root,cur["file"])
        b = capture(data,cur["size"])
        areas = []
        for rule in ledger["regions"][name]:
            x,y,w,h = rule["box"]
            values = metrics(a[y:y+h,x:x+w], b[y:y+h,x:x+w])
            value = values[rule["metric"]]
            areas.append(dict(rule, values=values, ratio=value/rule["limit"], breach=value>rule["limit"]))
        worst = max(areas,key=lambda r:r["ratio"])
        results.append(dict(cur, score=worst["ratio"], worst=worst["name"], areas=areas, sha256=digest(data)))
    results.sort(key=lambda row: -row["score"])
    out.mkdir()
    for i,row in enumerate(results[:keep],1):
        name = row["id"]
        data = read(root,row["file"])
        require(digest(data)==row["sha256"], "candidate changed")
        folder = out/f"{i:02d}-{name}"
        folder.mkdir()
        (folder/"candidate.png").write_bytes(data)
        (folder/"reference.png").write_bytes(trusted(base,ledger,old[name]["file"]))
    report = dict(baseline=key, ranked=results, findings=[r["id"] for r in results if r["score"]>1])
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False),encoding="utf8")
    return report


def visibility(original, tagged, box, minimum_pct, *, floor=24, candidate=None, limit=None):
    """Estimate visible coverage from a second render with only the target recoloured.

    Use matching native RGB uint8 arrays and an opaque contrasting diagnostic
    material with the same geometry and depth behaviour. The result is a screen
    area fraction of the requested box, not the fraction of the whole mesh.
    """
    import numpy as np
    require(all(isinstance(a,np.ndarray) and a.ndim==3 and a.shape[2]==3
                and a.dtype==np.uint8 for a in (original,tagged))
            and original.shape==tagged.shape, "expected matching RGB frames")
    require(type(floor) is int and 0<floor<=255 and type(minimum_pct) in (float,int)
            and 0<minimum_pct<=100, "invalid visibility threshold")
    check_regions([dict(name="tag",box=box,metric="rgb",limit=1)], original.shape[1::-1])
    x,y,w,h = box
    roi = np.s_[y:y+h,x:x+w]
    delta = np.abs(original[roi].astype(np.int16)-tagged[roi]).max(axis=2)
    pixels = int(np.count_nonzero(delta>=floor))
    pct = 100*pixels/(w*h)
    result = dict(pixels=pixels, box_pct=pct, covered=pct>=minimum_pct)
    if candidate is not None or limit is not None:
        require(isinstance(candidate,np.ndarray) and candidate.dtype==np.uint8
                and candidate.shape==original.shape and type(limit) in (int,float)
                and 0<limit<=255, "expected comparable candidate and RGB tolerance")
        result.update(screen_rgb=None, assessment="unverified")
        if result["covered"]:
            error = np.abs(original[roi].astype(np.int16)-candidate[roi])
            rgb = float(error[delta>=floor].mean())
            result.update(screen_rgb=rgb, assessment="review" if rgb>limit else "within")
    return result
