---
title: "Forensic3D — Mesh Inspection Algorithms and Research Basis"
subtitle: "Phase 1 Technical Report · Geometry, Topology, Texture, Expert Evidence"
author: "Forensic3D Cleaning Pipeline"
date: "December 2026"
---

# Executive summary

The first stage of the Forensic3D Cleaning Pipeline is a **non-destructive geometric diagnostic** of scanner-exported triangular skull meshes. It was validated numerically on the user's original Go!SCAN / VXelements OBJ against independent Open3D/PyMeshLab measurements. The goal is **measurement and localization** rather than automatic anatomical error labeling or repair. Its scientific basis combines mesh error taxonomies [1], mesh-quality indicators [2], specimen-specific reconstruction precautions [3], and established mesh-processing and color-analysis libraries [5–8].

The current skull, SHA-256 `f0d3c8f2...ae79f7886f8`, contains **85,148 geometric vertices**, **164,121 triangles**, **37 edge-connected components**, **6,163 boundary edges**, **64 boundary regions**, **2 non-manifold vertices** and **no non-manifold edges**. A Windows PyMeshLab check selected **six self-intersecting faces**. The review established that 36 small components (1,337 faces) are unwanted, that the two largest boundary regions are natural, and that the remaining 62 boundaries should be preserved with their origin unresolved. This report never treats those observations as automatic proof of a particular scanner failure.

# 1. Scientific question and system boundary

**Question:** Can we describe and localize scan-derived mesh anomalies in a way that supports expert discrimination between genuine artifacts and anatomically valid structures?

- **Measurement:** numeric topology, geometric quality, texture samples, candidate regions.
- **Interpretation:** expert labels, not inferred from geometry alone.
- **Action:** outside this module. Any later removal, smoothing or reconstruction requires a validated and reversible proposal.

This distinction is critical. A valid anatomical foramen may create a boundary; a hole that the scanner software filled may be perfectly closed and smooth; and a gray patch can arise from texture, illumination, geometry or contact with a supporting surface.

# 2. Immutable input, parsing and provenance

**Source:** OBJ (`v`, `vt`, `f`, `mtllib`) with optional JPEG/PNG/WEBP image and MTL; geometry-only STL/PLY also supported. OBJ geometric indices and texture indices are stored separately. The code rejects non-triangular OBJ faces so an unexpected triangulation does not silently change source face IDs. For non-OBJ formats Trimesh is used without general processing, followed by an exact-coordinate analytical weld for duplicated imported vertex positions. The original source is never rewritten.

**Identity:** SHA-256 of the source OBJ protects expert annotations and region export. Texture analysis records an independent image SHA-256. A label file is not reused for another mesh or for a modified analysis/texture configuration. Scanner units are `UNKNOWN` until independently confirmed (the OBJ itself does not declare millimeters).

**MTL audit:** the inspector checks whether the OBJ-referenced `.mtl` exists and whether its diffuse `map_Kd` file exists. File existence verifies a link, **not** that the texture is an untouched VXelements export or a calibrated acquisition.

# 3. Mesh connectivity and boundary algorithm

## 3.1 Edges and incidence

For every face `(i,j,k)`, construct undirected, canonically ordered edges `{i,j}`, `{j,k}`, `{k,i}` and count incident triangles:

- incidence 1: **boundary edge**;
- incidence 2: conventional **interior edge**;
- incidence >2: **non-manifold edge**.

Boundary edges are assembled into a vertex-edge graph. Each graph component is classified as **closed cycle**, **open chain** or **branched boundary** using vertex degrees. A closed cycle with many edges is **one boundary region**. It does not imply missing bone or an automatic repair task. The algorithm records each region's center, perimeter, bounding box and source edges.

**Implementation:** sorted NumPy edge tables, `np.unique` and graph traversal. The principal counts match external PyMeshLab/Open3D results on the original skull: 249,263 unique edges and 6,163 boundary edges, grouped into 64 regions.

## 3.2 Edge-connected components

Construct the **dual graph** whose nodes are triangles and whose links connect triangles that share a full geometric edge. Sparse adjacency is processed with connected components. Each component receives a `C###` ID sorted by face count, plus spatial extent.

**Important:** triangles touching **only at a vertex** remain edge-disconnected. Therefore components can overlap spatially and still be topologically separate. The principal skull component consists of 162,784 faces; the other 36 contain 1,337 faces together. Their unwanted classification was a user visual review, not an algorithmic deduction.

## 3.3 Non-manifold vertices

For each geometric vertex, the code analyzes the connectivity of its incident triangle corners via shared incident edges (a vertex one-ring). More than one disconnected fan around a vertex is a point-contact anomaly. Unexpected boundary-edge degree can also flag a non-manifold neighborhood. This detects the specimen's **two vertex contacts** even though no edge has >2 incident faces.

The code distinguishes vertex and edge manifolds; a mesh can have **zero** non-manifold edges and **nonzero** non-manifold vertices. For this skull, both point contacts were previously associated with small unwanted fragments, but this conclusion must not be generalized to other specimens.

# 4. Basic integrity and surface quality

## 4.1 Triangle area and degeneracy

For triangle vertices `p0,p1,p2`:

`A = 0.5 * || (p1 - p0) × (p2 - p0) ||`.

Triangles with zero or numerically tiny area are degenerate. The implemented near-zero area tolerance is `max(bbox_diagonal², 1) × 1e-14`. It is a scale-relative numerical heuristic, **not** a scientific bone-quality standard. Duplicated triangles are identified by sorting their three source vertex IDs. Winding conflicts are identified when the two faces sharing an edge traverse it in the same direction.

## 4.2 Triangle shape / mean ratio

A normalized equilateral quality indicator is computed as:

`q = 4 * sqrt(3) * A / (a² + b² + c²)`.

`q=1` for an equilateral triangle and approaches zero for thin/degenerate shapes. Triangle shape quality concerns discretization, **not anatomy**: a wrongly reconstructed flat patch can contain excellent triangles. The reported median `q` for the skull is approximately `0.861`.

## 4.3 Normal-change proxy (not true curvature)

For neighboring faces sharing an edge, compute unit normals `n_i`, `n_j`, and their angular difference:

`theta_ij = acos(clip(n_i · n_j, -1, 1))`, expressed in degrees.

For each face, the mean incident neighbor angle is stored in the legacy field `curvature`. It is only a **local normal-change indicator**; it is not discrete mean curvature, Gaussian curvature or principal curvature. High values can reflect noise, abrupt surface transitions, teeth, thin structures and valid anatomical ridges. True multi-scale curvature is deferred to Phase 2.

## 4.4 Boundary proximity

For each triangle centroid, a KD-tree finds the nearest boundary **vertex**, yielding `boundary_dist_approx`. It is not the exact point-to-polyline distance. It provides a useful rough indicator for seam-adjacent candidate flags but should not be used alone to decide whether a boundary is abnormal.

## 4.5 kNN spacing and local PCA

A spatial KD-tree finds up to 16 neighbors per vertex (`k=min(17,V)` includes the query point). Let `d_i` be the mean nonzero-neighbor distance. The modified robust score is:

`z_i = 0.6745 * (d_i - median(d)) / max(MAD(d), 1e-9)`.

Any face containing a vertex with `z_i > 4.5` is a sparse-sampling candidate. The threshold is exploratory, not tuned to scanner calibration. For each vertex neighborhood, form its XYZ covariance, obtain ordered eigenvalues `lambda_1 <= lambda_2 <= lambda_3`, and use:

`planarity_proxy = lambda_1 / (lambda_1 + lambda_2 + lambda_3)`.

Small values imply locally near-planar point clouds. This alone is **not** suspicious: broad normal skull surfaces are also locally planar at small scales. Combining planarity with color and anatomical context may help study a suspected artificial fill, but no true fill detector exists here.

# 5. UV texture mapping and color algorithms

## 5.1 From a texture pixel to a 3D triangle

For face `f` with OBJ texture references `ft_f=(u0,u1,u2)`, obtain its three UV positions. Sample the image at four barycentric points (weights `0.70/0.15/0.15` in three permutations plus the centroid `1/3,1/3,1/3`). Image Y is flipped because conventional OBJ UV `v` grows upward whereas image rows grow downward. Median RGB over four samples becomes that face's **approximate representative color**.

This establishes a traceable **UV-to-mesh association**, but it is not full texture rendering; tiny details, seams, illumination and atlas padding can be missed or misinterpreted. The source RGB raster and the face UVs must both be verified.

## 5.2 CIELAB and color difference

Convert representative RGB to CIE L*a*b* using `skimage.color.rgb2lab` [7]. L* indicates lightness, a* green/red dimension, and b* blue/yellow dimension. The basic CIE76 distance is:

`DeltaE76(x,y) = sqrt((Lx-Ly)² + (ax-ay)² + (bx-by)²)`.

The module uses three comparisons: to the median reference color of the main component (excluding very dark faces); to neighboring mesh faces; and to a local spatial neighbor median. Delta E76 is a diagnostic distance, **not** a measured probability of a true acquisition defect.

## 5.3 Pale low-yellow candidate patches

The current `texture_pale_low_chroma` flag is based on **low Lab b*** rather than literal chroma C*; this is a historically inherited name. Its threshold is the 5th percentile of b* on sufficiently light main-component faces; a face must also have `L*>65`. Surface-connected flagged faces are grouped into `T###` regions if at least 15 faces are present.

Why this was useful here: the suspected surface patch appeared different in color from nearby bone; texture region T001 was identified for review. **What it does not prove:** that T001 equals the observed patch, that a supporting plate was scanned, or that VXelements automatically filled a hole.

## 5.4 Why an image atlas's black pixels are misleading

A UV atlas contains unused image regions. Count only image samples actually mapped to mesh triangles; an atlas being 50% black does **not** imply 50% invalid 3D anatomy. Conversely, an image containing a pale patch does not prove a surface is wrongly shaped.

# 6. Candidate scoring, grouping and its limitations

`score_candidates` combines binary flags with fixed weights. Current examples include: non-main component +2, near boundary +1, abrupt normal change +1, poor triangle quality +1, abnormal kNN spacing +0.8, strong neighbor color jump +1.4, global color deviation +1.0, low-b* condition +0.9, and additional combinations with smoothness/planarity.

Faces with score at least **2.4** are provisional high-score faces. The face adjacency graph groups them into `R###` regions; groups smaller than **6 faces** are not exported as R regions. **These weights and cutoffs are not learned, calibrated or validated on independent skulls.** They are an explainable exploratory flagging instrument.

The critical limitation is documented rather than hidden: isolated self-intersections and large smooth pale patches may not pass this single global threshold. However, self-intersection IDs and `T###` color regions remain available in separate outputs. Phase 2 should create a **unified multi-category candidate registry** that preserves every evidence stream, not merely R groups.

# 7. Optional self-intersection selection

When requested, PyMeshLab applies `compute_selection_by_self_intersections_per_face` and returns selected triangles [5]. Their centroids are located in the source OBJ to map imported faces to original IDs. The code checks triangle count, geometric tolerance and one-to-one correspondence; ambiguous results cause a `NOT_TESTED`/error status instead of silent remapping.

On the user's Windows version, PyMeshLab selected six original faces: `33381, 34109, 161720, 162271, 162274, 162283` (0-based). These six belong to the main component near `(83.7,40.9,500.1)` in scanner coordinates. **Six selected faces do not mean six intersection pairs**; a confirmed anatomical defect still requires inspection. The refactored package was not rerun with PyMeshLab in this build container, where the optional dependency is absent.

A future robust independent verification with CGAL or another exact-predicate implementation is recommended, especially for coplanar and tangential cases [8].

# 8. Expert annotations and provenance

The review file stores five statuses:

- `CONFIRMED_UNWANTED`: expert-identified geometry not belonging to the skull;
- `NATURAL_ANATOMY`: expert-accepted anatomical region;
- `ACCEPTED_UNCERTAIN`: preserve region but cause unestablished;
- `CONFIRMED_DEFECT`: explicitly reviewed defect, none inferred by score alone;
- `UNCERTAIN`: not reviewed/indeterminate.

The known skull's C/L labels live in a separate `reference/tete_verified_regions.json`, imported **only when the OBJ SHA-256 matches**. By default another specimen receives *no automatic positive labels*. Confirmed unwanted face masks are derived from labels rather than a hard-coded `component != main` rule. The two natural boundary labels are scoped to the boundary observation, not to the health of every adjacent triangle.

The outputs are observations, not corrections. A later editing stage must preserve original mesh bytes, explicit change masks and audit trails, and should require expert authorization.

# 9. Evidence, test cases and threats to validity

## Actual-skull numeric validation

| Quantity | Inspector / independent result | Expert meaning |
|---|---:|---|
| `V / F` | `85,148 / 164,121` | Geometric structure confirmed |
| Connected components | 37 | 36 small groups visually confirmed unwanted |
| Boundary edges / regions | `6,163 / 64` | Preserve all currently; two natural, 62 accepted uncertain |
| Non-manifold edges / vertices | `0 / 2` | Two point-contact neighborhoods |
| Duplicate / degenerate triangles | `0 / 0` | No numerical examples under current definition |
| PyMeshLab selected self-intersecting faces | 6 | Need exact geometry/context inspection |
| Texture candidates (WEBP run in this build) | 62 T regions; 50 R regions | Not defect ground truth |
| Texture candidates (original JPEG user run) | 50 T regions; 52 R regions | Image-dependent differences; original JPEG not available here |
| Explicitly reviewed unwanted faces | 1,337 | Valid positive examples from **one specimen** |

## Testing status

The cleaned package passes **14 automated tests** (topology, UV/texture handling, source hash integrity, regression geometry, review-label safety and input rejection). A full real-skull regression was run with the uploaded WEBP and explicit reviewed C/L labels. The optional PyMeshLab pathway was **not** tested in this container; the source user's JSON from Windows is retained as independent evidence.

## Main threats to validity

1. Only one expert-reviewed skull; 36 components are correlated examples, **not 36 independent specimens**.
2. Unknown physical units and scanner calibration limits.
3. Original JPEG not included in this build environment; WEBP/JPEG results should not be conflated.
4. The texture feature may respond to true discoloration, lighting and UV seams rather than a reconstruction artifact.
5. Geometry may be closed and smooth even when an entire surface is an artificial hole fill.
6. No labeled ground truth for attached scanner contamination, artificial filling, genuine fractures or pathology.
7. Surface-only inspection cannot recover missing original 3D measurements from scanner exports.

# 10. Transition plan to Phase 2

Phase 2 should read Phase 1 artifacts unchanged and produce one registry with `candidate_id`, source face mask, 3D centroid, evidence types, independent type-specific scores, prediction, abstain/uncertain state and explicit reviewer decision. Start with deterministic type-specific rules (components, topology violations, texture patches and geometry anomalies), then evaluate against expert-reviewed samples. Compare geometry-only, texture-only and fusion; avoid splitting training and test faces from the same specimen.

For suspected automatic filling, collect the original scanner project and image, inspect anatomical structures and compare against a physically validated reference. Any learned model (MeshCNN/PointNet++ etc.) requires a separate training/evaluation study; no current weighted score should be relabeled as a trained model.

# References (sources used and scope)

[1] Ju, T. (2009). *Fixing Geometric Errors on Polygonal Models: A Survey*. Journal of Computer Science and Technology 24(1), 19–29. https://doi.org/10.1007/s11390-009-9206-7. **Use:** terminology of gaps, intersections, manifold/repair errors; no code copied from the paper.

[2] Sorgente, T., et al. (2023). *A Survey of Indicators for Mesh Quality Assessment*. Computer Graphics Forum 42(2). https://doi.org/10.1111/cgf.14779. **Use:** quality-indicator framework and caveat that metrics depend on the use case.

[3] Clark, K. et al. (2023). *Back to Life: Techniques for Developing High-Quality 3D Reconstructions of Plants and Animals from Digitized Specimens*. PLOS ONE 18(3):e0283027. https://doi.org/10.1371/journal.pone.0283027. **Use:** biological specimen processing and documentation of restorative edits.

[4] Pérez-Ramos, A. & Figueirido, B. (2020). *Toward an “Ancient” Virtual World: Improvement Methods on X-ray CT Data Processing and Virtual Reconstruction of Fossil Skulls*. Frontiers in Earth Science 8:345. https://doi.org/10.3389/feart.2020.00345. **Context only:** principally CT preprocessing, **not** a directly implemented Go!SCAN OBJ algorithm.

[5] PyMeshLab official filter catalog: https://pymeshlab.readthedocs.io/en/latest/filter_list.html and mesh face selection: https://pymeshlab.readthedocs.io/en/latest/classes/mesh.html. **Implemented:** optional selected self-intersecting faces.

[6] Trimesh official documentation: https://trimesh.org/ . **Implemented:** non-OBJ mesh parsing with `process=False`, colored PLY export. OBJ explicit indexing was implemented locally.

[7] scikit-image `rgb2lab` and CIE76 color difference reference: https://scikit-image.org/docs/stable/api/skimage.color.html . **Implemented:** RGB→Lab and Euclidean CIE76 distance on four face-interior texture samples.

[8] CGAL Polygon Mesh Processing documentation: https://doc.cgal.org/latest/Polygon_mesh_processing/ . **Future validation reference only:** not integrated.

[9] Open3D TriangleMesh documentation: https://www.open3d.org/docs/latest/python_api/open3d.geometry.TriangleMesh.html . **Independent numerical cross-check**, not a runtime dependency of the cleaned package.

**Attribution note:** the package's current Python algorithms derive from the project's own v1/v1.1 prototype and standard NumPy/SciPy routines; the papers above provide conceptual and methodological justification, not directly reproduced algorithms. All unverified thresholds are explicitly marked heuristic.
