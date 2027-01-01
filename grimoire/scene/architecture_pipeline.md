# Mode B — Architectural Generation Pipeline (`ArchitectureSculptSpec`)

Architectural components are **first-class procedural models**, never background boxes.
Every floor, wall, ceiling, door, window, column, archway, and built-in cabinet must have its own
directory under `architecture/<arch-id>/` and pass all 8 stages below.

## 1. Architectural Decomposition
- **Floor (`FLOOR_001`)**: Boundaries, thickness, tile/plank layout, grout joints, baseboards/skirting, thresholds.
- **Walls (`WALL_NORTH_001`, ...)**: Thickness, height, corner miter/intersections, paint/plaster/panel textures, skirting, recesses/niches.
- **Ceiling (`CEILING_001`)**: Elevation, beams, false-ceiling coves, decorative mouldings, fixture cutouts.
- **Doors (`DOOR_001`, ...)**: Opening, outer jamb/frame, door leaf panel, hinges, handle/lockset, threshold, open/closed angle.
- **Windows (`WINDOW_001`, ...)**: Opening, frame, mullions/transoms, glass pane (`MeshPhysicalMaterial` transmission/reflectivity), sill, grills, curtains/rods.
- **Built-ins / Columns**: Pillars, archways, wall-mounted cabinets, shelving.

## 2. The 8 Architectural Sculpting Stages
1. `structural-blockout` — Generate starter factory via `forge/scene/generate_arch_factory.py` and verify world bounds.
2. `dimensional-refinement` — Refine proportions, openings, and wall-to-wall/floor contacts.
3. `architectural-detailing` — Add frames, sills, skirting, recessed panels, beams, and mouldings.
4. `surface-material` — Procedural canvas/normal/roughness maps (tile grid, wood plank, plaster, glass).
5. `fine-detailing` — Hinges, handles, grout bevels, curtain folds, outlet plates.
6. `lighting-interaction` — Verify shadow casting/receiving, window light transmission, and bounce response.
7. `functional-elements` — Expose door/window hinge pivots and attachment sockets.
8. `optimization-validation` — Render component (`architecture/<id>/renders/`), visually compare with reference crops, refine until passing, and record validation (`architecture/<id>/validation/`).
