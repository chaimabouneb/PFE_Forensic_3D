# End-to-end architecture and interfaces

## Design decision: one modular Python application, not microservices

A local Python package with stage boundaries is better for this academic/offline 3D mesh workflow than independent network services. Geometry data are large, the steps share per-face IDs, and forensic provenance and reproducibility are easier in one process. If a GPU model later requires a separate process, stage interfaces can be retained without changing the data schema.

## Target pipeline

| Phase | Purpose | Input | Output | Status |
|---|---|---|---|---|
| 00 Acquisition | Receive scanner OBJ/MTL/image and optional scanner metadata | VXelements export | Immutable source + hash | External |
| 01 Inspection | Geometric/topology/texture measurements, candidate region visualization | OBJ/STL/PLY, optional UV texture | `inspection_v11.json`, `face_data.npz`, region lists/overlays, expert labels | Implemented |
| 02 Detection | Merge C/L/T/R and intersection evidence into a unified candidate registry; add multi-scale geometric and texture methods | Inspection outputs | `candidates.json`, per-face/region feature table | Planned |
| 03 Classification | Distinguish likely defect, accepted anatomy, uncertain; class and cause separate | Candidates + expert-labeled data | `predictions.json`, model/rule version | Planned |
| 04 Correction | Propose selective reversible edits after expert approval; avoid touching accepted anatomy | Approved candidate + original source | Proposed new mesh + edit mask + change log | Planned |
| 05 Validation | Compare original vs proposal, assess landmark preservation and anatomical features | Original + proposal + ground truth | QA metrics + expert acceptance decision | Planned |

## Data contracts

**Immutable input manifest:** original filename, SHA-256, OBJ vertex/face order, format, image SHA-256, texture path/MTL association, unit status (`UNKNOWN` unless externally verified).

**Inspection report:** counts + feature definitions + region table + evidence status; `NOT_TESTED` is not zero. Origin scanner coordinates are unchanged.

**Face arrays:** one element per original triangle; face ID is 0-based. `face_data.npz` stores shape-quality, normal-change proxy, boundary proximity, component ID, candidate ID, texture region, Lab-derived flags, and UV triplets.

**Expert decision:** source fingerprint, region ID and type, scope of judgment, label, reviewer and notes. For the current code, C/L IDs are stable for the same geometry/algorithm. R/T regions are heuristic and may change after a different texture or threshold; never transfer them by name across runs.

**Correction proposal (future only):** preserve original source in read-only storage; modification masks and a reversible operation log; proposed mesh is an additional artifact, never an overwrite.

## Rule for forensic safety

A geometric indicator is never itself an anatomical diagnosis. Unknown tissue, holes, physical breakage, support-plate contamination or VXelements hole filling requires additional evidence. Natural foramina, orbits and legitimate bone discontinuities must be explicitly preserved until reviewed.
