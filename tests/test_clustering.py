"""Point clustering: maximumSpacingClusters, proximityClusters,
minimumDiameterBipartition and kMeansClustering.

Each is compared with a brute force sharing no code with it, over random point
sets on a small grid -- small on purpose, since that is what produces the
repeated points and collinear sets the candidate-edge construction treats
specially. Where the optimal partition is not unique, the comparison is on the
optimal *value* (spacing, diameter), and the partition is checked against the
definition.
"""

import itertools
import random
from collections import Counter
from fractions import Fraction

import pytest

import pypgl
from pypgl import Point


def sq(p, q):
    return (p.x() - q.x()) ** 2 + (p.y() - q.y()) ** 2


def random_points(rng, n, size=6, halves=False):
    step = Fraction(1, 2) if halves else 1
    return [Point(rng.randint(0, size) * step, rng.randint(0, size) * step) for _ in range(n)]


def assert_conventions(points, clusters):
    """A partition of `points` (as a multiset), largest cluster first, each in
    input order."""
    assert Counter(p for c in clusters for p in c) == Counter(points)
    assert all(c for c in clusters)
    assert [len(c) for c in clusters] == sorted((len(c) for c in clusters), reverse=True)
    # Input order within a cluster: the positions of its points, matched to the
    # input greedily, are increasing.
    for c in clusters:
        it = iter(points)
        assert all(any(p == q for q in it) for p in c)


def spacing(clusters):
    return min(sq(p, q) for a, b in itertools.combinations(clusters, 2) for p in a for q in b)


def single_linkage_spacing(points, k):
    """Kruskal over all pairs, stopped at k components; the spacing is unique
    even where the partition is not."""
    parent = list(range(len(points)))

    def find(v):
        while parent[v] != v:
            v = parent[v]
        return v

    components = len(points)
    edges = sorted((sq(points[i], points[j]), i, j)
                   for i, j in itertools.combinations(range(len(points)), 2))
    for d, i, j in edges:
        a, b = find(i), find(j)
        if a == b:
            continue
        if components == k:
            return d
        parent[a] = b
        components -= 1
    raise AssertionError("k == 1 has no spacing")


def proximity_reference(points, r2):
    """Components of the threshold graph, numbered by first appearance, then
    stable-sorted by size: exactly the documented output order."""
    n = len(points)
    label = [None] * n
    order = []
    for s in range(n):
        if label[s] is not None:
            continue
        label[s] = s
        order.append(s)
        stack = [s]
        while stack:
            v = stack.pop()
            for w in range(n):
                if label[w] is None and sq(points[v], points[w]) <= r2:
                    label[w] = s
                    stack.append(w)
    clusters = [[points[i] for i in range(n) if label[i] == s] for s in order]
    return sorted(clusters, key=len, reverse=True)


def diameter(cluster):
    return max((sq(p, q) for p, q in itertools.combinations(cluster, 2)), default=0)


def test_maximum_spacing_against_single_linkage():
    rng = random.Random(1)
    nontrivial = 0
    for trial in range(300):
        points = random_points(rng, rng.randint(2, 12), halves=trial % 3 == 0)
        k = rng.randint(2, len(points))
        clusters = pypgl.maximumSpacingClusters(points, k)
        assert_conventions(points, clusters)
        assert len(clusters) == k
        assert spacing(clusters) == single_linkage_spacing(points, k)
        nontrivial += k < len(points) and spacing(clusters) > 0
    assert nontrivial > 100


def test_maximum_spacing_one_cluster_and_singletons():
    points = [Point(0, 0), Point(5, 1), Point(0, 0), Point(9, 9)]
    assert pypgl.maximumSpacingClusters(points, 1) == [points]
    assert pypgl.maximumSpacingClusters(points, 4) == [[p] for p in points]


def test_maximum_spacing_collinear():
    # No Delaunay triangulation to borrow: the candidate edges are the path
    # along the line instead. Shuffled, tilted, with a repeat.
    points = [Point(3 * t, 2 * t) for t in (0, 1, 2, 7, 8, 20, 21, 22)] + [Point(6, 4)]
    random.Random(3).shuffle(points)
    clusters = pypgl.maximumSpacingClusters(points, 3)
    assert_conventions(points, clusters)
    assert sorted(len(c) for c in clusters) == [2, 3, 4]
    assert spacing(clusters) == single_linkage_spacing(points, 3)


def test_maximum_spacing_k_out_of_range():
    points = [Point(0, 0), Point(1, 0)]
    for k in (0, 3):
        with pytest.raises(ValueError, match="maximumSpacingClusters"):
            pypgl.maximumSpacingClusters(points, k)
    with pytest.raises(ValueError):
        pypgl.maximumSpacingClusters([], 1)


def test_proximity_against_threshold_graph():
    rng = random.Random(2)
    multi = 0
    for trial in range(300):
        points = random_points(rng, rng.randint(0, 14), halves=trial % 3 == 0)
        r2 = Fraction(rng.randint(0, 12), rng.choice([1, 2, 4]))
        clusters = pypgl.proximityClusters(points, r2)
        assert_conventions(points, clusters)
        # The components are unique, and so is the documented order.
        assert clusters == proximity_reference(points, r2)
        multi += 1 < len(clusters) < len(points)
    assert multi > 100


def test_proximity_threshold_is_inclusive_and_exact():
    points = [Point(0, 0), Point(3, 4)]
    assert pypgl.proximityClusters(points, 25) == [points]
    assert len(pypgl.proximityClusters(points, Fraction(2499, 100))) == 2
    assert len(pypgl.proximityClusters(points, -1)) == 2
    assert pypgl.proximityClusters(points, "25") == [points]
    with pytest.raises(TypeError):
        pypgl.proximityClusters(points, 25.0)


def test_proximity_empty_and_repeats():
    assert pypgl.proximityClusters([], 1) == []
    p = Point(2, 2)
    # Copies count separately; at distance zero they share a cluster from
    # threshold 0 up, and below it nothing is that close, copies included.
    assert pypgl.proximityClusters([p, Point(9, 9), p], 0) == [[p, p], [Point(9, 9)]]
    assert pypgl.proximityClusters([p, Point(9, 9), p], -1) == [[p], [Point(9, 9)], [p]]


def test_minimum_diameter_bipartition_against_brute_force():
    rng = random.Random(4)
    for trial in range(200):
        points = random_points(rng, rng.randint(2, 10), halves=trial % 3 == 0)
        clusters = pypgl.minimumDiameterBipartition(points)
        assert_conventions(points, clusters)
        assert len(clusters) == 2
        best = min(
            max(diameter([p for p, s in zip(points, sides) if s]),
                diameter([p for p, s in zip(points, sides) if not s]))
            for sides in itertools.product([False, True], repeat=len(points))
        )
        assert max(diameter(c) for c in clusters) == best


def test_minimum_diameter_bipartition_small_inputs():
    assert pypgl.minimumDiameterBipartition([]) == []
    assert pypgl.minimumDiameterBipartition([Point(1, 1)]) == [[Point(1, 1)]]
    # From two points on there are always two clusters, copies included.
    assert pypgl.minimumDiameterBipartition([Point(1, 1)] * 2) == [[Point(1, 1)]] * 2


def centroid(cluster):
    n = len(cluster)
    return (sum(p.x() for p in cluster) / n, sum(p.y() for p in cluster) / n)


def assert_lloyd_fixed_point(clusters):
    """No point strictly closer to another cluster's centroid than to its own."""
    centers = [centroid(c) for c in clusters]

    def d(p, c):
        return (p.x() - c[0]) ** 2 + (p.y() - c[1]) ** 2

    for i, c in enumerate(clusters):
        for p in c:
            own = d(p, centers[i])
            assert all(own <= d(p, other) for other in centers)


def test_kmeans_is_a_fixed_point():
    rng = random.Random(5)
    checked = 0
    for trial in range(200):
        points = random_points(rng, rng.randint(1, 16), halves=trial % 3 == 0)
        distinct = len(set(points))
        k = rng.randint(1, distinct)
        for seed in (None, trial):
            clusters = pypgl.kMeansClustering(points, k, seed)
            assert_conventions(points, clusters)
            assert len(clusters) == k
            assert_lloyd_fixed_point(clusters)
            checked += 1 < k < distinct
    assert checked > 100


def test_kmeans_is_deterministic():
    rng = random.Random(6)
    points = random_points(rng, 40, size=30)
    assert pypgl.kMeansClustering(points, 5) == pypgl.kMeansClustering(points, 5)
    assert pypgl.kMeansClustering(points, 5, 17) == pypgl.kMeansClustering(points, 5, seed=17)
    # Different seeds may reach different fixed points; over a few they do.
    results = {repr(pypgl.kMeansClustering(points, 5, seed=s)) for s in range(20)}
    assert len(results) > 1


def test_kmeans_preconditions():
    p = Point(0, 0)
    with pytest.raises(ValueError, match="k >= 1"):
        pypgl.kMeansClustering([p], 0)
    with pytest.raises(ValueError, match="distinct"):
        pypgl.kMeansClustering([p, p, p], 2)
    with pytest.raises(ValueError, match="distinct"):
        pypgl.kMeansClustering([], 1)
    # Exactly k distinct points among repeats is enough.
    clusters = pypgl.kMeansClustering([p, Point(1, 0), p], 2)
    assert clusters == [[p, p], [Point(1, 0)]]
    with pytest.raises(TypeError):
        pypgl.kMeansClustering([p, Point(1, 0)], 2, seed=-1)


def test_clusters_keep_exact_coordinates():
    big = 10**30
    points = [Point(big, Fraction(1, 3)), Point(big + 1, Fraction(1, 3)), Point(-big, 0)]
    for clusters in (pypgl.maximumSpacingClusters(points, 2),
                     pypgl.kMeansClustering(points, 2),
                     pypgl.proximityClusters(points, 1),
                     pypgl.minimumDiameterBipartition(points)):
        assert clusters == [points[:2], points[2:]]
