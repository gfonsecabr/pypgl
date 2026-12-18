"""Tukey depth: tukeyDepth, tukeyRegion and tukeyMedian.

Each is compared with a brute force sharing no code with it, over random point
sets on a small grid -- small on purpose, since that is what produces the
repeated points, collinear runs and boundary-touching queries the depth's
"closed half-plane" and "copies count separately" rules are about.
"""

import random
from fractions import Fraction

import pytest

import pypgl
from pypgl import Point


def random_points(rng, n, size=6):
    return [Point(rng.randint(0, size), rng.randint(0, size)) for _ in range(n)]


def brute_depth(points, q):
    """min over closed half-planes with q on the boundary (translating a closed
    half-plane containing q until q is on its boundary loses no point it does
    not have to). The count is constant on the open arcs between the critical
    normals rot90(p - q), and every arc is beside one of them, so a normal
    perturbed either way off each critical one visits every arc."""
    qx, qy = q.x(), q.y()
    deltas = [(p.x() - qx, p.y() - qy) for p in points]
    eps = Fraction(1, 10**9)
    normals = [(0, 1)]
    for dx, dy in deltas:
        if dx or dy:
            for s in (1, -1):
                for t in (eps, -eps):
                    normals.append((s * -dy + t * dx, s * dx + t * dy))
    return min(sum(1 for dx, dy in deltas if dx * ux + dy * uy >= 0) for ux, uy in normals)


def queries(size=6):
    half = Fraction(1, 2)
    return [Point(i * half, j * half) for i in range(-1, 2 * size + 2) for j in range(-1, 2 * size + 2)]


def test_depth_matches_brute_force():
    rng = random.Random(1)
    deep = 0
    for _ in range(60):
        points = random_points(rng, rng.randint(1, 12))
        for q in queries():
            d = pypgl.tukeyDepth(points, q)
            assert d == brute_depth(points, q), (points, q)
            deep += d >= 2
    assert deep > 1000


def test_depth_counts_copies_separately():
    square = [Point(0, 0), Point(2, 0), Point(2, 2), Point(0, 2)]
    assert pypgl.tukeyDepth(square, Point(1, 1)) == 2
    assert pypgl.tukeyDepth(square * 3, Point(1, 1)) == 6
    # Copies of the query count for every half-plane.
    assert pypgl.tukeyDepth(square + [Point(1, 1)] * 2, Point(1, 1)) == 4
    assert pypgl.tukeyDepth([], Point(1, 1)) == 0


def test_depth_takes_a_rational_query():
    points = [Point(0, 0), Point(3, 0), Point(0, 3)]
    assert pypgl.tukeyDepth(points, Point(Fraction(1, 3), Fraction(1, 3))) == 1
    assert pypgl.tukeyDepth(points, Point(Fraction(3, 2), Fraction(3, 2))) == 1
    assert pypgl.tukeyDepth(points, Point(Fraction(3, 2), Fraction(31, 20))) == 0


def test_region_matches_brute_force():
    rng = random.Random(2)
    nontrivial = 0
    for trial in range(60):
        # Mostly distinct points, sometimes with repeats: the two take
        # different paths (the level walk and the quadratic fallback).
        n = rng.randint(1, 10)
        points = random_points(rng, n, size=6 if trial % 3 else 3)
        depths = [(q, brute_depth(points, q)) for q in queries()]
        for k in range(0, n + 2):
            region = pypgl.tukeyRegion(points, k)
            inside = 0
            for q, depth in depths:
                expected = depth >= k
                assert region.contains(q) == expected, (points, k, q)
                inside += expected
            nontrivial += 0 < inside < len(queries()) and k >= 2
    assert nontrivial > 50


def test_region_special_values():
    points = [Point(0, 0), Point(4, 0), Point(4, 4), Point(0, 4), Point(1, 3)]
    assert pypgl.tukeyRegion(points, 0).samePointSet(pypgl.HalfplaneIntersection())
    assert pypgl.tukeyRegion(points, 1).samePointSet(pypgl.Convex(points))
    assert pypgl.tukeyRegion(points, len(points) + 1).empty()
    assert pypgl.tukeyRegion([], 0).samePointSet(pypgl.HalfplaneIntersection())
    assert pypgl.tukeyRegion([]).samePointSet(pypgl.HalfplaneIntersection())


def test_region_may_be_a_segment_or_a_point():
    collinear = [Point(i, 2 * i) for i in range(5)]
    deepest = pypgl.tukeyRegion(collinear)
    assert deepest.samePointSet(Point(2, 4))
    assert pypgl.tukeyMedian(collinear) == Point(2, 4)
    even = [Point(i, 2 * i) for i in range(4)]
    assert pypgl.tukeyRegion(even).samePointSet(pypgl.Segment(1, 2, 2, 4))
    assert pypgl.tukeyMedian(even) == Point(Fraction(3, 2), 3)


def test_deepest_region_and_median():
    rng = random.Random(3)
    for _ in range(60):
        points = random_points(rng, rng.randint(1, 12))
        deepest = pypgl.tukeyRegion(points)
        median = pypgl.tukeyMedian(points)
        assert deepest.contains(median)
        depth = brute_depth(points, median)
        assert deepest.samePointSet(pypgl.tukeyRegion(points, depth))
        assert pypgl.tukeyRegion(points, depth + 1).empty()
        assert all(brute_depth(points, q) <= depth for q in queries())
        assert median == deepest.convexHull().centroid()


def test_median_is_exact_and_needs_a_point():
    points = [Point(0, 0), Point(1, 0), Point(0, 1)]
    assert pypgl.tukeyMedian(points) == Point(Fraction(1, 3), Fraction(1, 3))
    assert isinstance(pypgl.tukeyMedian(points).x(), Fraction)
    assert pypgl.tukeyMedian([Point(5, 7)]) == Point(5, 7)
    with pytest.raises(ValueError, match="tukeyMedian"):
        pypgl.tukeyMedian([])


def test_negative_depth_is_refused():
    with pytest.raises(TypeError):
        pypgl.tukeyRegion([Point(0, 0)], -1)
