# Milestone 2 — Component Library Dependency & Migration Report

**Date**: 2027-01-01  
**Source**: `D:\img2threejs\components\`  
**Target Repository**: `D:\img2threejs-components\` (local independent Git repository for `img2threejs-components`)

---

## 1. Current `components/` Inventory

- **Total Components**: 30 procedural Three.js TypeScript components across 9 categories:
  - `appliances/` (6): `ac-unit`, `ceiling-fan`, `geyser`, `refrigerator`, `washing-machine`, `water-purifier`
  - `architecture/` (1): `terrazzo-floor-tile`
  - `bathroom/` (3): `chrome-water-taps`, `squat-toilet`, `wall-washbasin`
  - `characters/` (1): `human-character-rigged` (includes `characterAnimator.ts`, `createHead.ts`)
  - `decor/` (2): `mirror-shelf`, `wall-clock`
  - `electronics/` (2): `crt-tv`, `laptop`
  - `furniture/` (9): `bed-frame`, `dressing-table`, `metal-cupboard`, `wardrobe`, `plastic-chair`, `metal-rack`, `coffee-table`, `laptop-table`, `tv-stand`, `wooden-desk` *(10 items across `beds/`, `cabinets/`, `chairs/`, `shelves/`, `tables/`)*
  - `kitchen/` (4): `gas-stove`, `kitchen-sink`, `lpg-cylinder`, `pressure-cooker`
  - `lighting/` (1): `wall-bulb-light`
- **Shared Utilities**: `_shared/materials.ts` (procedural wood textures, steel material, floor contact shadow helpers).
- **Metadata & Schemas**: `registry.json` (`kind: "img2threejs.component-registry"`, `version: 1`, 30 entries), `manifest.schema.json`, `README.md`.

## 2. Internal & External Dependencies

- **External Runtime Dependency**: Every component `factory.ts` imports `import * as THREE from 'three'` (`three@0.186.1`).
- **Internal Relative Imports**:
  - 7 components (`plastic-chair`, `metal-rack`, `coffee-table`, `laptop-table`, `tv-stand`, `kitchen-sink`, `pressure-cooker`) import `../../_shared/materials.ts` or `../../../_shared/materials.ts`.
  - `human-character-rigged/factory.ts` imports `./createHead.ts`.
  - Every `index.ts` re-exports `{ <factoryFn>, <factoryFn> as createComponent } from './factory.ts'`.
- **Engine References in `img2threejs-skill`**:
  - `modes/mode-a/SKILL.md` and `modes/mode-b/SKILL.md`: instruct agents to check `components/registry.json`.
  - `scripts/components/validate_registry.py` and `scripts/components/discover_components.py`: previously defaulted to `<repo_root>/components/registry.json`.
  - `tests/components/test_component_registry.py`: tested `components/` directly inside `img2threejs-skill`.
  - `runtime/server/preview-server.mjs` and `workspaces/aswath/projects/my-house/`: **0 TypeScript/MJS imports** to `components/`. `my-house` is completely self-contained and will remain untouched.

## 3. Integration Strategy Decision (Section 8)

| Option | Maintainability | Offline / Reproducibility | Write Isolation | Verdict |
|---|---|---|---|---|
| **Git Submodule + Path Resolver** | High (clean repo boundary, version-pinned commit SHA) | Works offline once cloned; reproducible commit lock | Read-only from engine unless explicitly pushed by maintainer | **Recommended** |
| **Git Subtree** | Low (mixes component git history into engine) | Offline | Risk of accidental engine edits | Reject |
| **npm Package (`@img2threejs/components`)** | Medium (requires npm publish before local Python/TS tools see changes) | Requires `node_modules` resolution for Python scripts | High | Defer to optional distribution |

**Chosen Approach**:
1. Extract the component library into a standalone Git repository (`D:\img2threejs-components`) preserving the exact relative depth (`src/` or root category folders — preserving category folders under `components/` or `src/` with `_shared/materials.ts` at the same relative depth so zero working factory imports break).
   - Specifically, keeping `src/<category>/...` AND `src/_shared/materials.ts` preserves the exact `../../_shared/materials.ts` and `../../../_shared/materials.ts` relative paths!
2. In `img2threejs-skill`, add `scripts/components/component_library.py` and `config/component-library.json` to resolve the official component library cleanly via:
   1. `IMG2THREEJS_COMPONENTS_DIR` environment variable
   2. Sibling local repository `../img2threejs-components`
   3. Optional local submodule mount `./components`
3. Once `img2threejs-components` is published to GitHub, developers can mount it via `git submodule` or clone it as a sibling directory, with pinned version metadata in `config/component-library.json`.
