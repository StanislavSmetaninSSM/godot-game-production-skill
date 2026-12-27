"""Inspect arm landmarks in common 2D drawing or 3D world coordinates."""
import math
from numbers import Real

def _number(x):
    if isinstance(x, bool) or not isinstance(x, Real) or not math.isfinite(x):
        raise ValueError("finite real component required")
    return float(x)

def _vector(x, dimension):
    if not isinstance(x, (list, tuple)) or len(x) != dimension:
        raise ValueError("inconsistent landmark dimensions")
    return tuple(_number(i) for i in x)

def _diff(a, b):
    return tuple(x-y for x, y in zip(a,b))

def _dot(a, b):
    return sum(x*y for x,y in zip(a,b))

def _unit(a):
    size = math.hypot(*a)
    if size < 1e-9:
        raise ValueError("zero-length direction")
    return tuple(x/size for x in a)

def _turn(a, b):
    return math.degrees(math.acos(min(1., max(-1., _dot(_unit(a),_unit(b))))))

def _plane(a, b):
    if len(a)==2:
        return (a[0]*b[1]-a[1]*b[0],)
    x,y,z = a
    u,v,w = b
    return (y*w-z*v,z*u-x*w,x*v-y*u)

def inspect_gesture(rows, *, count, lengths, tolerance, bend, wrist_limit,
                    holds=(), up=None, hover=None, lateral=None, palm_limit=25):
    """Check one uninterrupted shot. Holds are inclusive, angles in degrees.

    Use physical lengths for 3D or constant-scale rig space for 2D. Start a
    new shot for an intentional projection flip. An invalid log raises
    ValueError. A geometry violation returns the first offending frame by rule.
    """
    if type(count) is not int or count<2 or len(rows)!=count:
        raise ValueError("incomplete sequence")
    lengths = _vector(lengths,3)
    low,high = _vector(bend,2)
    tolerance,wrist_limit,palm_limit = map(_number,(tolerance,wrist_limit,palm_limit))
    if min(lengths)<=0 or tolerance<0 or not 0<=low<=high<=180 or not (
            0<=wrist_limit<=180 and 0<=palm_limit<=180):
        raise ValueError("invalid joint contract")
    if not isinstance(rows[0],dict) or not isinstance(rows[0].get('shoulder'),(list,tuple)):
        raise ValueError("missing shoulder")
    dim = len(rows[0]['shoulder'])
    if dim not in (2,3):
        raise ValueError("need 2D or 3D")
    required = set()
    for pair in holds:
        if not isinstance(pair,(list,tuple)) or len(pair)!=2 or any(type(i) is not int for i in pair):
            raise ValueError("invalid interval")
        a,b = pair
        if not 0<=a<=b<count:
            raise ValueError("hold outside shot")
        required.update(range(a,b+1))
    if required:
        up = _unit(_vector(up,dim))
        near,far = _vector(hover,2)
        lateral = _number(lateral)
        if near>far or lateral<0:
            raise ValueError("bad contact bounds")
    previous = None
    failures = {}
    peaks = dict(length=0.,wrist=0.,palm=0.,lateral=0.)
    elbows = []
    for i,row in enumerate(rows):
        if not isinstance(row,dict) or type(row.get('frame')) is not int or row['frame']!=i:
            raise ValueError("missing or duplicate frame")
        s,e,w,k,p,n = [_vector(row.get(key),dim) for key in
                       ('shoulder','elbow','wrist','knuckle','palm','normal')]
        n = _unit(n)
        a,b,c = _diff(e,s),_diff(w,e),_diff(k,w)
        drift = max(abs(math.hypot(*v)-d) for v,d in zip((a,b,c), lengths))
        angle = _turn(a,b)
        elbows.append(angle)
        wrist = _turn(b,c)
        peaks['length'] = max(peaks['length'],drift)
        peaks['wrist'] = max(peaks['wrist'],wrist)
        if drift>tolerance:
            failures.setdefault("length",i)
        if not low<=angle<=high:
            failures.setdefault("bend",i)
        if wrist>wrist_limit:
            failures.setdefault("wrist",i)
        if .1<angle<179.9:
            plane = _unit(_plane(_unit(a),_unit(b)))
            if previous is not None and _dot(plane,previous)<0:
                failures.setdefault("flip",i)
            previous = plane
        if i in required:
            tilt = _turn(up,n)
            delta = _diff(_vector(row.get('target'),dim),p)
            h = _dot(up,delta)
            side = math.hypot(*_diff(delta,tuple(x*h for x in up)))
            peaks['palm'] = max(peaks['palm'],tilt)
            peaks['lateral'] = max(peaks['lateral'],side)
            if tilt>palm_limit:
                failures.setdefault("palm",i)
            if side>lateral or not near<=h<=far:
                failures.setdefault("target",i)
    return dict(ok=not failures, failures=failures, peaks=peaks,
                elbow_range=[min(elbows),max(elbows)], held=len(required), count=count)
