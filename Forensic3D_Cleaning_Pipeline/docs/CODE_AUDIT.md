# Source review and cleanup log

**Reviewed:** original `Forensic3D_Inspector_v1_1/inspector_v11.py` (approximately 580 lines), four auxiliary scripts and eight upstream unit tests, plus source artifacts from v1 and validation utilities.

## What remains implemented

- `obj_read`, Trimesh STL/PLY loading and geometric indexing, SHA-256, MTL audit.
- Edge-connected components, boundary edges and regions, non-manifold edges and one-ring non-manifold vertices, winding, duplicate and degenerate triangle checks.
- Area, normalized triangle quality, local normal-change proxy, nearest-boundary-vertex distance, kNN spacing and local PCA planarity.
- UV-to-image barycentric sampling (four samples/face), CIELAB and Delta E76 metrics, color patches.
- Heuristic candidate-region grouping; separate texture regions; optional PyMeshLab self-intersection face selection, source coordinate mapping.
- JSON, CSV, NPZ, PLY and standalone Plotly HTML visual outputs; explicit review labels and region export.
- Optional 2D UV-to-3D texture crosscheck figure.

## Changes and reasons

| Before | After | Reason |
|---|---|---|
| One large `inspector_v11.py`, 3 helper scripts | A small `src/forensic3d/inspection/` package and one CLI | Clear responsibilities, fewer entry points |
| Unconditional C002-C037 expert labeling on every mesh | New samples default `UNCERTAIN`; optional SHA-checked `--seed-labels` | Avoid false expert ground truth on unrelated specimens |
| All non-main faces auto-exported as confirmed unwanted | Only explicitly reviewed `CONFIRMED_UNWANTED` faces appear in the reference mask | No training-label leakage |
| Two largest loops automatically exported as natural seed mask | Only loops explicitly reviewed as `NATURAL_ANATOMY` are exported | No anatomy assumptions on other skulls |
| R/T labels could be silently reused after changing texture | Analysis fingerprint protects existing result folder; use a new output folder | Prevent stale expert labels |
| Self-intersection centroid matching allowed duplicate correspondence | Ambiguous imported-to-source face mapping now raises an error | Forensic traceability |
| Separate scripts with incompatible args | Unified `python -m forensic3d inspect/export/label/texture-figure` | Simpler deployment |
| Generated HTML, PLY, NPZ, texture copies in code ZIP | All generated on demand to chosen output folder | Minimal source ZIP, no source skull leakage |
| 8 tests | 14 tests; includes seed hash, label preservation, missing UV, invalid topology cases | Better safety coverage |

## Regression on actual skull (WEBP supplied in conversation)

| Indicator | Refactored result | Earlier v1.1 WEBP result |
|---|---:|---:|
| Source SHA-256 | `f0d3c8f2...ae79f7886f8` | Same |
| Geometric vertices | 85,148 | 85,148 |
| Faces | 164,121 | 164,121 |
| Components | 37 | 37 |
| Boundary loops | 64 | 64 |
| Non-manifold vertices | 2 | 2 |
| WEBP texture regions | 62 | 62 |
| Combined candidate groups | 50 | 50 |
| Confirmed unwanted reference faces (explicit seed) | 1,337 | 1,337 |
| Protected natural boundary-adjacent faces (explicit seed) | 3,125 | 3,125 |

**Test environment limitation:** the actual original JPEG was used in the user's latest Windows run, not present in this build environment; we do not replace its 52 candidate groups with WEBP results. PyMeshLab is unavailable in this build container; optional self-intersection code remains executable on the user's installed Windows environment, but this refactor has not rerun that optional path. The user's previous PyMeshLab JSON found six source faces.

## Outstanding technical debt, deliberately not hidden

1. `texture_pale_low_chroma` uses CIELAB b* (yellow/blueness), not true color chroma C*. Legacy name retained to preserve result compatibility; rename with migration in Phase 2.
2. `curvature` is a mean neighboring-normal-angle proxy, not a differential curvature estimate.
3. The four-point texture sampler is approximate; it does not model specular lighting, scanner calibration, full per-pixel atlas masks or UV seams robustly.
4. Region thresholds and weights are exploratory, not validated on independent skulls. The `R###` grouping omits some individual topology and large texture candidates; Phase 2 must use a unified registry.
5. This is **not** a general robust surface self-intersection implementation: optional PyMeshLab selection has algorithm-dependent tangency semantics; independent CGAL verification remains desirable.
6. Material audit parses simple `map_Kd` lines; sophisticated MTL options/multi-material mapping need tests on other source formats.
7. The raw OBJ loader intentionally rejects non-triangular polygons. Triangulation must be done explicitly with source-to-face mapping if needed.
8. No clinical/forensic validation and no automated corrections.
