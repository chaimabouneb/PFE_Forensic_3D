# Forensic3D Cleaning Pipeline

**Implemented stage: 01 / Read-only Mesh Inspection (v1.1.1).** The later detection, classification, correction and verification stages are designed but **not implemented** in this package. All inputs remain unchanged. No output is an anatomical diagnosis.

## Full pipeline, minimal architecture

```text
External scan + OBJ / MTL / image
           |
  01 INSPECTION         [implemented: topology, geometry, UV/color, review]
           |
  02 DETECTION          [planned: unified topology/texture/geometric candidate registry]
           |
  03 CLASSIFICATION     [planned: expert-aware defect taxonomy + uncertainty]
           |
  04 CORRECTION         [planned: reversible proposals only for approved defects]
           |
  05 VALIDATION         [planned: geometry + anatomical preservation + audit trail]
           |
  Traceable forensic output (source + versions + accepted changes + review)
```

Only stage 01 is present in `src/forensic3d/inspection/`. Add subsequent sibling packages **when actual implementations exist**; do not maintain empty placeholder code.

## Minimal files

```text
Forensic3D_Cleaning_Pipeline/
├── README.md
├── pyproject.toml                # single dependency/build configuration
├── .gitignore                    # excludes models, textures, generated outputs
├── src/forensic3d/
│   ├── __main__.py               # python -m forensic3d
│   ├── cli.py                    # inspect / export / label / texture-figure
│   └── inspection/
│       ├── io.py                 # OBJ/STL/PLY reading, file fingerprint
│       ├── topology.py           # mesh connectivity, loops, manifold checks
│       ├── features.py           # geometry, UV, color, kNN/PCA measurements
│       ├── regions.py            # heuristic candidates, texture grouping
│       ├── review.py             # expert labels with provenance safety
│       ├── visualize.py          # CSV/PLY/HTML outputs
│       ├── texture_figure.py     # optional UV-to-3D figure
│       └── pipeline.py           # orchestration, summaries, output contracts
├── reference/
│   └── tete_verified_regions.json # skull-specific evidence, SHA256 checked
├── tests/
│   ├── fixtures/synthetic_specimen_with_defects.ply
│   ├── test_inspection.py
│   └── test_safety.py
└── docs/
    ├── ARCHITECTURE.md
    ├── CODE_DOCUMENTATION.md
    ├── CODE_DOCUMENTATION.pdf
    ├── ALGORITHMS_AND_REFERENCES.md
    ├── ALGORITHMS_AND_REFERENCES.pdf
    └── CODE_AUDIT.md
```

**Not included:** original `tete.obj`, JPEG/WEBP, prior bulky generated HTML, legacy v1/v1.1 duplicate scripts, old demos and output snapshots. Keep them in your own `data/` and `outputs/` outside version control.

## Install (Windows PowerShell)

```powershell
cd "C:\path\to\Forensic3D_Cleaning_Pipeline"
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[test,figures]"
# Optional, for PyMeshLab self-intersections:
python -m pip install pymeshlab
python -m pytest -q
```

## Inspect your original skull

Keep `tete.obj`, `tete.mtl`, and original `tete.jpg` in the same directory if possible. Set real Windows paths.

```powershell
python -m forensic3d inspect "C:\path\to\tete.obj" `
  --texture "C:\path\to\tete.jpg" `
  --material-original "C:\path\to\tete.mtl" `
  --intersections `
  --seed-labels "reference\tete_verified_regions.json" `
  --out "outputs\tete_jpg_inspection"
```

`--seed-labels` is **optional and ONLY for your exact reviewed `tete.obj`**. It verifies its SHA-256 before importing the 36 confirmed unwanted components and 64 preserved/reviewed boundary labels. For a different skull, omit it: all new regions remain `UNCERTAIN`. Re-run with a different `--out` folder when texture, code version or sample changes; the system protects prior labels against silent overwrites.

Use the `--intersections` switch only when `pymeshlab` is available. If unavailable, the JSON explicitly marks `NOT_TESTED` rather than claiming zero intersections.

## Examine and review individual regions

```powershell
python -m forensic3d export "outputs\tete_jpg_inspection" T001 --mesh "C:\path\to\tete.obj"
python -m forensic3d export "outputs\tete_jpg_inspection" L001 --mesh "C:\path\to\tete.obj"
python -m forensic3d label "outputs\tete_jpg_inspection" T001 UNCERTAIN --comment "Compare original JPEG with mandibular patch"
python -m forensic3d texture-figure "C:\path\to\tete.obj" "C:\path\to\tete.jpg" "outputs\tete_jpg_inspection"
```

Import source OBJ and the exported `REGION_*.ply` together in MeshLab. Overlays use the same scanner coordinates; do not manually align them. Face indices are **zero-based** in the original input face order.

## Documentation

- **`docs/ARCHITECTURE.md`**: complete target pipeline and module handoffs.
- **`docs/CODE_DOCUMENTATION.md` / PDF**: every public helper, commands, schemas, tests and error cases.
- **`docs/ALGORITHMS_AND_REFERENCES.md` / PDF**: mathematical descriptions, decision logic, thresholds, limitations, literature and source links.
- **`docs/CODE_AUDIT.md`**: what changed from v1.1 and what remains unresolved.

## Scientific limits

- A boundary is not necessarily a hole or defect. The accepted 64 skull boundaries are preserved.
- Pale or smooth texture regions are review candidates, **not proof of automatic VXelements fill**.
- The texture sampler uses four interior samples per triangle; it is not a fully texture-rendered mesh.
- The normal-angle `curvature` legacy field is **not mean or Gaussian curvature**.
- CIE Lab `b*` threshold is used for the historical `texture_pale_low_chroma` flag; **`b*` measures yellow-blue position, not true C* chroma**. The old field name is retained for report compatibility.
- The current weighted score is a heuristic, **not a probability** or trained classifier.
- Repair and real anatomical validation belong to later stages.
