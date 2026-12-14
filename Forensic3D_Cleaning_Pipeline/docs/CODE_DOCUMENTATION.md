---
title: "Forensic3D Cleaning Pipeline — Developer Guide"
subtitle: "Module 01: Read-only Mesh Inspection · v1.1.1"
author: "Technical documentation"
date: "December 2026"
---

# Developer guide — scope and installation

The code in this repository **implements only Phase 1: Inspection**. It supports triangular OBJ, STL and PLY meshes (UV-based texture analysis requires a compatible OBJ with usable `vt` references). The code produces observations and review regions; it **never fixes the input mesh**. Phase 2 candidate fusion/classification and Phases 3–5 correction and anatomical validation are planned, not present.

**Windows setup:**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[test,figures]"
python -m pip install pymeshlab   # optional self-intersections
python -m pytest -q
```

The sole dependency configuration is `pyproject.toml`. Use `python -m forensic3d --help` to discover commands. `forensic3d` also becomes an installed shell command after `pip install -e .`.

# 1. Package structure

| File | Responsibility | Main interface |
|---|---|---|
| `src/forensic3d/__main__.py` | Python module entry point | `python -m forensic3d` |
| `src/forensic3d/cli.py` | CLI parse/validate; region export | `main`, `export_region` |
| `inspection/io.py` | Preserve mesh structure and source fingerprint | `digest`, `obj_read`, `load_mesh`, `safe` |
| `inspection/topology.py` | Connectivity and topology checks | `edge_topology`, `basic_mesh_integrity`, `optional_intersections` |
| `inspection/features.py` | Geometry and UV/color feature vectors | `base_features`, `texture_features` |
| `inspection/regions.py` | Flag ranking and graph grouping | `score_candidates`, `cluster_texture_regions` |
| `inspection/review.py` | Label schema, seeding, editing, persistence | `review_template`, `apply_reference_labels`, `save_review`, `label_region` |
| `inspection/visualize.py` | PLY/CSV/HTML generation | `make_ply`, `make_line_ply`, `write_csv`, `report_html` |
| `inspection/texture_figure.py` | Optional atlas-to-skull figure | `texture_crosscheck` |
| `inspection/pipeline.py` | Stage orchestration, MTL audit and output contract | `run` |

No class framework, job scheduler, network backend or database is necessary for this pipeline at the present scale. Dependencies point in one direction: CLI → pipeline → independent mathematical modules → outputs; review is independent of correction.

# 2. Main execution flow

```text
CLI inspect(mesh, optional_texture, optional_mtl, optional_intersections)
  ↓ digest(mesh), load_mesh(mesh)   → V, F, UV, FT, mtllib
  ↓ edge_topology(V,F)             → edges, components, boundary regions, vertex fans
  ↓ base_features(V,F,top)        → quality, area, normal jumps, kNN / PCA, boundary distance
  ↓ texture_features(...)         → UV-sampled RGB/Lab, color flags, provenance
  ↓ score_candidates(...)         → face score and grouped R regions
  ↓ basic_mesh_integrity(...)     → duplicates, degeneracies, winding, unused vertices
  ↓ cluster_texture_regions(...)  → coherent T regions independent of score threshold
  ↓ optional_intersections(...)   → source face IDs (only if requested)
  ↓ review_template + optional SHA-checked reference labels
  ↓ outputs                          JSON, NPZ, CSV, PLY, HTML, expert labels
```

`run()` does not write to `mesh` or `texture`. PLY files are **derived** overlays. `--intersections` is deliberately optional because large-mesh checks can be expensive and PyMeshLab may not be installed.

# 3. Data structures and identity

All face arrays are indexed according to the original OBJ face order, **0-based**, without silently triangulating n-gons. For `F` faces and `V` geometric vertices:

- `v`: float array `(V,3)` — XYZ positions in original scanner coordinate system.
- `f`: int array `(F,3)` — indices into geometric vertex array.
- `uv`: float array `(U,2)` — OBJ `vt` coordinates; separate from geometric vertices.
- `ft`: int array `(F,3)` — face-corner UV indices or `-1` if absent.
- `top['comp']`: int array `(F,)` — 0-based edge-connected-component rank.
- `top['boundary']`: int array `(B,2)` — undirected edges with one incident face.
- `base['center']`, `base['quality']`, `base['curvature']`: arrays `(F,3)`, `(F,)`, `(F,)` respectively.
- `tex['rgb']`, `tex['lab']`: arrays `(F,3)` with approximate per-face color samples.

The OBJ may have more `vt` entries than `v` entries: this is legal and **not evidence of 3D duplicated geometry**. For your skull: 85,148 `v`, 164,121 `f`, and 492,363 `vt`.

**Region prefixes:** `C###` connected component by face-count rank; `L###` boundary region by perimeter rank; `T###` pale/yellowness texture region by area rank; `R###` grouped multi-feature candidates by heuristic score rank. `R` and `T` IDs can change after switching image or thresholds; **do not map expert labels across versions using only these strings**.

# 4. Function-by-function API

## `inspection/io.py`

| Function | Input | Returns | Main cases |
|---|---|---|---|
| `digest(path)` | Existing file path | SHA-256 hex string | Missing/unreadable file raises an I/O exception. Reads in chunks. |
| `obj_read(path)` | Triangular OBJ | `v, f, uv, ft, mtllib` | Handles positive and negative face/UV indices; missing UV encoded `-1`; preserves face order; rejects n-gons and invalid XYZ/indices. |
| `load_mesh(path)` | OBJ/STL/PLY | Same five-value tuple | Uses raw OBJ reader for OBJ; Trimesh `process=False` for other formats then analytical exact XYZ welding. STL/PLY without OBJ UV get empty UV arrays. |
| `safe(obj)` | NumPy arrays/scalars, dicts, lists | JSON-compatible Python object | Recursively serializes arrays and NumPy numerics for reports. |

**Known case:** `obj_read` does not support more than one complex OBJ material binding per face beyond the simple imported material references. Unsupported polygons must be triangulated as a deliberate preprocessing operation (outside the inspector), with provenance and face mapping retained.

## `inspection/topology.py`

| Function | Input | Returns | Main cases |
|---|---|---|---|
| `edge_topology(v,f)` | Geometric positions, triangles | `top` dictionary | Unique unordered edges; edge incidence; edge-connected components; boundary cycles/chains/branches; vertex one-ring fans; candidate non-manifold vertices, adjacent-face graph. |
| `basic_mesh_integrity(v,f,base)` | Mesh and face areas | Integrity masks + counts | Duplicates by unordered three indices; zero/near-zero area triangles; winding conflicts on shared 2-face edges; unused vertices. |
| `optional_intersections(path,n)` | Source file and expected face count | Status dict + original face IDs | Uses PyMeshLab `compute_selection_by_self_intersections_per_face`, maps selected faces by closest 3D centroid with tolerance, rejects face-count differences and ambiguous mappings. Missing library → `NOT_TESTED`, not zero. |

`edge_topology`: a manifold *interior* edge has 2 incident faces, boundary edge 1, non-manifold edge >2. Even if no non-manifold edge exists, vertex point-contacts can produce more than one connected fan around a single XYZ vertex. The graph is based on **shared edges**, so point-touching triangles are distinct components. Closed boundary cycles are **not automatically holes requiring filling**.

`basic_mesh_integrity`: triangle shape issues are independent of incorrect anatomy; no repair decisions are made.

`optional_intersections`: selected face count is **not equal to number of intersecting triangle pairs**; different libraries may handle coplanarity/tangency differently. Source mapping should be investigated when a face centroid is ambiguous.

## `inspection/features.py`

| Function | Input | Returns | Main cases |
|---|---|---|---|
| `base_features(v,f,top)` | Mesh and topology | Area, normals, quality, local normal-change proxy, nearest-boundary-vertex distances, aspect, kNN spacing, local PCA | Works on triangle face arrays; `k=min(17,V)`; missing boundary returns `inf` proximity; small meshes use zeros for unavailable kNN features. |
| `texture_features(v,f,uv,ft,image_path,top,base)` | OBJ UV, image path, adjacent faces | Texture dict + image audit dict | No image, no UV or incomplete UV → `NOT_AVAILABLE`; valid image sampled at 4 barycentric locations; image hash, RGB, Lab, local/global Delta E76, low-b* and neighbor-jump masks. |

Important `base_features` field meanings:

- `curvature`: **mean angular difference of neighboring triangle normals**, in degrees. This is a normal-change proxy, not true differential mean/Gaussian curvature.
- `boundary_dist_approx`: Euclidean distance from face centroid to nearest boundary **vertex**, not exact distance to the boundary edges.
- `knn_sparse_vertex_robust_z`: robust modified z-score of each vertex's average nearby point spacing.
- `local_planarity_proxy`: smallest covariance eigenvalue divided by the sum of the three eigenvalues; small is locally planar.

`texture_features` performs four interior samples per triangle; this is an **approximation** and may miss a narrow texture spot. `texture_pale_low_chroma` is the historical key for low Lab **b*** (less yellow): technically, it is *not* CIELAB chroma `sqrt(a*²+b*²)`. No artificial hole fill can be confirmed from this feature alone.

## `inspection/regions.py`

| Function | Input | Returns | Cases and thresholds |
|---|---|---|---|
| `score_candidates(v,f,top,base,tex)` | Face-level signals | `score`, `flags`, grouped `R###` regions | Weighted heuristic score; flag faces ≥2.4; group adjacent flagged faces; retain connected regions with at least 6 faces. |
| `cluster_texture_regions(v,f,top,base,tex,min_faces=15)` | Low-b* mask and topology | `T###` records + per-face texture-region IDs | Surface-connected coherent texture patches; independent of overall anomaly score. Without texture, returns no regions. |

`R` groups can miss isolated intersections or large smooth pale regions because these are independent signals. **Phase 2 will fuse all C/L/T/R/intersection candidates in a single registry**. In Phase 1, each discovery remains available separately rather than being silently relabeled a defect.

## `inspection/review.py`

| Function | Input | Returns | Safety property |
|---|---|---|---|
| `review_template(sha,comps,loops,groups,texregions)` | Source hash and region tables | New JSON review structure | All regions begin `UNCERTAIN` with `by=none`; no unknown specimen gets your skull's labels. |
| `apply_reference_labels(review,reference_path)` | Review template and explicit reference file | Review populated with C/L labels | Rejects mismatched SHA-256. Does **not** transfer unstable R/T region annotations. |
| `save_review(path,new,sha)` | Review JSON path, new content, hash | Writes JSON | Rejects different source SHA and changed analysis/texture fingerprint; retains existing user edits on same run. |
| `label_region(folder,id,label,comment,by)` | Output directory and review decision | Updated item | Allowed labels only; edits annotation JSON, not PLY/OBJ. |

Allowed labels: `NATURAL_ANATOMY`, `CONFIRMED_UNWANTED`, `CONFIRMED_DEFECT`, `ACCEPTED_UNCERTAIN`, `UNCERTAIN`. A natural boundary label protects only that **boundary observation**, not every nearby face against all possible defects.

## `inspection/visualize.py` and `inspection/texture_figure.py`

| Function | Output | Purpose |
|---|---|---|
| `make_ply(path,v,f,colors)` | PLY mesh with face colors | Preserves source XYZ, colors selected source triangles. |
| `make_line_ply(path,v,segments,color)` | PLY polyline | Visualize a precise boundary loop as a MeshLab layer. |
| `write_csv(path,records,fields)` | CSV | Region coordinates, sizes and candidate signals. |
| `report_html(path,report,src,v,f,score,flags,tex,top,groups)` | Standalone Plotly HTML | Browser preview with subsampled triangles; rich boundary and region toggles; **not** full-resolution ground truth. |
| `texture_crosscheck(mesh,texture,results)` | `texture_crosscheck.png` | 2D image and matching scanner-coordinate face projections; rejects mesh and texture hash mismatches. |

## `inspection/pipeline.py` and `cli.py`

- `run(input_path,texture_path=None,out_path='inspection_v11',intersections=False,material_original=None,seed_labels=None)` is the sole orchestrator; it produces all output files, audits MTL references, sets review provenance and returns JSON-compatible report.
- `export_region(folder,id,mesh=None)` verifies source SHA-256 and exports `L###` as a line PLY, or `C###`,`T###`,`R###` as colored triangles.
- `main(argv=None)` dispatches four CLI commands, implemented without modifying input files.

# 5. CLI examples and expected outputs

```powershell
# Inspection with JPEG and external PyMeshLab check:
python -m forensic3d inspect "C:\data\tete.obj" `
  --texture "C:\data\tete.jpg" `
  --material-original "C:\data\tete.mtl" `
  --seed-labels "reference\tete_verified_regions.json" `
  --intersections --out "outputs\tete_jpg"

# Choose a different destination for a WEBP experiment:
python -m forensic3d inspect "C:\data\tete.obj" `
  --texture "C:\data\tete.webp" --out "outputs\tete_webp"

# Export region and annotate it:
python -m forensic3d export "outputs\tete_jpg" T001 --mesh "C:\data\tete.obj"
python -m forensic3d label "outputs\tete_jpg" T001 UNCERTAIN --comment "Needs expert review"

# Generate texture cross-check (matplotlib optional dependency installed via [figures]):
python -m forensic3d texture-figure "C:\data\tete.obj" "C:\data\tete.jpg" "outputs\tete_jpg"
```

**Output contract** (generated in the chosen result folder):

| Path | Content / guarantee |
|---|---|
| `inspection_v11.json` | Source hash, counts, feature definitions, provenance, MTL/image audit and limitations |
| `face_data.npz` | All original-face aligned features and flags; 0-based `face_vertices` |
| `components.csv` | C ranks, face counts and spatial extent |
| `boundary_loops.csv` | L ranks, perimeter, closed/chain/branch type and centers |
| `nonmanifold_vertices.csv` | Non-manifold XYZ vertices and fan counts |
| `candidate_regions.csv` | R grouped candidates and score details |
| `texture_pale_regions.csv` | T texture/color patches and Lab statistics |
| `expert_labels.json` | Human review state and SHA-protected evidence |
| `expert_reference_seeds.npz` | **Only explicitly reviewed** unwanted face mask and natural-boundary-adjacent mask |
| `combined_diagnostic_faces.ply` | General color-coded diagnostic overlay |
| `texture_mapped_faces_APPROX.ply` | Sampled single face color, not lossless UV texture |
| `texture_pale_chroma_overlay.ply`, `texture_regions_top20_colored.ply` | Texture diagnostic overlays |
| `L001_boundary.ply` ... `L005_boundary.ply` | Five largest boundary outlines |
| `inspection_v11.html` | Self-contained approximate interactive visualization |
| `self_intersections_SELECTED_RED.ply`, `self_intersecting_faces.csv` | Only if PyMeshLab successfully selected faces |
| `texture_crosscheck.png` | Only after `texture-figure` command |

# 6. Error cases and safeguards

| Case | Behavior |
|---|---|
| Missing source mesh | `FileNotFoundError`; nothing diagnosed. |
| Empty/nonfinite OBJ or invalid face index | `ValueError`; no silent numerical fix. |
| OBJ quads or other polygons | Reject; triangulate explicitly with traceable mapping. |
| Missing image, UV or incomplete UV triplets | Geometry analysis continues; texture status `NOT_AVAILABLE`. |
| Image exists but is WEBP instead of scanner original | `PROVISIONAL_SOURCE_NOT_ORIGINAL`; never call image artifact a confirmed defect. |
| JPEG provided, but provenance not independently established | `TEXTURE_PROVIDED_UNVERIFIED`; MTL association audited separately. |
| Texture has UV coordinates outside [0,1] | Count/report UV-out-of-bounds; samples are clamped as an approximation, not reliable original mapping. |
| PyMeshLab absent or import mismatch | `NOT_TESTED` with explicit reason; never report `0` intersections. |
| Different input SHA when seeding labels/exporting regions | Reject operation. |
| Same source but changed image or algorithm version in reused output folder | Reject label overwrite; choose a new `--out` folder. |
| Unknown region/invalid expert label | Reject, leave labels unchanged. |
| Non-watertight anatomical skull | Measure and report; never automatically fill holes. |
| Sparse/noisy/smooth patch | Candidate flag only; expert anatomical verification required. |

# 7. Tests and validation

`python -m pytest -q` currently runs **14 tests** covering edge incidence, boundary cycles, disconnected components, point-contact vertex fans, UV coordinate mapping, preservation of source hashes, review persistence and fingerprints, missing texture, non-triangle OBJ rejection, duplicate faces, non-manifold edges, and a synthetic baseline. Tests **do not validate anatomical classification**.

The real-skull regression used the uploaded original OBJ (SHA-256 `f0d3c8f2...ae79f7886f8`) and uploaded WEBP: **85,148 vertices, 164,121 faces, 37 components, 64 boundary regions, 2 non-manifold vertices, 62 texture-color regions, 50 candidate groups**. The protected review mask contains 1,337 confirmed unwanted faces and 3,125 faces adjacent to two natural boundaries. The independent JPEG run performed on the user's Windows machine is documented separately; PyMeshLab is not installed in this build environment.

# 8. Starting Phase 2 without contaminating Phase 1

Develop `src/forensic3d/detection/` only when the implementation exists. It should read the immutable JSON/NPZ/CSV outputs and create a **separate unified candidate registry**. It should never recalculate different geometry silently or overwrite labels. The distinction is: *inspection measures*, *detection proposes*, *classification decides with uncertainty*, *correction proposes reversible edits*, *validation confirms preservation*.
