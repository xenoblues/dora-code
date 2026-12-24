"""圆角几何函数，取自 Mochi Mono 的 build/build.py（https://github.com/Euphrosina/mochi-mono），
round_contour 增加了 keep 参数：列出的顶点保持原角（连字片段的拼接边用）。
Corner-rounding geometry from Mochi Mono's build/build.py, with an added `keep` argument."""
import math

MIN_TURN_DEG = 15.0
MAX_TURN_DEG = 172.0


# --------------------------------------------------------------------------
# small vector helpers
# --------------------------------------------------------------------------
def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def mul(a, k):
    return (a[0] * k, a[1] * k)


def norm(a):
    return math.hypot(a[0], a[1])


def unit(a):
    n = norm(a)
    return (a[0] / n, a[1] / n) if n > 1e-9 else (0.0, 0.0)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


# --------------------------------------------------------------------------
# outline model: a contour is a list of segments
#   ("L", (p0, p1))  or  ("C", (p0, c1, c2, p1))
# --------------------------------------------------------------------------
def contours_from_recording(rec):
    out, cur, start, pos = [], None, None, None
    for op, args in rec:
        if op == "moveTo":
            cur, start, pos = [], args[0], args[0]
        elif op == "lineTo":
            if args[0] != pos:
                cur.append(("L", (pos, args[0])))
            pos = args[0]
        elif op == "curveTo":
            if len(args) != 3:
                raise ValueError("unexpected curveTo arity")
            cur.append(("C", (pos, args[0], args[1], args[2])))
            pos = args[2]
        elif op in ("closePath", "endPath"):
            if cur is not None:
                if pos != start:
                    cur.append(("L", (pos, start)))
                if cur:
                    out.append(cur)
            cur = None
        else:
            raise ValueError("unsupported op %s" % op)
    return out


def bez(p, t):
    p0, c1, c2, p1 = p
    a, b, c = lerp(p0, c1, t), lerp(c1, c2, t), lerp(c2, p1, t)
    d, e = lerp(a, b, t), lerp(b, c, t)
    return lerp(d, e, t)


def split_cubic(p, t):
    p0, c1, c2, p1 = p
    a, b, c = lerp(p0, c1, t), lerp(c1, c2, t), lerp(c2, p1, t)
    d, e = lerp(a, b, t), lerp(b, c, t)
    m = lerp(d, e, t)
    return (p0, a, d, m), (m, e, c, p1)


def seg_len(seg):
    kind, p = seg
    if kind == "L":
        return norm(sub(p[1], p[0]))
    total, prev = 0.0, p[0]
    for i in range(1, 17):
        cur = bez(p, i / 16.0)
        total += norm(sub(cur, prev))
        prev = cur
    return total


def tan_start(seg):
    kind, p = seg
    if kind == "L":
        return unit(sub(p[1], p[0]))
    for q in (p[1], p[2], p[3]):
        v = sub(q, p[0])
        if norm(v) > 1e-6:
            return unit(v)
    return (0.0, 0.0)


def tan_end(seg):
    kind, p = seg
    if kind == "L":
        return unit(sub(p[1], p[0]))
    for q in (p[2], p[1], p[0]):
        v = sub(p[3], q)
        if norm(v) > 1e-6:
            return unit(v)
    return (0.0, 0.0)


def trim_start(seg, d):
    """Remove the first d units (chord distance) of a segment."""
    kind, p = seg
    if kind == "L":
        v = unit(sub(p[1], p[0]))
        return ("L", (add(p[0], mul(v, d)), p[1]))
    lo, hi = 0.0, 1.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if norm(sub(bez(p, mid), p[0])) < d:
            lo = mid
        else:
            hi = mid
    return ("C", split_cubic(p, (lo + hi) / 2)[1])


def trim_end(seg, d):
    """Remove the last d units (chord distance) of a segment."""
    kind, p = seg
    if kind == "L":
        v = unit(sub(p[0], p[1]))
        return ("L", (p[0], add(p[1], mul(v, d))))
    lo, hi = 0.0, 1.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if norm(sub(bez(p, mid), p[3])) < d:
            hi = mid
        else:
            lo = mid
    return ("C", split_cubic(p, (lo + hi) / 2)[0])


def seg_start(seg):
    return seg[1][0]


def seg_end(seg):
    return seg[1][-1]


def signed_area(contour):
    pts = []
    for kind, p in contour:
        pts.extend(p[:-1])
    s = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        s += x1 * y2 - x2 * y1
    return s / 2.0


# --------------------------------------------------------------------------
# the actual rounding
# --------------------------------------------------------------------------
def round_contour(segs, fill_left, r_convex, r_concave, keep=()):
    n = len(segs)
    if n < 2:
        return segs, []
    lens = [seg_len(s) for s in segs]
    cuts = [None] * n  # cut at the vertex that STARTS segment i
    for i in range(n):
        if i in keep:
            continue
        a, b = segs[i - 1], segs[i]
        t1, t2 = tan_end(a), tan_start(b)
        dot = max(-1.0, min(1.0, t1[0] * t2[0] + t1[1] * t2[1]))
        turn = math.degrees(math.acos(dot))
        if turn < MIN_TURN_DEG:
            continue
        turn = min(turn, MAX_TURN_DEG)
        cross = t1[0] * t2[1] - t1[1] * t2[0]
        convex = (cross > 0) == fill_left
        r = r_convex if convex else r_concave
        theta = math.radians(turn)
        d = r * math.tan(theta / 2.0)
        d = min(d, 0.5 * lens[i - 1], 0.5 * lens[i])
        if d < 1.0:
            continue
        cuts[i] = (d, theta, t1, t2)

    trimmed = []
    for i, s in enumerate(segs):
        if cuts[i] is not None:
            s = trim_start(s, cuts[i][0])
        nxt = cuts[(i + 1) % n]
        if nxt is not None:
            s = trim_end(s, nxt[0])
        trimmed.append(s)

    out = []
    for i in range(n):
        # a segment that was trimmed down to nothing (thin stroke ends) is dropped
        if seg_len(trimmed[i]) > 0.05:
            out.append(trimmed[i])
        nxt = (i + 1) % n
        if cuts[nxt] is not None:
            d, theta, o1, o2 = cuts[nxt]
            p_s, p_e = seg_end(trimmed[i]), seg_start(trimmed[nxt])
            # use the trimmed segments' own tangents when they still have length,
            # otherwise fall back to the tangents measured at the original corner
            t1 = tan_end(trimmed[i]) if seg_len(trimmed[i]) > 0.5 else o1
            t2 = tan_start(trimmed[nxt]) if seg_len(trimmed[nxt]) > 0.5 else o2
            k = (4.0 / 3.0) * math.tan(theta / 4.0) / math.tan(theta / 2.0)
            h = d * k
            out.append(("C", (p_s, add(p_s, mul(t1, h)), sub(p_e, mul(t2, h)), p_e)))
    return out, cuts
