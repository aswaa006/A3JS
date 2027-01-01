# Mode B — Complete Scene & Environment Generation (`img2threejs`)

Mode B reconstructs a complete, bounded architectural environment (living room, bedroom, office,
classroom, laboratory, shop, etc.) from one or multiple photographs (typically North/South/East/West
plus optional corner/close-up photos) into a modular, editable, procedural Three.js TypeScript scene.

**Core Principle:** Every physical object, every architectural element, and environment lighting
receives the same rigorous specification, staged procedural generation, rendering, and visual
validation. Mode B wraps—never replaces—the Mode A object-generation engine.

## Modular Project Structure

```text
<scene-project>/
├── references/                 # Original preserved photographs (north, south, east, west, extra)
├── scene-analysis/
│   ├── scene-state.json        # Resumable Mode B checklist & per-asset queue
│   ├── scene-sculpt-spec.json  # SceneSculptSpec (unified room understanding)
│   ├── camera-poses.json       # Registered cameras, shared landmarks, overlap & confidence
│   ├── object-registry.json    # Cross-view physical object identity & unresolved flags
│   ├── architectural-registry.json
│   └── spatial-layout.json     # Shared world-coordinate transforms & spatial relationships
├── assets/<object-id>/         # Full Mode A run per unique physical object
│   ├── .img2threejs/state.json
│   ├── object-sculpt-spec.json
│   ├── createModel.ts
│   ├── renders/
│   ├── validation/
│   └── versions/               # Versioned snapshots for rollback
├── architecture/<arch-id>/     # 8-stage architectural run per component
│   ├── architecture-sculpt-spec.json
│   ├── create<Component>.ts
│   ├── renders/
│   ├── validation/
│   └── versions/
├── environment/
│   ├── materials/              # Shared reusable material definitions
│   ├── lighting/               # environment-lighting-spec.json & lighting validation
│   ├── atmosphere/
│   └── textures/
├── scene/
│   ├── scene-config.ts
│   ├── asset-registry.ts
│   ├── spatial-layout.ts
│   ├── camera-config.ts
│   ├── scene-assembly.ts
│   └── render_scene.mjs        # Playwright multi-view renderer
├── final-renders/              # north-view.png, south-view.png, east-view.png, west-view.png, comparison-sheet.png
└── reports/                    # scene-analysis-report.md, generation-report.md, validation-report.md
```

## Staged Workflow

1. **Initialize project**: `python3 forge/scene/init_project.py <project-dir> --name "<Room Name>" --ref north=north.jpg ...`
2. **Multi-view intake & camera registration** (`grimoire/scene/multi_view_intake.md`):
   - Run `forge/stage1_intake/probe_image.py` & `check_reference_admission.py` on every photograph.
   - Author `camera-poses.json` (shared visual landmarks, overlap, world coordinate alignment, declared vs. estimated poses, confidence) and validate with `python3 forge/scene/register_cameras.py`.
3. **Unified scene understanding & cross-view object identity**:
   - Author `scene-sculpt-spec.json`, `object-registry.json`, `architectural-registry.json`.
   - Validate with `python3 forge/scene/validate_scene_spec.py`. Resolve or explicitly flag `unresolved` associations before generation.
4. **Architectural generation** (`grimoire/scene/architecture_pipeline.md`):
   - Author `ArchitectureSculptSpec` per component, validate with `forge/scene/validate_arch_spec.py`, generate starter factory via `forge/scene/generate_arch_factory.py`, refine through the 8 architectural stages, render, and visually verify each component.
5. **Individual object generation (Mode A)**:
   - For each unique physical object in priority order (major furniture → electronics/appliances → storage → smaller furniture → decor → accessories), run the complete original Mode A workflow (`forge/state.py init`, `forge/next.py`, `ObjectSculptSpec`, 8 sculpting passes, Playwright render & visual review) inside `assets/<object-id>/`.
6. **Spatial layout & geometry-aware validation**:
   - Validate `spatial-layout.json` via `python3 forge/scene/validate_spatial.py` (classifies `confirmed-intersection`, `possible-intersection`, `intended-overlap`, `uncertain-contact`).
7. **Environment lighting & assembly** (`grimoire/scene/lighting_and_assembly.md`):
   - Author `environment-lighting-spec.json` and validate via `forge/scene/validate_lighting.py`.
   - Assemble the editable scene via `forge/scene/assemble_scene.py`, render all declared viewpoints, build comparison sheets, and iteratively refine affected components.
8. **Dependency-aware updates**:
   - Use `python3 forge/scene/asset_manager.py` to snapshot validated versions, compute impacted dependents on edits, and roll back if needed.
