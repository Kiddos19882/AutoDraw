"""GEO1 C/D: independent geometric reconstructions in backing pixels.

Complex numbers are planar vectors. Output is for normal-mode discretization
and must pass the caller's post-rounding and native validation.
"""
from math import cos, radians

CORNER = cos(radians(55))
FLATNESS = 0.75


def _distance(p, a, b):
    d = b-a
    if d == 0:
        return abs(p-a)
    t = ((p-a)/d).real
    return abs(p-a-min(1.0, max(0.0, t))*d)


def _flatten(a, b, c, d, out):
    # Every point of the cubic lies in the control hull. A finite chord
    # also catches tangential overshoot outside the two endpoints.
    if max(_distance(b, a, d), _distance(c, a, d)) <= FLATNESS:
        if out[-1] != d:
            out.append(d)
        return
    ab, bc, cd = (a+b)/2, (b+c)/2, (c+d)/2
    left, right = (ab+bc)/2, (bc+cd)/2
    mid = (left+right)/2
    _flatten(a, ab, left, mid, out)
    _flatten(mid, right, cd, d, out)


def _least_squares(path, out):
    """Cubic Bernstein least squares at chord-length parameters."""
    a, d = path[0], path[-1]
    if len(path) == 2:
        out.append(d)
        return
    lengths = [0.]
    for x, y in zip(path, path[1:]):
        lengths.append(lengths[-1] + abs(y-x))
    total = lengths[-1]
    uu = uv = vv = 0.
    ur = vr = 0j
    system = []
    for length, p in zip(lengths[1:-1], path[1:-1]):
        t = length/total
        s = 1-t
        u, v = 3*t*s*s, 3*s*t*t
        r = p - s*s*s*a - t*t*t*d
        system.append((u, v, r))
        uu += u*u
        uv += u*v
        vv += v*v
        ur += u*r
        vr += v*r
    determinant = uu*vv-uv*uv
    if len(path) == 3:
        # Elevate the unique quadratic interpolating the three samples.
        t = lengths[1]/total
        q = (path[1]-(1-t)**2*a-t*t*d)/(2*t*(1-t))
        b, c = (a+2*q)/3, (d+2*q)/3
    elif determinant > 1e-12:
        b, c = (ur*vv-vr*uv)/determinant, (vr*uu-ur*uv)/determinant
    else:
        out.extend(path[1:])
        return
    error, cut = max((abs(u*b+v*c-r), i)
                     for i, (u, v, r) in enumerate(system, 1))
    if error > 1.0 or max(abs(b-a), abs(d-c)) > 2*total:
        _least_squares(path[:cut+1], out)
        _least_squares(path[cut:], out)
    else:
        _flatten(a, b, c, d, out)


def _polygon(path):
    keep = {0, len(path)-1}
    stack = [(0, len(path)-1)]
    while stack:
        i, j = stack.pop()
        if j <= i+1:
            continue
        error, mid = max((_distance(path[k], path[i], path[j]), k)
                         for k in range(i+1, j))
        if error > 1.0:
            keep.add(mid)
            stack.extend(((i, mid), (mid, j)))
    return [path[i] for i in sorted(keep)]


def _unit(z):
    return z/abs(z) if z else 0j


def _regularize(path, out):
    """D: polygon scaffold, pinned corners and tangent-continuous joins."""
    vertices = _polygon(path)
    knots = vertices.copy()
    tangent = [None]*len(knots)
    for i in range(1, len(knots)-1):
        a, b, c = vertices[i-1:i+2]
        u, v = _unit(b-a), _unit(c-b)
        if (u.conjugate()*v).real > CORNER:
            # Equal-weight directions avoid pulling toward the longer edge.
            shift = (v-u)*min(abs(b-a), abs(c-b))/4
            knots[i] += _unit(shift)*min(0.7, abs(shift))
            tangent[i] = _unit(u+v)
    for i, (a, d) in enumerate(zip(knots, knots[1:])):
        h = abs(d-a)/3
        direction = _unit(d-a)
        b = a + h*(tangent[i] or direction)
        c = d - h*(tangent[i+1] or direction)
        _flatten(a, b, c, d, out)


def fit(path, mode):
    """Return open float coordinates. Closed and degenerate input is rejected."""
    if mode not in ('C', 'D'):
        raise ValueError('Expected C or D')
    points = []
    for x, y in path:
        z = complex(x, y)
        if not points or z != points[-1]:
            points.append(z)
    if len(points) < 2 or points[0] == points[-1]:
        return []
    result = [points[0]]
    (_least_squares if mode == 'C' else _regularize)(points, result)
    return [(z.real, z.imag) for z in result]
