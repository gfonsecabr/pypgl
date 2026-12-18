#include "common.h"

using namespace pypgl;

namespace {

void replace_points(nb::list points, const std::vector<Point> &sorted) {
    for (std::size_t i = 0; i < sorted.size(); ++i)
        points[i] = nb::cast(sorted[i]);
    // sortDistinctPoints() drops the coincident points, so the reordering may be
    // shorter than the list it came from; the rest are the ones it erased.
    if (sorted.size() < nb::len(points) &&
        PyList_SetSlice(points.ptr(), static_cast<Py_ssize_t>(sorted.size()),
                        static_cast<Py_ssize_t>(nb::len(points)), nullptr) != 0)
        throw nb::python_error();
}

}  // namespace

void bind_algorithms(nb::module_ &m) {
    // pgl picks the method per input (a scan over bounding boxes or the
    // Bentley-Ottmann sweep, abandoning the scan when it outgrows the sweep), so
    // the docstrings promise the bound rather than naming an algorithm. The
    // quadratic bruteForce* references moved into pgl::detail upstream and are
    // no longer bound.
    m.def("findIntersections",
          [](const std::vector<Segment> &segments) { return pgl::findIntersections(segments); },
          nb::arg("segments"),
          "Return all intersecting pairs of segments, in O((n + k) log n) time.");
    m.def("findCrossings",
          [](const std::vector<Segment> &segments) { return pgl::findCrossings(segments); },
          nb::arg("segments"),
          "Return all properly crossing pairs of segments, in O((n + k) log n) time.");
    m.def("findInteriorIntersections",
          [](const std::vector<Segment> &segments) { return pgl::findInteriorIntersections(segments); },
          nb::arg("segments"),
          "Return all pairs of segments whose relative interiors intersect (they cross, "
          "or overlap along a stretch of positive length), in O((n + k) log n) time.");
    m.def("detectIntersections",
          [](const std::vector<Segment> &segments) { return pgl::detectIntersections(segments); },
          nb::arg("segments"),
          "Whether any two segments intersect, in O(n log n) time.");
    m.def("detectCrossings",
          [](const std::vector<Segment> &segments) { return pgl::detectCrossings(segments); },
          nb::arg("segments"),
          "Whether any two segments properly cross, in O(n log n) time.");
    m.def("detectInteriorIntersections",
          [](const std::vector<Segment> &segments) { return pgl::detectInteriorIntersections(segments); },
          nb::arg("segments"),
          "Whether the relative interiors of any two segments intersect, in O(n log n) time.");

    m.def("convexHull",
          [](const std::vector<Point> &points) { return pgl::convexHull(points); },
          nb::arg("points"), "Return the extreme vertices of the convex hull in counterclockwise order.");
    m.def("convexHullExtended",
          [](const std::vector<Point> &points) { return pgl::grahamScanExtended(points); },
          nb::arg("points"),
          "Return the convex hull, retaining input points on its edge interiors.");

    m.def("convexLayers",
          [](const std::vector<Point> &points) { return pgl::convexLayers(points); },
          nb::arg("points"),
          "Return the convex layers (onion peeling), outermost first. Each layer is every "
          "remaining point on the boundary of the convex hull -- vertices and points on "
          "edge interiors alike -- counterclockwise from its lexicographically smallest "
          "point, as convexHullExtended returns it. Coincident points count once. "
          "O(n log n + nL) for L layers.");

    // The smallest closed disk containing every given point, by Welzl's
    // randomized incremental algorithm (expected linear time). pgl's warning
    // about even coordinates does not apply here: pypgl's coordinates are
    // exact rationals, so halving a coordinate never truncates.
    m.def("smallestEnclosingDisk",
          [](const std::vector<Point> &points) {
              if (points.empty())
                  throw nb::value_error(
                      "smallestEnclosingDisk() needs at least one point");
              return pgl::smallestEnclosingDisk(points);
          },
          nb::arg("points"),
          "Return the unique smallest closed Disk containing every given point.");

    // The classic divide-and-conquer closest pair. Only squared distances are
    // compared, so the answer is exact.
    m.def("closestPair",
          [](const std::vector<Point> &points) {
              if (points.size() < 2)
                  throw nb::value_error("closestPair() needs at least two points");
              return pgl::closestPair(points);
          },
          nb::arg("points"),
          "Return a Segment joining two of the given points at minimum distance from "
          "each other. O(n log n); ties are broken arbitrarily.");

    // Clustering (algorithm/clustering.hpp). Each function answers a partition
    // of the input as list[list[Point]], largest cluster first and the points
    // of each in input order, repeated points counting separately. pgl states
    // the bounds on k as PGL_ASSERTs, which would reach Python as a
    // PreconditionError; the targeted checks below name the function instead.
    // Squared distances are ERational here, so every comparison is exact.
    m.def("maximumSpacingClusters",
          [](const std::vector<Point> &points, std::size_t k) {
              if (k < 1 || k > points.size())
                  throw nb::value_error(
                      "maximumSpacingClusters() needs 1 <= k <= len(points)");
              return pgl::maximumSpacingClusters(points, k);
          },
          nb::arg("points"), nb::arg("k"),
          "Partition the points into k clusters maximizing the smallest distance "
          "between two points in different clusters: the partition single-linkage "
          "clustering reaches at k clusters. Clusters come largest first, the points "
          "of each in input order; ties between equally good partitions are broken "
          "arbitrarily. The Delaunay triangulation's time plus O(n log n).");
    m.def("proximityClusters",
          [](const std::vector<Point> &points, const Num &squaredThreshold) {
              return pgl::proximityClusters(points, squaredThreshold);
          },
          nb::arg("points"), nb::arg("squaredThreshold"),
          "Partition the points into the connected components of the graph joining "
          "every two points at squared distance at most squaredThreshold; a point with "
          "nothing that close is a cluster of its own. Clusters come largest first, the "
          "points of each in input order. The Delaunay triangulation's time plus "
          "O(n log n).");
    m.def("minimumDiameterBipartition",
          [](const std::vector<Point> &points) {
              return pgl::minimumDiameterBipartition(points);
          },
          nb::arg("points"),
          "Split the points into two clusters minimizing the larger of their "
          "diameters, largest first; one cluster for a single point and none for an "
          "empty list. Ties are broken arbitrarily. O(n^2) time, O(n) space.");
    {
        // The C++ overload taking a random-bit generator cannot take a Python
        // one, so it is spelled as a seed for a std::mt19937 -- the engine the
        // generator-free overload seeds itself, with its own fixed seed, when
        // `seed` is None.
        auto kMeans = [](const std::vector<Point> &points, std::size_t k,
                         std::optional<std::uint32_t> seed) {
            if (k < 1)
                throw nb::value_error("kMeansClustering() needs k >= 1");
            std::vector<Point> distinct(points);
            pgl::sortDistinctPoints(distinct);
            if (distinct.size() < k)
                throw nb::value_error(
                    "kMeansClustering() needs at least k distinct points");
            if (!seed)
                return pgl::kMeansClustering(points, k);
            std::mt19937 generator(*seed);
            return pgl::kMeansClustering(points, k, generator);
        };
        m.def("kMeansClustering", kMeans, nb::arg("points"), nb::arg("k"),
              nb::arg("seed") = nb::none(),
              "Partition the points into k non-empty clusters by Lloyd's k-means "
              "iteration from k-means++ seeding. The result is a fixed point: no point "
              "is strictly closer to another cluster's centroid than to its own -- a "
              "local optimum of the sum of squared distances to the centroids, not "
              "necessarily the global one. Centroids are compared exactly, so the "
              "iteration provably stops. With seed=None the seeding uses a fixed seed, "
              "so the same input always yields the same clusters; an integer seed "
              "(0 <= seed < 2**32) draws the seeding from a Mersenne Twister seeded with "
              "it. Needs k >= 1 and at least k distinct points. Clusters come largest "
              "first, the points of each in input order. O(nk) per round; the number of "
              "rounds can be exponential in n.");
    }

    // Tukey depth (algorithm/tukeydepth.hpp). Every boundary line of a depth
    // region passes through two input points, so the regions are exact
    // HalfplaneIntersections and the median an exact Point. pgl's one
    // precondition (a non-empty input for the median) is a PGL_ASSERT; the
    // targeted check below names the function instead.
    m.def("tukeyDepth",
          [](const std::vector<Point> &points, const Point &query) {
              return pgl::tukeyDepth(points, query);
          },
          nb::arg("points"), nb::arg("query"),
          "The Tukey (half-plane) depth of query: the fewest of the points in a closed "
          "half-plane containing it, between 0 and len(points). Repeated points count "
          "separately, and copies of query count for every half-plane. O(n log n).");
    m.def("tukeyRegion",
          [](const std::vector<Point> &points, std::size_t k) {
              return pgl::tukeyRegion(points, k);
          },
          nb::arg("points"), nb::arg("k"),
          "The points of Tukey depth at least k, as a closed convex "
          "HalfplaneIntersection whose every boundary line passes through two of the "
          "points: the whole plane for k = 0, the convex hull for k = 1, and empty once k "
          "exceeds every depth. It may be a single point or a segment. Repeated points "
          "count separately. O(n k^(1/3) log^2 n) time and O(n k^(1/3)) space when no "
          "point repeats, O(n^2 log^2 n) time and O(n^2) space otherwise.");
    m.def("tukeyRegion",
          [](const std::vector<Point> &points) { return pgl::tukeyRegion(points); },
          nb::arg("points"),
          "The deepest region: the points whose Tukey depth is the largest, as a "
          "HalfplaneIntersection like tukeyRegion(points, k). It may be a polygon, a "
          "segment or a single point, and is the whole plane for no points. "
          "O(n^(4/3) log^3 n) time and O(n^(4/3)) space when no point repeats, "
          "O(n^2 log^3 n) time and O(n^2) space otherwise.");
    m.def("tukeyMedian",
          [](const std::vector<Point> &points) -> Point {
              if (points.empty())
                  throw nb::value_error("tukeyMedian() needs at least one point");
              return pgl::tukeyMedian(points);
          },
          nb::arg("points"),
          "The Tukey median: the centroid of the deepest region -- of its area, its "
          "midpoint, or the point itself, as that region is a polygon, a segment or a "
          "point. Exact. The points must not be empty. Same bounds as tukeyRegion(points).");

    // The union of many regions in one arrangement, rather than one arrangement
    // per step as folding regularizedUnion over the list would build. Bound once
    // per operand type, since the C++ template takes a homogeneous range.
    //
    // All six bounded region types are accepted. Triangle, Rectangle and
    // PolygonSet ranges used to fail to compile upstream -- the cut-segment
    // collection asked every piece for an `edgesView()` that the two fixed-size
    // shapes do not have, and the arrangement does not accept a set as an input
    // shape -- which pgl fixed by materializing the edges of whatever carries no
    // view and by separating a set into its components first. The range stays
    // homogeneous (that is the C++ template's shape), so a mixed list still needs
    // asConvex() / asPolygon() / asPolygonWithHoles() to line the pieces up, or
    // `functools.reduce(Polygon.regularizedUnion, shapes)` as the slower fallback.
    {
        auto unionOf = [](const auto &shapes, bool simpleBoundaries) {
            return pgl::regularizedUnionOf<Point>(shapes, simpleBoundaries);
        };
        const char *doc =
            "Return the regularized union of every given shape as one PolygonSet, "
            "settled by a single arrangement over all their boundaries -- which is what "
            "makes it the right way to unite many pieces at once. Set simple_boundaries "
            "when no piece has two boundary edges overlapping each other (always true of "
            "a Convex, a Triangle and a Rectangle, true of a Polygon that meets its "
            "simplicity precondition, and true of a PolygonWithHoles exactly when it "
            "carries no slit) to take the faster face-classification path.";
        m.def("regularizedUnionOf",
              [unionOf](const std::vector<Convex> &shapes, bool simple) { return unionOf(shapes, simple); },
              nb::arg("shapes"), nb::arg("simple_boundaries") = false, doc);
        m.def("regularizedUnionOf",
              [unionOf](const std::vector<Polygon> &shapes, bool simple) { return unionOf(shapes, simple); },
              nb::arg("shapes"), nb::arg("simple_boundaries") = false, doc);
        m.def("regularizedUnionOf",
              [unionOf](const std::vector<PolygonWithHoles> &shapes, bool simple) { return unionOf(shapes, simple); },
              nb::arg("shapes"), nb::arg("simple_boundaries") = false, doc);
        m.def("regularizedUnionOf",
              [unionOf](const std::vector<PolygonSet> &shapes, bool simple) { return unionOf(shapes, simple); },
              nb::arg("shapes"), nb::arg("simple_boundaries") = false, doc);
        m.def("regularizedUnionOf",
              [unionOf](const std::vector<Triangle> &shapes, bool simple) { return unionOf(shapes, simple); },
              nb::arg("shapes"), nb::arg("simple_boundaries") = false, doc);
        m.def("regularizedUnionOf",
              [unionOf](const std::vector<Rectangle> &shapes, bool simple) { return unionOf(shapes, simple); },
              nb::arg("shapes"), nb::arg("simple_boundaries") = false, doc);
    }

    m.def("sortPoints",
          [](nb::list points) {
              auto sorted = nb::cast<std::vector<Point>>(points);
              pgl::sortPoints(sorted);
              replace_points(points, sorted);
          },
          nb::arg("points"), "Reorder a list of points lexicographically by (x, y).");
    m.def("sortDistinctPoints",
          [](nb::list points) {
              auto sorted = nb::cast<std::vector<Point>>(points);
              pgl::sortDistinctPoints(sorted);
              replace_points(points, sorted);
          },
          nb::arg("points"),
          "Reorder a list of points lexicographically by (x, y) and drop the "
          "duplicates, shortening the list in place.");
    m.def("sortAround",
          [](nb::list points, const Point &center) {
              auto sorted = nb::cast<std::vector<Point>>(points);
              pgl::sortAround(sorted, center);
              replace_points(points, sorted);
          },
          nb::arg("points"), nb::arg("p"),
          "Reorder a list of points counterclockwise around p.");
    // pgl takes a Point read as a vector, or the source-to-target direction of an
    // oriented shape. A zero direction is a PGL_ASSERT precondition, which
    // reaches Python as PreconditionError.
    m.def("sortAlong",
          [](nb::list points, const Point &d) {
              auto sorted = nb::cast<std::vector<Point>>(points);
              pgl::sortAlong(sorted, d);
              replace_points(points, sorted);
          },
          nb::arg("points"), nb::arg("d"),
          "Reorder a list of points by increasing projection onto the vector d, ties "
          "broken along d turned a quarter counterclockwise, so d = (1, 0) gives the "
          "lexicographic order. d must not be zero.");
#define PGL_BIND_SORT_ALONG(T)                                                                \
    m.def("sortAlong",                                                                        \
          [](nb::list points, const T &d) {                                                   \
              auto sorted = nb::cast<std::vector<Point>>(points);                             \
              pgl::sortAlong(sorted, d);                                                      \
              replace_points(points, sorted);                                                 \
          },                                                                                  \
          nb::arg("points"), nb::arg("d"),                                                    \
          "Reorder a list of points along the direction of d, source to target, as "          \
          "sortAlong(points, d.target() - d.source()). Where d lies does not matter; its "    \
          "source and target must differ.")
    PGL_BIND_SORT_ALONG(OrientedSegment);
    PGL_BIND_SORT_ALONG(OrientedLine);
    PGL_BIND_SORT_ALONG(Ray);
#undef PGL_BIND_SORT_ALONG
    m.def("hilbertSort",
          [](nb::list points) {
              auto sorted = nb::cast<std::vector<Point>>(points);
              pgl::hilbertSort(sorted);
              replace_points(points, sorted);
          },
          nb::arg("points"), "Reorder a list of points along a Hilbert curve.");

    m.def("polyominoes",
          [](std::size_t size) { return pgl::polyominoes<Num>(size); },
          nb::arg("size"), "Return the hole-free free polyominoes of one cell count.");
    m.def("polyominoes",
          [](std::size_t n1, std::size_t n2) {
              return pgl::polyominoes<Num>(n1, n2);
          },
          nb::arg("n1"), nb::arg("n2"),
          "Return the hole-free free polyominoes for every cell count in an inclusive range.");
    m.def("polyominoesUpTo",
          [](std::size_t size) { return pgl::polyominoesUpTo<Num>(size); },
          nb::arg("size"), "Return the hole-free free polyominoes up to a cell count.");

    // The region-valued counterparts, which omit *none* of the polyominoes: a
    // PolygonWithHoles can represent one that encloses a hole (possible from
    // seven cells onward), where a Polygon cannot, since such a boundary is not
    // a simple polygon. So these return the full free-polyomino counts -- 108 at
    // size seven against polyominoes' 107, and 369 at size eight against 363.
    // A hole may touch the outer boundary at a single point, where two
    // diagonally opposite cells pinch it shut against the outside, as in the
    // smallest holed polyomino; isValid() accepts that, and the point is in the
    // region but has no region interior around it.
    m.def("polyominoRegions",
          [](std::size_t size) { return pgl::polyominoRegions<Num>(size); },
          nb::arg("size"),
          "Return every free polyomino of one cell count as a region, holed ones "
          "included.");
    m.def("polyominoRegions",
          [](std::size_t n1, std::size_t n2) {
              return pgl::polyominoRegions<Num>(n1, n2);
          },
          nb::arg("min_size"), nb::arg("max_size"),
          "Return every free polyomino for each cell count in an inclusive range, "
          "as regions, smallest first.");
    m.def("polyominoRegionsUpTo",
          [](std::size_t size) { return pgl::polyominoRegionsUpTo<Num>(size); },
          nb::arg("size"),
          "Return every free polyomino up to a cell count, as regions, smallest first.");
}
