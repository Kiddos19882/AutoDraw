"""GEO1 A/B. Open paths in backing pixels, before coordinate quantization."""
from math import asin, atan2, ceil, cos, pi, sin, sqrt


def _dot(a, b):
    return a.real*b.real + a.imag*b.imag


def _lengths(path):
    distances = [0.0]
    for a, b in zip(path, path[1:]):
        distances.append(distances[-1] + abs(b-a))
    return distances


def _within(p, q, tolerance):
    """Check all breakpoints of both piecewise-linear arclength parametrizations.

    Between consecutive breakpoints the difference is affine, so its norm
    attains a maximum at an endpoint. The caller removes adjacent repeats.
    """
    lp, lq = _lengths(p), _lengths(q)
    if not lp[-1] or not lq[-1]:
        return False
    for a, b, u, v in ((p, q, lp, lq), (q, p, lq, lp)):
        j = 1
        scale = v[-1]/u[-1]
        for i in range(1, len(a)-1):
            s = u[i]*scale
            while j < len(b)-1 and v[j] < s:
                j += 1
            t = (s-v[j-1])/(v[j]-v[j-1])
            if abs(a[i] - (b[j-1] + t*(b[j]-b[j-1]))) > tolerance:
                return False
    return True


def _arc(a, b, center, sign):
    """Discretize a directed arc with sagitta <= 0.75 px."""
    r = abs(a-center)
    if r < 1e-8:
        return []
    z = (b-center)/(a-center)
    sweep = (sign*atan2(z.imag, z.real)) % (2*pi)
    step = min(pi, 4*asin(sqrt(min(1.0, 0.375/r))))
    count = max(1, ceil(sweep/step))
    if count > 127:
        return []
    angle = sign*sweep/count
    return [a] + [center + (a-center)*complex(cos(i*angle), sin(i*angle))
                  for i in range(1, count)] + [b]


def _circle(p):
    # Least squares of squared-radius residuals along the perpendicular bisector.
    a, b = p[0], p[-1]
    mid, normal = (a+b)/2, (b-a)*1j
    num = den = 0.0
    for point in p[1:-1]:
        x = 2*_dot(point-mid, normal)
        num += x*_dot(point-a, point-b)
        den += x*x
    if den == 0:
        return []
    center = mid + normal*(num/den)
    side = _dot(p[len(p)//2]-mid, normal)
    return _arc(a, b, center, -1 if side > 0 else 1)


def _tangent_arc(a, b, tangent):
    delta = b-a
    normal = tangent*1j
    divisor = 2*_dot(normal, delta)
    if abs(divisor) < 1e-8:
        return [a, b] if _dot(tangent, delta) > 0 else []
    center = a + normal*(_dot(delta, delta)/divisor)
    return _arc(a, b, center, 1 if divisor > 0 else -1)


def _biarc(p):
    a, b = p[0], p[-1]
    # Three-point linear least-squares estimates of endpoint tangents.
    t, u = p[2]-a, b-p[-3]
    if not t or not u:
        return []
    t, u = t/abs(t), u/abs(u)
    v = b-a
    h = _dot(v, t+u)
    k = max(0.0, 2*(1-_dot(t, u)))
    denominator = h + sqrt(h*h + k*_dot(v, v))
    if denominator < 1e-8:
        return []
    d = _dot(v, v)/denominator
    join = (a+b + d*(t-u))/2
    left = _tangent_arc(a, join, t)
    right = _tangent_arc(b, join, -u)
    return left[:-1] + right[::-1] if left and right else []


def _fit(p, method, depth):
    if len(p) <= 2 or p[0] == p[-1]:
        return p
    line = [p[0], p[-1]]
    if _within(p, line, 0.75):
        return line
    q = method(p)
    if q and len(set(q)) == len(q) and _within(p, q, 2.0):
        return q
    if depth == 4:
        return p
    i = len(p)//2
    return _fit(p[:i+1], method, depth+1)[:-1] + _fit(p[i:], method, depth+1)


def fit(path, mode):
    if mode not in ('A', 'B'):
        raise ValueError('Unknown arc family')
    p = []
    for x, y in path:
        point = complex(x, y)
        if not p or p[-1] != point:
            p.append(point)
    if len(p) < 2 or p[0] == p[-1]:
        return []
    q = _fit(p, _circle if mode == 'A' else _biarc, 0)
    # Subdivision can change global normalized arclength correspondence.
    if len(q) > 128 or len(set(q)) != len(q) or not _within(p, q, 2.0):
        q = p
    return [(v.real, v.imag) for v in q]
