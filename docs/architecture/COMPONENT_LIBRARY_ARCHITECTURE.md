# Central Component Library Architecture (`img2threejs-components`)

## 1. Overview

`img2threejs` separates **shared generation tooling** (`forge/`, `grimoire/`, `runtime/` in `img2threejs-skill`), the **official reusable 3D component library** (`img2threejs-components`, extracted from `components/` in Milestone 2), and **isolated developer projects** (`workspaces/<owner>/projects/<project>/`).

## 2. Official Component Repository & Engine Integration

- **Independent Repository**: `img2threejs-components` (local checkout `../img2threejs-components` or Git submodule mount `./components`).
- **Engine Configuration**: `config/component-library.json` pins `expectedMajorVersion` (`1`) and `expectedVersion` (`1.0.0`).
- **Resolver**: `scripts/components/component_library.py` resolves `IMG2THREEJS_COMPONENTS_DIR`, sibling `../img2threejs-components`, or `./components`, and verifies version compatibility.
- **Registry**: `registry/registry.json` (30 reusable procedural Three.js TypeScript components across `appliances/`, `architecture/`, `bathroom/`, `characters/`, `decor/`, `electronics/`, `furniture/`, `kitchen/`, `lighting/`, plus `src/_shared/materials.ts`).
- **Validation**:
  ```bash
  python3 scripts/components/validate_registry.py
  ```
  Checks unique IDs, existing `index.ts` / `factory.ts` entrypoints, valid relative imports, valid dependencies, and zero legacy `work/` references.
- **Discovery CLI**:
  ```bash
  python3 scripts/components/discover_components.py --query chair --category furniture
  ```
  Deterministically searches the official `registry/registry.json` by keyword and category so Mode A and Mode B agents reuse existing components before generating new ones.
- **Submission Manifest Contract**: `schemas/manifest.schema.json` (in `img2threejs-components`) defines the `component.manifest.json` format used by project-local reusable components and future community PR automation.

## 3. Component Reuse in Mode A & Mode B

- **Mode A**: Before generating a new object, run `discover_components.py`. If an equivalent component exists, reuse or parameterize it; otherwise generate a new independent component inside `workspaces/<owner>/projects/<project>/` and submit it via PR to `img2threejs-components` when intended for shared reuse.
- **Mode B**: For each unique physical object identified in a room/environment, search the official registry first, reuse matching components, generate missing ones via Mode A, and keep room-specific transforms/placements inside `workspaces/<owner>/projects/<project>/`.

## 4. Workspace Isolation & Contribution

- Project-specific room layouts and private reference images stay inside `workspaces/<owner>/projects/<project>/` (Git-ignored).
- Official shared components live in `img2threejs-components`, are validated by CI (`validate_registry.py`, Python tests, `smoke_test_components.mjs`, `tsc --noEmit`), and require maintainer PR approval before merging.
