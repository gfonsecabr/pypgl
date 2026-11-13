# pypgl examples

A worked example per feature, each a plain script with no arguments:

```bash
pip install pypgl
python example1.py
```

Most write an SVG (one also writes a PDF and an [Ipe](https://ipe.otfried.org/)
file) into the working directory; [`example1.py`](example1.py) only prints.
`make` runs them all, `make clean` removes what they wrote. The figures below
are those outputs, kept in [`figures/`](figures).

## Gallery

<table>
<tr>
<td width="33%" valign="top" align="center">
<a href="example2.py"><img src="figures/example2.svg" width="100%"/></a>
</td>
<td width="33%" valign="top" align="center">
<a href="example_canvas.py"><img src="figures/canvas_gallery.svg" width="100%"/></a>
</td>
<td width="33%" valign="top" align="center">
<a href="example_helloworld.py"><img src="figures/example_helloworld.svg" width="100%"/></a>
</td>
</tr>
<tr>
<td valign="top"><a href="example2.py"><code>example2</code></a> Draws shapes on a <a href="../doc/canvas.md"><code>Canvas</code></a>, styling each as it goes.</td>
<td valign="top"><a href="example_canvas.py"><code>canvas</code></a> Every bounded shape on one grid, exported as <a href="figures/canvas_gallery.svg">SVG</a>, <a href="figures/canvas_gallery.pdf">PDF</a> and <a href="figures/canvas_gallery.ipe">IPE</a>.</td>
<td valign="top"><a href="example_helloworld.py"><code>helloworld</code></a> Letters built from several shapes, two of them templates translated into place.</td>
</tr>

<tr>
<td width="33%" valign="top" align="center">
<a href="example_enclosing.py"><img src="figures/example_enclosing.svg" width="100%"/></a>
</td>
<td width="33%" valign="top" align="center">
<a href="example_convex.py"><img src="figures/midpoint_polygon.svg" width="100%"/></a>
</td>
<td width="33%" valign="top" align="center">
<a href="example_minkowskisum.py"><img src="figures/example_minkowskisum.svg" width="100%"/></a>
</td>
</tr>
<tr>
<td valign="top"><a href="example_enclosing.py"><code>enclosing</code></a> The smallest disk and the smallest-area rectangle enclosing a point set.</td>
<td valign="top"><a href="example_convex.py"><code>convex</code></a> Iterates the midpoint map on a <a href="../doc/shapes.md#convex"><code>Convex</code></a> hull 100 times.</td>
<td valign="top"><a href="example_minkowskisum.py"><code>minkowskisum</code></a> Grows a non-convex <a href="../doc/shapes.md#polygon"><code>Polygon</code></a> by a convex one.</td>
</tr>

<tr>
<td width="33%" valign="top" align="center">
<a href="example_triangulation.py"><img src="figures/example_triangulation.svg" width="100%"/></a>
</td>
<td width="33%" valign="top" align="center">
<a href="example_polygon_triangulation.py"><img src="figures/example_polygon_triangulation.svg" width="100%"/></a>
</td>
<td width="33%" valign="top" align="center">
<a href="example_voronoi.py"><img src="figures/example_voronoi.svg" width="100%"/></a>
</td>
</tr>
<tr>
<td valign="top"><a href="example_triangulation.py"><code>triangulation</code></a> A Delaunay <a href="../doc/data_structures.md#triangulation"><code>Triangulation</code></a>, queried for the triangles a segment meets.</td>
<td valign="top"><a href="example_polygon_triangulation.py"><code>polygon_triangulation</code></a> A constrained Delaunay triangulation of a spiral corridor, whose mesh never crosses a wall.</td>
<td valign="top"><a href="example_voronoi.py"><code>voronoi</code></a> The Voronoi diagram as the dual <a href="../doc/data_structures.md#arrangement"><code>Arrangement</code></a> of a Delaunay triangulation.</td>
</tr>

<tr>
<td width="33%" valign="top" align="center">
<a href="example_mst.py"><img src="figures/example_mst.svg" width="100%"/></a>
</td>
<td width="33%" valign="top" align="center">
<a href="example_visibility.py"><img src="figures/example_visibility.svg" width="100%"/></a>
</td>
<td width="33%" valign="top" align="center">
<a href="example_motion.py"><img src="figures/example_motion.svg" width="100%"/></a>
</td>
</tr>
<tr>
<td valign="top"><a href="example_mst.py"><code>mst</code></a> Hands a triangulation over as a <a href="../doc/data_structures.md#graph"><code>Graph</code></a> and grows the Euclidean minimum spanning tree.</td>
<td valign="top"><a href="example_visibility.py"><code>visibility</code></a> Uses the <a href="../doc/algorithms.md#visibility">visibility graph</a> to find the shortest path across a room with blocks.</td>
<td valign="top"><a href="example_motion.py"><code>motion</code></a> Moves a polygonal robot through a room by eroding it and routing in the reduced visibility graph.</td>
</tr>

<tr>
<td width="33%" valign="top" align="center">
<a href="example_arrangement.py"><img src="figures/example_arrangement.svg" width="100%"/></a>
</td>
<td width="33%" valign="top" align="center">
<a href="example_dual_arrangement.py"><img src="figures/example_dual_arrangement_dual.svg" width="100%"/></a>
</td>
<td width="33%" valign="top" align="center">
<a href="example_shapetree.py"><img src="figures/example_shapetree_triangles.svg" width="100%"/></a>
</td>
</tr>
<tr>
<td valign="top"><a href="example_arrangement.py"><code>arrangement</code></a> Builds the <a href="../doc/data_structures.md#arrangement"><code>Arrangement</code></a> of crossing segments and walks its largest bounded face.</td>
<td valign="top"><a href="example_dual_arrangement.py"><code>dual_arrangement</code></a> Detects collinear points through the <a href="../doc/data_structures.md#arrangement"><code>Arrangement</code></a> of their <a href="../doc/shapes.md#point"><code>dual</code></a> lines; also <a href="figures/example_dual_arrangement_primal.svg">in the primal</a>.</td>
<td valign="top"><a href="example_shapetree.py"><code>shapetree</code></a> A <a href="../doc/data_structures.md#shape-tree"><code>ShapeTree</code></a> indexes triangles to answer queries with another triangle; also <a href="figures/example_shapetree_points.svg">over points</a>.</td>
</tr>

<tr>
<td width="33%" valign="top" align="center">
<a href="example_convexlayers.py"><img src="figures/example_convexlayers.svg" width="100%"/></a>
</td>
<td width="33%" valign="top" align="center">
<a href="example_clustering.py"><img src="figures/example_clustering.svg" width="100%"/></a>
</td>
<td width="33%"></td>
</tr>
<tr>
<td valign="top"><a href="example_convexlayers.py"><code>convexlayers</code></a> Peels the convex layers of a point set by erasing hull vertices from a <a href="../doc/data_structures.md#dynamic-convex-hull"><code>DynamicConvexHull</code></a>.</td>
<td valign="top"><a href="example_clustering.py"><code>clustering</code></a> Clusters one point set by <a href="../doc/algorithms.md#clustering">maximum spacing, k-means, proximity and minimum diameter</a>.</td>
<td></td>
</tr>
</table>

[`example1.py`](example1.py) has no figure: it prints, showing that two shapes
can meet (`intersects`) without their interiors meeting
(`interiorsIntersect`).

## In a notebook

Every shape and canvas has a `_repr_svg_`, so a bare expression renders inline in
Jupyter without any of the file-writing above:

```python
import pypgl as pgl
pgl.Convex([0, 0, 4, 0, 2, 3])   # draws itself
```

[`notebooks/`](notebooks) is built around that: five notebooks that show every
intermediate result as a picture rather than writing one file at the end — a
[tour](notebooks/tour.ipynb) of the library, the
[boolean and Minkowski operations](notebooks/booleans.ipynb), the
[digital grid](notebooks/bitmatrix.ipynb),
[motion planning](notebooks/motion.ipynb) end to end, and
[Voronoi diagrams and point location](notebooks/voronoi.ipynb). They are committed with
their outputs, so GitHub renders them without your running anything.
