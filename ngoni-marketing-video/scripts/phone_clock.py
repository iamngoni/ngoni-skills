"""Video seconds <-> recorded walkthrough frames, from a list of (second, frame) pairs."""
class Clock:
    def __init__(s, pairs): s.p = pairs
    def rec(s, t):
        for (a, x), (b, y) in zip(s.p, s.p[1:]):
            if a <= t < b: return x + (y - x) * (t - a) / (b - a)
        return s.p[-1][1]
    def when(s, f):
        best = 0
        for (a, x), (b, y) in zip(s.p, s.p[1:]):
            if x <= f <= y: best = a + (b - a) * (f - x) / (y - x) if y > x else a
        return best
