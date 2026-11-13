"""Clusters one point set four ways and draws the results side by side.

The Python port of pgl's `examples/example_clustering.cpp`.

The points form two round blobs, a small tight one, a long arc made of evenly
spaced points, and a few stragglers. Each panel colors the clusters one function
returns and shades their convex hulls:

 - maximumSpacingClusters(V, 7) keeps the 7 groups farthest apart: the four
   groups and the three stragglers. It follows the arc around its bend, since
   no gap along it is as wide as the gaps between the groups.
 - kMeansClustering(V, 4) looks for compact groups around their centroids
   instead, so it cuts the arc in two and hands the small blob and the
   stragglers to whichever centroid is nearest.
 - proximityClusters(V, 36) links every two points at distance at most 6; a
   straggler with nothing that close stays alone.
 - minimumDiameterBipartition(V) splits the set into the two halves whose
   larger diameter is as small as possible.

Squared distances of integer points are compared exactly, so none of the
results depend on rounding.

Output: example_clustering.svg
"""

import math
import random

import pypgl as pgl

COLORS = [
    "#2563eb", "#dc2626", "#16a34a", "#d97706", "#9333ea", "#0891b2", "#db2777",
]


def lround(x):
    """Round half away from zero, as C's lround does (Python's round() is
    half to even)."""
    return math.floor(x + 0.5) if x >= 0 else -math.floor(-x + 0.5)


def add_blob(points, rng, center, sigma, n):
    """Appends n points drawn from a round normal distribution, rounded to integers."""
    for _ in range(n):
        points.append(pgl.Point(center.x() + lround(rng.gauss(0.0, sigma)),
                                center.y() + lround(rng.gauss(0.0, sigma))))


def add_arc(points, center, radius, n):
    """Appends n points evenly spaced along the lower half of a circle."""
    for i in range(n):
        angle = math.pi + math.pi * i / (n - 1)
        points.append(pgl.Point(center.x() + lround(radius * math.cos(angle)),
                                center.y() + lround(radius * math.sin(angle))))


def draw_panel(canvas, clusters, offset, title):
    """Draws one panel: each cluster's hull and points in its own color, shifted
    by offset, with a title above."""
    for i, cluster in enumerate(clusters):
        # A cluster of one point is drawn grey: it has nothing close to it.
        color = "#94a3b8" if len(cluster) == 1 else COLORS[i % len(COLORS)]
        shifted = [p + offset for p in cluster]
        canvas.stroke(color).fill(color).fillOpacity("15%").draw(pgl.Convex(shifted))
        canvas.fillOpacity("100%").stroke("white").draw(shifted)
    canvas.stroke("#1e293b").draw(pgl.Text(title, offset + pgl.Point(50, 108), 7.0))


def main():
    rng = random.Random(7)  # stands in for std::mt19937(7), so the blobs differ
    points = []
    add_blob(points, rng, pgl.Point(20, 82), 5.0, 25)
    add_blob(points, rng, pgl.Point(78, 80), 6.0, 25)
    add_blob(points, rng, pgl.Point(50, 52), 2.5, 10)
    add_arc(points, pgl.Point(50, 42), 36.0, 24)
    points += [pgl.Point(48, 98), pgl.Point(4, 6), pgl.Point(97, 8)]

    spacing = pgl.maximumSpacingClusters(points, 7)
    k_means = pgl.kMeansClustering(points, 4)
    proximity = pgl.proximityClusters(points, 36)
    bipartition = pgl.minimumDiameterBipartition(points)

    canvas = pgl.Canvas()
    canvas.pointRadius("4")
    draw_panel(canvas, spacing, pgl.Point(0, 130), "maximumSpacingClusters(V, 7)")
    draw_panel(canvas, k_means, pgl.Point(130, 130), "kMeansClustering(V, 4)")
    draw_panel(canvas, proximity, pgl.Point(0, 0), "proximityClusters(V, 36)")
    draw_panel(canvas, bipartition, pgl.Point(130, 0), "minimumDiameterBipartition(V)")

    canvas.writeSVG("example_clustering.svg")

    def sizes(clusters):
        return " ".join(str(len(c)) for c in clusters)

    print(f"{len(points)} points")
    print(f"maximum spacing:   {sizes(spacing)}")
    print(f"k-means:           {sizes(k_means)}")
    print(f"proximity:         {sizes(proximity)}")
    print(f"min-diameter split: {sizes(bipartition)}")
    print("wrote example_clustering.svg")


if __name__ == "__main__":
    main()
