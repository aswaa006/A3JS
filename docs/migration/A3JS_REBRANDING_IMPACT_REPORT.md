# A3JS Rebranding Impact Report

**Date**: 2027-01-01  
**Target Brand**: **A3JS**

---

## 1. Official Naming Mapping

| Ecosystem Component | Legacy Name | Official A3JS Name |
|---|---|---|
| Core Engine | `img2threejs` / `img2threejs-skill` | **A3JS** (`https://github.com/aswaa006/A3JS`) |
| Component Library Repo | `img2threejs-components` | **A3JS-components** (`https://github.com/aswaa006/A3JS-components`) |
| Component npm Package | `@img2threejs/components` | **`@a3js/components`** |
| Public Web Platform | `img2threejs-platform` | **A3JS-platform** (`https://github.com/aswaa006/A3JS-platform`) |
| Public Gallery | — | **A3JS Explore** |
| Developer Dashboard | — | **A3JS Dashboard** |

## 2. Files Updated for A3JS Branding

### Core Engine (`D:\img2threejs`)
- `README.md`: Updated product header/repo URLs to A3JS (`https://github.com/aswaa006/A3JS`) with legacy `img2threejs` note.
- `package.json`: Updated `repository`, `bugs`, `homepage`, and keywords to `aswaa006/A3JS` (preserving `bin.img2threejs` CLI compatibility).
- `config/component-library.json`: Updated repository URL to `https://github.com/aswaa006/A3JS-components.git` and added `A3JS-components` to local path resolution.
- `scripts/components/component_library.py`: Supports both `A3JS_COMPONENTS_DIR` (primary) and `IMG2THREEJS_COMPONENTS_DIR` (legacy fallback), plus `../A3JS-components` and `../img2threejs-components`.
- `docs/architecture/ECOSYSTEM_ARCHITECTURE_AND_ROADMAP.md` & `docs/architecture/COMPONENT_LIBRARY_ARCHITECTURE.md`: Updated ecosystem naming to A3JS (`A3JS`, `A3JS-components`, `A3JS-platform`, `A3JS Explore`, `A3JS Dashboard`).

### Component Library (`D:\img2threejs-components`)
- `package.json`: Package renamed to `@a3js/components` (version `1.0.0` retained; component factory APIs are 100% unchanged), repository URL set to `https://github.com/aswaa006/A3JS-components.git`.
- `README.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `docs/COMPONENT_GUIDELINES.md`, `docs/COMPONENT_API.md`, `.github/PULL_REQUEST_TEMPLATE.md`: Updated branding to **A3JS-components** / `@a3js/components`.
- `schemas/manifest.schema.json`: Supports both `"a3js.component-manifest"` and legacy `"img2threejs.component-manifest"`.

## 3. Preserved for Backward Compatibility (Unchanged)

- Local directory paths (`D:\img2threejs`, `D:\img2threejs-components`) remain intact.
- Mode A and Mode B names, `forge/`, `grimoire/`, `SKILL.md` generation logic, and `bin/img2threejs.mjs` CLI binary remain intact.
- All 30 component IDs, factory function names, and `registry/registry.json` entries remain identical.
- Historical migration docs (`docs/migration/LEGACY_WORK_DIRECTORY_AUDIT.md`, `MILESTONE2_COMPONENT_EXTRACTION_PLAN.md`) remain untouched.
- `workspaces/aswath/projects/my-house/` remains completely untouched.
