<!-- AUTO-GENERATED from doc/raw/algorithms.md by doc/raw/doxylink.py — do not edit; edit the raw version and regenerate. -->

<img align="left" src="figures/logo.png" width="23%"/>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="figures/logotextdark.svg"/>
  <img alt="Pangolin: Plane Geometry Library" src="figures/logotext.svg" width="65%"/>
</picture>

<!-- [![Tests](https://github.com/gfonsecabr/pgl/actions/workflows/tests.yml/badge.svg)](https://github.com/gfonsecabr/pgl/actions/workflows/tests.yml)
[![Standard](https://img.shields.io/badge/C%2B%2B-20/23/26-rgb(10,66,158).svg)](https://en.wikipedia.org/wiki/C%2B%2B#Standardization) -->
[![License](https://img.shields.io/badge/license-MIT-rgb(216,134,42).svg)](https://opensource.org/licenses/MIT)
<!-- [![Benchmarks](https://img.shields.io/badge/benchmarks-online-rgb(21,153,135).svg)](https://gfonsecabr.github.io/pgl/benchmarks/index.html) -->

## Algorithms

The algorithms are module-level functions ([`pgl.convexHull(points)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a3999bfdf73609b7ec708a4882fcaea2f "Computes the convex hull of a point container."), not a
method on a shape). Every one of them takes a plain Python list — of [`Point`](https://gfonsecabr.github.io/pgl/structpgl_1_1Point.html "Two-dimensional point with optional label payload.") or
of [`Segment`](https://gfonsecabr.github.io/pgl/structpgl_1_1Segment.html "Unoriented closed segment between two endpoints plus optional segment label.") — and, like the shapes, computes exactly.

### Intersection of Line Segments

Given a list of $n$ segments, these functions report the pairs that meet.
*Intersecting* means the two segments share at least one point; *crossing* is the
stricter relation where each one passes from one side of the other to the other
side (a shared endpoint, or a collinear overlap, intersects but does not cross).
Between the two, the *interiors* of two segments intersect when they cross or
when they overlap along a stretch of positive length — exactly
`a.interiorsIntersect(b)` — so two segments that merely touch do not count.

The reporting functions return a list of pairs, each pair a list of the two
[`Segment`](https://gfonsecabr.github.io/pgl/structpgl_1_1Segment.html "Unoriented closed segment between two endpoints plus optional segment label.") objects involved.

- [`findIntersections(segments)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#adcd493466342b027a48fe7bf0718434b "Finds all intersecting segment pairs."): All intersecting pairs. Runs in
  $O((n+k) \log n)$ time for $k$ reported pairs.

- [`findCrossings(segments)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#abf691f267558aaeea543045e723d292e "Finds all proper crossing segment pairs."): All crossing pairs, in the same
  $O((n+k) \log n)$ time.

- [`findInteriorIntersections(segments)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#afa45af9bbf50aeb1be08b8eabcae4679 "Finds all segment pairs whose relative interiors intersect."): All pairs whose interiors intersect —
  the crossing pairs plus the pairs overlapping along a segment of positive
  length — in the same $O((n+k) \log n)$ time.

- [`detectIntersections(segments)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#adea0ebb84e7d7ada3ae27ae23ea116bc "Detects whether any two segments intersect.") / [`detectCrossings(segments)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#ade9af54c89044d728daf207e9c534759 "Detects whether any two segments properly cross.") /
  [`detectInteriorIntersections(segments)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a33953e6d8ed9058ea92baf93e65e47cc "Detects whether the relative interiors of any two segments intersect."): Return `True` as soon as one such
  pair exists, in $O(n \log n)$ time, without reporting it.

No algorithm has to be chosen: each function samples its input and picks
between a scan over bounding boxes and the Bentley-Ottmann sweep line,
abandoning the scan for the sweep should it grow more expensive, so the bounds
above hold whichever runs. The pairs come back in the same order either way.

```python
segments = [pgl.Segment(0, 0, 4, 4), pgl.Segment(0, 4, 4, 0), pgl.Segment(5, 0, 6, 0)]
for a, b in pgl.findIntersections(segments):
    print(a, "meets", b, "at", a.intersection(b))
# Output: (0,0)--(4,4) meets (0,4)--(4,0) at (2,2)
print(pgl.detectCrossings(segments))
# Output: True
```

All of them report one pair per two positions of the list that meet, so every
function returns the same pairs as testing every pair of positions with the
matching predicate, in some order. A
segment given several times counts once per copy: its copies intersect each other
(they never cross), and each copy is paired with every segment it meets. A
zero-length segment is a point — it intersects the segments passing through it,
crosses none, and is never paired with itself.

These functions use the same predicate conventions documented in
[Predicates](shape_methods.md#predicates).

### Convex hull

- [`convexHull(points)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a3999bfdf73609b7ec708a4882fcaea2f "Computes the convex hull of a point container."): Returns the list of hull vertices in counterclockwise
  order, starting from the smallest (leftmost, breaking ties by lowest) point.
  Complexity $O(n \log n)$ for $n$ input points.

- [`convexHullExtended(points)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#ace788332cf5ee8db888decfb08383cda "Computes the convex hull of a point container."): Returns the hull in the same order, but keeps the
  input points that lie in the interior of a hull edge instead of dropping them.
  Complexity $O(n \log n)$.

- [`convexLayers(points)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a86d5e5dccfd4f3c5b084f9bf3135e8cb "Computes the convex layers of a point container."): Returns the convex layers ("onion peeling"),
  outermost first. Each layer is every remaining point on the boundary of the
  hull — vertices and points inside hull edges alike — counterclockwise from its
  smallest point, as [`convexHullExtended`](https://gfonsecabr.github.io/pgl/namespacepgl.html#ace788332cf5ee8db888decfb08383cda "Computes the convex hull of a point container.") returns it; the next layer is the same
  for the points left once it is removed. Coincident points count once.
  Complexity $O(n \log n + nL)$ for $L$ layers.

To get the hull as a shape rather than as a list of points, construct a
[`Convex`](shapes.md#convex) directly: `pgl.Convex(points)` computes the hull.
Every bounded shape also carries its own [`convexHull()`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a3999bfdf73609b7ec708a4882fcaea2f "Computes the convex hull of a point container."), which answers a
[`Convex`](https://gfonsecabr.github.io/pgl/structpgl_1_1Convex.html "Closed convex polygon stored by its vertices.") covering the same points — see
[shape methods](shape_methods.md#convex-hull).

### Smallest enclosing disk

- [`smallestEnclosingDisk(points)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#ac8734297c4d99750062ee028e743d0d0 "Computes the smallest closed disk containing a set of points."): Returns the unique smallest closed
  [`Disk`](shapes.md#disk) containing every given point, by a randomized
  incremental algorithm in expected $O(n)$ time. Constructing a disk supported by
  two points halves a coordinate, which stays exact here, so the center and the
  squared radius come back exact whatever the input. Raises for an empty list.

```python
corners = [pgl.Point(0,0), pgl.Point(4,0), pgl.Point(4,4), pgl.Point(0,4)]
disk = pgl.smallestEnclosingDisk(corners)
print(disk.center(), disk.squaredRadius())
# Output: (2,2) 8
```

The order of the points does not affect the answer, and neither does anything
else: the randomization is seeded the same way every run, so the same input
gives the identical disk.

### Smallest enclosing shapes of a convex hull

Both of these read a *convex* boundary, so they live on
[`Convex`](shapes.md#convex) rather than being free functions. Any other shape
reaches them through its own [`convexHull()`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a3999bfdf73609b7ec708a4882fcaea2f "Computes the convex hull of a point container."), whose enclosing shapes are its own.

- [`Convex.smallestEnclosingDisk()`](https://gfonsecabr.github.io/pgl/namespacepgl.html#ac8734297c4d99750062ee028e743d0d0 "Computes the smallest closed disk containing a set of points."): The same disk [`smallestEnclosingDisk`](https://gfonsecabr.github.io/pgl/namespacepgl.html#ac8734297c4d99750062ee028e743d0d0 "Computes the smallest closed disk containing a set of points.") gives
  for the hull's vertices. Worth preferring once a hull is at hand, since it has
  already discarded the interior points.

- `Convex.smallestEnclosingRectangle()`: The smallest-**area** enclosing
  rectangle, at whatever angle that turns out to be — so it comes back as a
  [`HalfplaneIntersection`](shapes.md#halfplane-intersection) of four
  half-planes and not as a [`Rectangle`](shapes.md#rectangle), which is
  axis-aligned by definition. By rotating calipers, linear in the hull's
  vertices. Its corners are generally fractional even for integer input, which
  the exact rationals carry without rounding, while its four supporting lines
  stay in the input's own coordinates.

```python
diamond = pgl.Convex([0,4, 4,0, 8,4, 4,8])
print(diamond.smallestEnclosingRectangle().area(), diamond.bbox().area())
# Output: 32 64
```

- `Convex.smallestEnclosingSlab()`: The narrowest strip between two parallel
  supporting lines — the *width* of the hull, and the other half of the
  rotating-calipers pair whose first half is `diameter()`. It comes back as a
  [`HalfplaneIntersection`](shapes.md#halfplane-intersection) of two half-planes
  for the same reason the rectangle does: both lines are exact — one flush with
  an edge, one through the vertex farthest from it — while the distance between
  them divides by an edge length and takes a square root. The slab is unbounded,
  so it has no `bbox()` and no corners to ask for.

- `Convex.squaredMinimumWidth()` / `Convex.minimumWidth()`: That distance,
  squared and exact, or plain and approximate. The width itself is generally
  irrational; its square is a `Fraction`, so it is the form to compare against a
  threshold or between hulls — fitting through a gap of width `w` is
  `squaredMinimumWidth() <= w * w`, decided without a square root. A hull of
  fewer than three vertices has no width to minimize: the width is zero and the
  slab is the hull's own region.

```python
strip = pgl.Convex([0,0, 4,2, 3,4, -1,2])
print(strip.squaredMinimumWidth(), strip.bbox().width(), strip.bbox().height())
# Output: 5 5 4
```

### Empty polygons of a point set

A polygon is *empty* with respect to a point set when its vertices belong to the
set and no other point of the set lies in the closed polygon — a point on an
edge blocks it exactly as much as one inside. Only non-degenerate polygons
count: three collinear points are no empty triangle, and every vertex of an
empty quadrilateral is a proper corner rather than a straight angle. Every
function reads its input as a *set*, so coincident points count once.

- [`findEmptyTriangles(points)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#ac541e0413961f391411afff9d36d4ee0 "Returns every empty triangle of points with p as a vertex."): Returns every empty
  [`Triangle`](shapes.md#triangle), in $O(n^2 \log n + k)$ time for `n`
  distinct points and `k` triangles.

- [`findEmptyQuadrilaterals(points)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a16982e263323062570ae38926118c12e "Returns every empty quadrilateral of points with p as a vertex."): Returns every empty quadrilateral as a
  [`Polygon`](shapes.md#polygon) — simple, and possibly non-convex.

- [`findEmptyConvexQuadrilaterals(points)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a3dc3ad5fd96f1cd8aacb0e1301d5acb9 "Returns every empty convex quadrilateral of points with p as a vertex."): Returns the convex ones only, as
  [`Convex`](shapes.md#convex).

Each of the three also takes a second argument narrowing what is reported, which
is much cheaper than filtering the full answer:

- a [`Point`](https://gfonsecabr.github.io/pgl/structpgl_1_1Point.html "Two-dimensional point with optional label payload."), reporting only the polygons with it as a **vertex**. It need not be
  one of the points; it is treated as one of them.

- a [`Segment`](shapes.md#segment) or
  [`OrientedSegment`](shapes.md#oriented-segment), reporting only the polygons
  with it as a **side** (for a triangle) or an inside **diagonal** (for a
  quadrilateral). Its endpoints are likewise treated as points of the set. A
  point of the set lying inside the segment blocks every polygon through it, and
  a zero-length segment has none.

```python
points = [pgl.Point(0,0), pgl.Point(4,0), pgl.Point(4,4), pgl.Point(0,4), pgl.Point(1,1)]
print(len(pgl.findEmptyTriangles(points)))
# Output: 6
print(len(pgl.findEmptyQuadrilaterals(points)),
      len(pgl.findEmptyConvexQuadrilaterals(points)))
# Output: 4 1
```

The interior point blocks the square itself, which leaves three non-convex
quadrilaterals and one convex one.

The largest empty convex polygon is a single answer rather than a list:

- [`maximumAreaEmptyConvex(points)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a0890398871a63de505ef0dce272820f1 "Returns an empty convex polygon of points with the largest area."): Returns an empty convex polygon of `points`
  with the largest area, as a [`Convex`](shapes.md#convex). When no three points
  are non-collinear it returns the longest empty segment instead — two
  consecutive points along their line, as a two-vertex [`Convex`](https://gfonsecabr.github.io/pgl/structpgl_1_1Convex.html "Closed convex polygon stored by its vertices.") (one vertex for a
  single point, none for none). Complexity $O(n^3)$ time and $O(n^2)$ space.

- [`maximumVerticesEmptyConvex(points)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a58cc7c7046c01c535ce3aaa8b45d5096 "Returns an empty convex polygon of points with the most vertices."): The same for the most vertices.
  Complexity $O(n^3)$ time and $O(n^2)$ space.

```python
points = [pgl.Point(1,1), pgl.Point(1,5), pgl.Point(2,4), pgl.Point(2,5), pgl.Point(5,2)]
print(pgl.maximumAreaEmptyConvex(points).area(),
      len(pgl.maximumVerticesEmptyConvex(points)))
# Output: 11/2 4
```

### Closest pair of points

- [`closestPair(points)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a9d03d057595b9229d8cc245045ce4df4 "Computes a closest pair of points by divide and conquer."): Returns a [`Segment`](shapes.md#segment) joining two of
  the given points at minimum distance from each other, by divide and conquer in
  $O(n \log n)$. Only squared distances are compared, so the
  answer is exact; ties are broken arbitrarily. Needs at least two points.

### Clustering

Each function takes a list `V` of $n$ points and returns its clusters as a
`list[list[Point]]`: a partition of `V`, the clusters largest first (clusters of
equal size in the order of their first points) and the points of each in input
order. Repeated points count separately, so a point appearing twice in `V`
appears twice in the result. Squared distances are compared exactly, and ties
between equally good partitions are broken arbitrarily.

- [`maximumSpacingClusters(V, k)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a6f53a8eee2f16fcacab20873be827ae0 "Partitions points into k clusters that are as far apart as possible.") returns the `k` clusters that maximize the
  smallest distance between points in different clusters — the partition
  single-linkage clustering reaches at `k` clusters. Raises `ValueError` unless
  $1 \le k \le n$. Complexity: the construction time of the Delaunay
  triangulation of `V` plus $O(n \log n)$.

- [`proximityClusters(V, squaredThreshold)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a49e3e92cd33063c9269d7012eb7f00a6 "Partitions points into the clusters of points chained by short steps.") returns the connected components of
  the graph joining every two points at squared distance at most
  `squaredThreshold`; a point with nothing that close is a cluster of its own.
  The threshold is an exact number like a coordinate, and is inclusive, so
  repeated points share a cluster from a threshold of 0 up. Complexity: the
  construction time of the Delaunay triangulation of `V` plus $O(n \log n)$.

- [`minimumDiameterBipartition(V)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a5379faa2af2c954eb70c643392c9c304 "Splits points into two clusters minimizing the larger diameter.") returns two clusters minimizing the larger of
  their diameters; one cluster for a single point, none for an empty `V`.
  Complexity $O(n^2)$ time and $O(n)$ space.

- [`kMeansClustering(V, k, seed=None)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a6c1a67eeeb2f0f5b3f07d6d5382148ba "Partitions points into k clusters by Lloyd's k-means iteration.") returns `k` non-empty clusters such that
  no point is strictly closer to another cluster's centroid than to its own: a
  fixed point of Lloyd's iteration from k-means++ seeding, which need not
  minimize the sum of squared distances to the centroids. The centroids are
  compared exactly, so the iteration provably stops at such a fixed point. With
  `seed=None` the seeding uses a fixed seed, so the same input always yields the
  same clusters; an integer `seed` between 0 and $2^{32} - 1$ draws it from a
  Mersenne Twister seeded with that value instead, and different seeds may reach
  different fixed points. Raises `ValueError` unless $k \ge 1$ and `V` holds at
  least `k` distinct points. Complexity $O(nk)$ time per round; the number of
  rounds can be exponential in $n$.

```python
V = [pgl.Point(0,0), pgl.Point(1,0), pgl.Point(0,1), pgl.Point(10,10), pgl.Point(11,10), pgl.Point(30,0)]
print(pgl.maximumSpacingClusters(V, 3))
print(pgl.proximityClusters(V, 2))
print(pgl.minimumDiameterBipartition(V))
# Output: [[(0,0), (1,0), (0,1)], [(10,10), (11,10)], [(30,0)]]
#         [[(0,0), (1,0), (0,1)], [(10,10), (11,10)], [(30,0)]]
#         [[(0,0), (1,0), (0,1), (10,10), (11,10)], [(30,0)]]
```

### Tukey depth

The Tukey depth of a point `q` with respect to a list `V` of $n$ points is the
fewest points of `V` in a closed half-plane containing `q`. Repeated points
count separately. Everything is decided by exact sign tests, and every boundary
line of a depth region passes through two points of `V`, so the regions and the
median are exact.

- [`tukeyDepth(V, q)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#afd237c37927d07053737f6da249f87ea "Returns the Tukey depth of a point with respect to a point set: the fewest points of the set in a closed half-plane containing it.") returns the depth of `q`, between 0 and $n$; copies of `q`
  in `V` count for every half-plane. Complexity $O(n \log n)$.

- [`tukeyRegion(V, k)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a878e4f19e2e1bb8826558e11b861d9d4 "Returns the region of points of Tukey depth at least k with respect to a point set.") returns the points of depth at least `k` as a
  [`HalfplaneIntersection`](https://gfonsecabr.github.io/pgl/structpgl_1_1HalfplaneIntersection.html "Intersection of closed half-planes; convex but possibly unbounded or empty."): the whole plane for `k = 0`, the convex hull of `V`
  for `k = 1`, and empty when `k` exceeds every depth. It may be a single point
  or a segment. Complexity $O(n k^{1/3} \log^2 n)$ time and $O(n k^{1/3})$
  space when no point of `V` repeats, and $O(n^2 \log^2 n)$ time and $O(n^2)$
  space otherwise.

- [`tukeyRegion(V)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a878e4f19e2e1bb8826558e11b861d9d4 "Returns the region of points of Tukey depth at least k with respect to a point set.") returns the deepest region: the points whose depth is the
  largest, as a [`HalfplaneIntersection`](https://gfonsecabr.github.io/pgl/structpgl_1_1HalfplaneIntersection.html "Intersection of closed half-planes; convex but possibly unbounded or empty.") like [`tukeyRegion(V, k)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a878e4f19e2e1bb8826558e11b861d9d4 "Returns the region of points of Tukey depth at least k with respect to a point set."). It may be a
  polygon, a segment or a point, and is the whole plane for an empty `V`.
  Complexity $O(n^{4/3} \log^3 n)$ time and $O(n^{4/3})$ space when no point of
  `V` repeats, and $O(n^2 \log^3 n)$ time and $O(n^2)$ space otherwise.

- [`tukeyMedian(V)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#ac35d5443d209b3cd0a780a122a0d7024 "Returns the Tukey median of a point set: the centroid of the region of its deepest points.") returns the Tukey median, the centroid of the deepest region
  — of its area, its midpoint or the point itself, as that region is a polygon,
  a segment or a point. Raises `ValueError` for an empty `V`. Same complexity as
  [`tukeyRegion(V)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a878e4f19e2e1bb8826558e11b861d9d4 "Returns the region of points of Tukey depth at least k with respect to a point set.").

```python
V = [pgl.Point(0,0), pgl.Point(6,0), pgl.Point(6,6), pgl.Point(0,6), pgl.Point(3,1), pgl.Point(3,5)]
print(pgl.tukeyDepth(V, pgl.Point(3,3)), pgl.tukeyDepth(V, pgl.Point(1,3)))
print(pgl.tukeyRegion(V, 2).vertices())
print(pgl.tukeyRegion(V).samePointSet(pgl.Point(3,3)), pgl.tukeyMedian(V))
# Output: 3 1
#         [(21/5,3), (3,5), (9/5,3), (3,1)]
#         True (3,3)
```

### Voronoi and power diagrams

Each of these returns an unbounded [arrangement](data_structures.md#arrangement)
whose every face is labeled with the sites that own it, so locating a query and
reading the label *is* the nearest-site query:
`diagram.label(diagram.locateFace(q))`. The construction is exact — the diagram's
vertices are rational — and the edge labels are default-constructed and carry no
meaning. On a diagram edge or vertex the query ties, and `locateFace` picks one
of the tied faces by its infinitesimal-perturbation rule; `locateCell`, followed
by the faces around the cell it returns, recovers every tied answer.

- [`voronoiDiagram(sites)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#aeb98a9d64f98d4ae526d5ef3380ccdef "Computes the Voronoi diagram of a set of points.") returns the Voronoi diagram of a list of points as an [`Arrangement`](data_structures.md#arrangement), every face labeled with the one site nearest to it. It is the dual of the Delaunay triangulation and is computed that way, in the time of that triangulation plus $O(n \log n)$ for sites in general position; a caller already holding a `Triangulation` of the same points can call its own `voronoiDiagram()` instead. Sites that all lie on one line have no dual to borrow and are sorted along it instead, in $O(n \log n)$, the diagram being the parallel slabs between the bisectors of consecutive sites. Repeated sites share a cell, which carries one of them. Raises `ValueError` for an empty list.

- [`voronoiDiagram(sites, k)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#aeb98a9d64f98d4ae526d5ef3380ccdef "Computes the Voronoi diagram of a set of points.") returns the order-$k$ diagram as a [`PointListArrangement`](https://gfonsecabr.github.io/pgl/classpgl_1_1Arrangement.html "The planar subdivision induced by a set of one-dimensional shapes."): each face is labeled with the **list** of the $k$ sites nearest to it, in their order in `sites`. A face is the region where one set of $k$ sites is nearer than every other site, and neighboring faces differ by a single swap; empty cells never appear, so there are far fewer faces than $k$-element subsets. The orders are built one on top of the next by Lee's refinement. Sites that all lie on one line are sorted along it instead — the $k$ nearest are then always $k$ consecutive sites, and the diagram is the slabs where one run hands over to the next — in $O(n \log n + (n - k + 1)\, k \log k)$. Repeated sites not all on one line have no refinement to take and fall back to cutting every bisector against every site. `k` must be between 1 and `len(sites)`, and `k = 1` still answers a [`PointListArrangement`](https://gfonsecabr.github.io/pgl/classpgl_1_1Arrangement.html "The planar subdivision induced by a set of one-dimensional shapes."), of one-element lists.

- [`farthestVoronoiDiagram(sites)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a01c60abce6e81ebe1a135f58055623f1 "Computes the farthest-point Voronoi diagram of a set of points.") returns the farthest-point Voronoi diagram as an [`Arrangement`](https://gfonsecabr.github.io/pgl/classpgl_1_1Arrangement.html "The planar subdivision induced by a set of one-dimensional shapes."), every face labeled with the one site **farthest** from it. Only a vertex of the convex hull owns a cell — a site the hull contains is strictly farthest nowhere — and every cell is unbounded, so the diagram is a tree of segments and rays with no bounded face. $O(n \log n + h^3)$ for $h$ hull vertices.

- [`powerDiagram(disks)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a919d0117ac634be589de6ab56049902b "Computes the power diagram of a set of disks.") is the Voronoi diagram of a list of [`Disk`](shapes.md#disk)s under the power distance $|x - c|^2 - r^2$, returned as a `DiskArrangement` whose faces carry the disk that owns them. Its cells are still convex, but a disk its neighbors swallow owns no cell at all and a disk's center may fall outside its own cell; disks of equal radius give the Voronoi diagram of their centers. Only squared radii are used, so it is exact even for a disk through three points, whose radius is irrational. $O(n^3 \log n)$.

- [`powerDiagram(disks, k)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a919d0117ac634be589de6ab56049902b "Computes the power diagram of a set of disks.") is the order-$k$ power diagram, a [`DiskListArrangement`](https://gfonsecabr.github.io/pgl/classpgl_1_1Arrangement.html "The planar subdivision induced by a set of one-dimensional shapes.") whose faces carry the list of the $k$ disks of least power, in their order in `disks`, built by cutting every radical axis against every site.

```python
sites = [pgl.Point(0,0), pgl.Point(6,0), pgl.Point(3,5), pgl.Point(8,6)]
q = pgl.Point(4,2)
nearest = pgl.voronoiDiagram(sites)
two = pgl.voronoiDiagram(sites, 2)
far = pgl.farthestVoronoiDiagram(sites)
print(nearest.label(nearest.locateFace(q)), two.label(two.locateFace(q)), far.label(far.locateFace(q)))
# Output: (6,0) [(6,0), (3,5)] (8,6)
```

### Visibility

[`Polygon`](shapes.md#polygon), [`PolygonWithHoles`](shapes.md#polygon-with-holes)
and [`Triangulation`](data_structures.md#triangulation) each answer the same six
visibility questions, all by *triangular expansion*: the domain is triangulated
once, then each vertex or query point runs a single traversal of the mesh
carrying a cone of still-unobstructed directions that every crossed diagonal
clips, at a cost proportional to the part of the domain that vertex actually
sees.

Sight is stopped by the boundary of the domain and, on a triangulation, by every
constrained edge as well — so `poly.triangulation(walls).visibilityGraph()` is
visibility inside `poly` among the segment obstacles `walls`.

Three of them return a [`Graph`](data_structures.md#graph) on the domain's
vertices:

- `visibilityGraph()`: joins two vertices $a, b$ when the segment $ab$ stays
  inside the domain, even if it touches the boundary along the way.
- `clearVisibilityGraph()`: the strict reading — the segment must not meet the
  boundary except at $a$ and $b$. Always a subgraph of `visibilityGraph()`. A
  degenerate domain has no interior, so its vertices come back with no edges.
- `reducedVisibilityGraph()`: the subgraph a shortest path can bend along, namely
  the edges tangent to the obstacles at both ends. What survives is the boundary
  edges and the bitangents between reflex corners, which is far sparser.

The other three answer for one query point in the domain, which need not be a
vertex:

- `visibleVertices(q)`: the domain's vertices visible from `q`, under
  `visibilityGraph()`'s convention, counterclockwise around `q` starting from the
  lexicographically smallest. This is what joins a query point to
  `reducedVisibilityGraph()`.
- `clearlyVisibleVertices(q)`: the strict counterpart, always a subset.
- `regularizedVisiblePolygon(q)`: the *region* visible from `q`, as a
  [`Polygon`](shapes.md#polygon) — every point reachable by a segment that stays
  in the domain and crosses no wall. It is star-shaped about `q`, hence simply
  connected, so one polygon holds it however many holes the domain has.
  *Regularized* means the closure of the interior, so a sightline running along a
  wall or slipping through a vertex into a part beyond contributes nothing: what
  comes back always bounds area. Its vertices are the domain's own together with
  the *window* ends where a sightline past a reflex corner lands on a farther
  edge.

```python
room = pgl.PolygonWithHoles(outer, holes)
graph = room.reducedVisibilityGraph()
for w in room.visibleVertices(source):
    graph.addEdge(source, w)                 # and the same for the target
path = graph.shortestPath(source, target, lambda a, b: a.distance(b))
```

### Boolean operations, Minkowski sums and erosions

Both families are documented under
[shape methods](shape_methods.md#boolean-operations). One free function belongs
here:

- [`regularizedUnionOf(shapes, simple_boundaries=False)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#ae72efa38504e74942758d2d4fb78ffcd "The regularized union of arbitrarily many shapes, as a set of regions."): Returns the regularized
  union of every given shape as one [`PolygonSet`](shapes.md#polygon-set),
  settled by a single arrangement over all their boundaries — where uniting them
  one at a time would build one arrangement per step and re-triangulate
  everything accumulated so far. The list must be homogeneous, and may hold any
  one of the six bounded region types — [`Triangle`](https://gfonsecabr.github.io/pgl/structpgl_1_1Triangle.html "Closed triangle stored by three vertices."), [`Rectangle`](https://gfonsecabr.github.io/pgl/structpgl_1_1Rectangle.html "Axis-aligned rectangle stored by minimum and maximum corners."), [`Convex`](https://gfonsecabr.github.io/pgl/structpgl_1_1Convex.html "Closed convex polygon stored by its vertices."),
  [`Polygon`](https://gfonsecabr.github.io/pgl/structpgl_1_1Polygon.html "Closed simple polygon stored by its vertices."), [`PolygonWithHoles`](https://gfonsecabr.github.io/pgl/structpgl_1_1PolygonWithHoles.html "Closed region bounded by one outer simple polygon minus disjoint polygonal holes.") or [`PolygonSet`](https://gfonsecabr.github.io/pgl/structpgl_1_1PolygonSet.html "Set of closed regions with pairwise disjoint interiors."); a set contributes its
  components. Set `simple_boundaries` when no piece has two boundary edges
  overlapping each other (always true of a [`Triangle`](https://gfonsecabr.github.io/pgl/structpgl_1_1Triangle.html "Closed triangle stored by three vertices."), a [`Rectangle`](https://gfonsecabr.github.io/pgl/structpgl_1_1Rectangle.html "Axis-aligned rectangle stored by minimum and maximum corners.") and a
  [`Convex`](https://gfonsecabr.github.io/pgl/structpgl_1_1Convex.html "Closed convex polygon stored by its vertices."), true of a [`Polygon`](https://gfonsecabr.github.io/pgl/structpgl_1_1Polygon.html "Closed simple polygon stored by its vertices.") that meets its simplicity precondition, and true
  of a [`PolygonWithHoles`](https://gfonsecabr.github.io/pgl/structpgl_1_1PolygonWithHoles.html "Closed region bounded by one outer simple polygon minus disjoint polygonal holes.") exactly when it carries no slit) to take the faster
  face-classification path.

### Sorting points

All five of these reorder the Python list you pass **in place** and return
`None`, like `list.sort` does.

- [`sortPoints(points)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a337d89a430f1eaa7dcdb19286ca4b896 "Sorts points in place, lexicographically by (x, y)."): Reorders `points` lexicographically by $(x, y)$. Points
  sharing both coordinates tie, and which comes first is unspecified.
  Complexity $O(n \log n)$.

- [`sortDistinctPoints(points)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a02c08dacc7b95a0081f1fb7484ebee8d "Sorts points in place lexicographically and drops the duplicates."): [`sortPoints(points)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a337d89a430f1eaa7dcdb19286ca4b896 "Sorts points in place, lexicographically by (x, y).") followed by dropping every
  point whose coordinates repeat the one before it, so the survivors are
  distinct. This is the one of the five that **shortens** the list.
  Complexity $O(n \log n)$.

- [`sortAround(points, p)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#aab7826153f78fb8c4468ad851564fd8f "Sorts points counterclockwise around a center point."): Reorders `points` counterclockwise around the center
  `p`, starting from the lexicographically smallest point and breaking ties by
  putting farther points first. When `p` lies strictly inside the convex hull of
  `points`, connecting the result in order traces a simple star-shaped polygon
  whose kernel contains `p` — that hypothesis is what keeps every gap between
  consecutive directions under half a turn, and with `p` outside the hull no
  order at all can satisfy the conclusion, a polygon lying inside the hull of
  its own vertices. Relies only on exact orientation and squared-distance
  comparisons. Complexity $O(n \log n)$.

- [`sortAlong(points, d)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#af96458ee5c7d73cbc80a22f70af8c0a6 "Sorts points in place along a direction vector."): Reorders `points` by increasing projection onto the
  direction `d` — a [`Point`](https://gfonsecabr.github.io/pgl/structpgl_1_1Point.html "Two-dimensional point with optional label payload.") read as a vector, or an
  [`OrientedSegment`](shapes.md#oriented-segment),
  [`OrientedLine`](shapes.md#oriented-line) or [`Ray`](shapes.md#ray), whose
  direction runs from source to target wherever the shape lies. Points tied on a
  line perpendicular to `d` come in increasing order along `d` turned a quarter
  counterclockwise, so `d = Point(1, 0)` gives the order of [`sortPoints`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a337d89a430f1eaa7dcdb19286ca4b896 "Sorts points in place, lexicographically by (x, y)."). Points
  sharing both coordinates tie, and which comes first is unspecified. A zero `d`,
  or a shape whose source and target coincide, raises `PreconditionError`.
  Relies only on exact dot and cross product signs. Complexity $O(n \log n)$.

- [`hilbertSort(points)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a57def78cd131e9c518e478cafe93e137 "Sorts points along a Hilbert space-filling curve."): Reorders `points` along a Hilbert space-filling curve,
  so points close in the plane stay close in the sequence — a useful
  preprocessing step for incremental algorithms such as
  [`Triangulation.insertDelaunay`](data_structures.md#triangulation). Uses only
  coordinate comparisons.

```python
points = [pgl.Point(1, 1), pgl.Point(-1, 1), pgl.Point(0, -1)]
pgl.sortAround(points, pgl.Point(0, 0))
print(points)
# Output: [(-1,1), (0,-1), (1,1)]

points = [pgl.Point(1, 1), pgl.Point(-1, 1), pgl.Point(1, 1)]
pgl.sortDistinctPoints(points)
print(points)
# Output: [(-1,1), (1,1)]
```

### Polyominoes

- [`polyominoes(size)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a9008f6bc68cdaae01e41b0e572127a43 "Enumerates the free polyominoes of a given size as polygons."): Returns one [`Polygon`](shapes.md#polygon) per free
  polyomino of `size` cells (counted up to translation, rotation, and
  reflection). Each polygon traces the polyomino boundary with small
  non-negative integer coordinates. Polyominoes that enclose a hole (possible
  from seven cells onward) are omitted, since their boundary is not a simple
  polygon.

- [`polyominoes(n1, n2)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a9008f6bc68cdaae01e41b0e572127a43 "Enumerates the free polyominoes of a given size as polygons."): Returns the free polyominoes of every size in
  `[n1, n2]`, smallest first.

- [`polyominoesUpTo(n)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#ab11fd9fab1a04d2a326acb61c619e822 "Enumerates the free polyominoes of every size from 1 to n."): Returns the free polyominoes of every size from `1` to

- [`polyominoRegions(size)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#ac6b73b7ed31a9544846662b7726f1fb3 "Enumerates the free polyominoes of a given size as regions.") returns one [`PolygonWithHoles`](shapes.md#polygon-with-holes) per free polyomino of `size` cells, omitting **none** of them: a region can represent one that encloses a hole, where a polygon cannot, since such a boundary is not a simple polygon. So these are the full free-polyomino counts — 108 at size seven, where `polyominoes` returns 107, and 369 at size eight against 363. Each region has small non-negative integer coordinates, canonical rings, and area equal to the cell count.

  A hole may touch the outer boundary at a single point — two diagonally opposite cells pinch the hole shut against the outside, as in the smallest holed polyomino — which `isValid()` accepts. Such a point is in the region but has no region interior around it.

- [`polyominoRegions(min_size, max_size)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#ac6b73b7ed31a9544846662b7726f1fb3 "Enumerates the free polyominoes of a given size as regions.") and [`polyominoRegionsUpTo(n)`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a9e59554fb52a45324cc9e7e558be8709 "Enumerates the free polyominoes of every size from 1 to n as regions.") mirror the two [`polyominoes`](https://gfonsecabr.github.io/pgl/namespacepgl.html#a9008f6bc68cdaae01e41b0e572127a43 "Enumerates the free polyominoes of a given size as polygons.") range overloads.
  `n`, smallest first.

```python
print(len(pgl.polyominoes(5)))   # the 12 pentominoes
# Output: 12
```
