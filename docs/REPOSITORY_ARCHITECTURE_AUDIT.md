# Repository Architecture Audit (`img2threejs`)

## 1. Executive Summary

`img2threejs` is a dual-mode, agent-driven **Image-to-Three.js** reconstruction system that converts reference photographs into editable, procedural TypeScript (`THREE.Group` factories) backed by deterministic Python validation and Playwright visual inspection.

The repository currently hosts four distinct layers mixed across root, `forge/`, `.agents/`, and `work/`:
1. **Core Reconstruction Engine (`SKILL.md`, `forge/`, `grimoire/`)**: Mode A (individual object/character) and Mode B (`forge/scene/` multi-view room/environment).
2. **Skill & Prompt Interfaces (`.agents/skills/`, `skills/`, `IMG2THREEJS_CHATGPT_MASTER_INSTRUCTIONS.md`)**: Antigravity wrappers, M.C.M.T blueprint extraction, and ChatGPT-to-Antigravity prompt generation.
3. **Generated House & Asset Projects (`work/`, 9 directories)**: 2 Mode A projects (`chair-test-run`, `character-mode-a`) and 7 Mode B room projects forming **one connected, walkable house**.
4. **House-Wide Interactive Viewer (`work/room-mode-b/scene/preview-server.mjs`, `combined-house-assembly.ts`, `characterController.ts`)**: Currently hosted inside the living room project (`room-mode-b`) rather than a dedicated house-level directory.

---

## 2. Complete Repository Map

```text
img2threejs/
├── SKILL.md                                 # Canonical Mode A skill + Mode B routing
├── CLAUDE.md / AGENTS.md                    # Shared repo & Windows/Antigravity rules
├── IMG2THREEJS_CHATGPT_MASTER_INSTRUCTIONS.md # Single-file ChatGPT prompt architect instructions
├── CHATGPT_SETUP.md / README.md             # Onboarding & project documentation
├── .agents/skills/                          # Antigravity skill wrappers (img2threejs, generic-extract, chatgpt-prompt-generator)
├── skills/generic-extract-skill.md          # M.C.M.T extraction blueprint skill
├── forge/                                   # Deterministic Python CLI, validators, gates & Mode B scene tools
│   ├── state.py, next.py, preflight.py, route.py
│   ├── stage0_route/ .. stage6_compose/     # Mode A staged pipeline
│   ├── scene/                               # Mode B scene/camera/arch/spatial/lighting/asset tooling
│   ├── materials/, textured/, _shared/      # Shared registry, optional GLB, state/policy helpers
│   └── tests/                               # Python unittest suite (2,056 tests)
├── grimoire/                                # Routed reference guides (intake, build, character, review, scene)
├── docs/                                    # Architecture, Mode B spec, install, plugins, materials
├── runtime/scripts/                         # Opt-in Three.js action/detail/export runtime (.mjs)
├── integrations/                            # Experimental GLB character, mesh3d, and vision adapters
├── bin/, scripts/, tests/, assets/, .github/
└── work/                                    # Generated Mode A assets & 7-room connected Mode B house
```

---

## 3. Core Skill Hierarchy

1. **Root `SKILL.md`**: Authoritative Mode A instruction set (`procedural-generic` and `procedural-character`).
2. **`.agents/skills/img2threejs/SKILL.md`**: Antigravity workspace entrypoint; routes **Mode A** to `SKILL.md` and **Mode B** to `docs/SCENE_MODE.md` + `forge/scene/`, and documents Windows 11 Python/Node constraints.
3. **`CLAUDE.md` & `AGENTS.md`**: Governance rules (procedural-only contract, mandatory screenshot gate, Windows/POSIX boundaries, preservation of `SKILL.md`).
4. **`skills/generic-extract-skill.md` & `.agents/skills/generic-extract/SKILL.md`**: M.C.M.T (Macro, Components, Materials, Topology) JSON blueprint extraction skill.
5. **`IMG2THREEJS_CHATGPT_MASTER_INSTRUCTIONS.md` & `.agents/skills/chatgpt-prompt-generator/`**: Pre-execution prompt-engineering layer that turns user photos into Antigravity-ready Mode A/B prompts.

---

## 4. Mode A — Individual Object & Character Architecture

- **Orchestration**: `forge/state.py` (initializes/updates `.img2threejs/state.json`) and `forge/next.py` (routes pending mandatory steps).
- **Stage 1 (`forge/stage1_intake/`)**: `probe_image.py`, `check_reference_admission.py`, `build_detail_inventory.py`, `extract_pbr_evidence.py`, `extract_landmarks.py`, `material_region_analysis.py`.
- **Stage 2 (`forge/stage2_spec/`)**: `new_sculpt_spec.py`, `validate_sculpt_spec.py` (`ObjectSculptSpec` with `detailInventory`, macro/meso/micro decomposition, `humanoid_proportions.py`, `hair_profile.py`).
- **Stage 3 (`forge/stage3_build/`)**: `orchestrate_passes.py` + `generate_threejs_factory.py` driving the **8 sculpting passes** (`blockout → structural → form → material → surface → lighting → interaction → optimization`) to emit `createModel.ts` (`THREE.Group`).
- **Stage 4 (`forge/stage4_review/`)**: Playwright render (`capture_threejs_playwright.py` / project `render_*.mjs`), `diagnose_render.py`, `make_comparison_sheet.py`, `material_gate.py`, `geometry_integrity.py`, `self_intersection.py`, `append_review.py`.
- **Stage 5–6 (`forge/stage5_rig/`, `forge/stage6_compose/`)**: Optional character rigging/animation runtime and multi-asset composition.

---

## 5. Mode B — Complete Scene & Environment Architecture

Documented in `docs/SCENE_MODE.md` and `grimoire/scene/` and implemented in `forge/scene/` (100% Python stdlib, no `fcntl`):
1. **Init & State**: `forge/scene/init_project.py` & `forge/scene/state.py` (`scene-state.json`).
2. **Multi-View Camera Registration**: `forge/scene/register_cameras.py` validates `camera-poses.json` (shared landmarks, overlap, pose confidence).
3. **Scene & Registry Validation**: `forge/scene/validate_scene_spec.py` validates `scene-sculpt-spec.json`, `object-registry.json` (cross-view identity + `associationStatus: "unresolved"`), and `architectural-registry.json`.
4. **Architectural Generation**: `forge/scene/validate_arch_spec.py` + `forge/scene/generate_arch_factory.py` (`ArchitectureSculptSpec` → 8-stage `createComponent.ts`).
5. **Object Generation**: Reuses **Mode A** per unique physical object under `assets/<object-id>/`.
6. **Spatial & Lighting Validation**: `forge/scene/validate_spatial.py` (`spatial-layout.json` geometry-aware overlap classification) and `forge/scene/validate_lighting.py` (`environment-lighting-spec.json`).
7. **Versioning & Assembly**: `forge/scene/asset_manager.py` (snapshots, rollback, dependency impact) and `forge/scene/assemble_scene.py` (`scene-assembly.ts`).

---

## 6. Shared Infrastructure

- **Genuinely Shared**: `forge/stage1_intake/*` (image probing/admission/PBR evidence), `forge/stage4_review/*` (rendering & visual diagnosis), `forge/materials/` (material registry), and `forge/scene/` + Mode A `forge/state.py` for objects inside scenes.
- **Merely Similar / Duplicated Across Rooms**: Procedural PBR texture generators (`environment/materials/pbrMaterials.ts` for terrazzo, plaster, green trim, wood) are duplicated per room in `work/*-mode-b/environment/materials/` rather than imported from one shared `work/` or `src/` material library.

---

## 7. Complete House Project Inventory (`work/`)

| Project | Mode | Room / Subject | World Offset (in `combined-house-assembly.ts`) | Arch | Objects | Status |
|---|---|---|---|---|---|---|
| `work/chair-test-run/` | Mode A | Wooden/cane chair | Standalone | 0 | 1 | Complete test run |
| `work/character-mode-a/` | Mode A | Playable human (`CHARACTER_001`) | Imported into `room-mode-b` | 0 | 1 | Complete + rigged |
| `work/room-mode-b/` | Mode B + Hub | Living Room / Hall (`ROOM_001`) | `[0, 0, 0]` (Origin) | 14 | 19 | Complete + interactive viewer host |
| `work/bedroom-mode-b/` | Mode B | Bedroom (`BEDROOM_001`) | `[-3.32, 0.0, -4.40]` | 9 | 14 | Complete + connected via `BED_DOOR_001` |
| `work/kitchen-mode-b/` | Mode B | Kitchen (`KITCHEN_001`) | `[-3.40, 0.0, 1.67]` | 10 | 12 | Complete + connected via `KITCHEN_DOOR_001` |
| `work/next-room-mode-b/` | Mode B | Computer / Next Room (`NEXT_ROOM_001`) | `[-3.38, 0.0, -1.05]` | 6 | 8 | Complete + connected via `DOOR_GREEN_001` |
| `work/utility-room-mode-b/` | Mode B | L-Shaped Utility Passage (`UTILITY_ROOM_001`) | `[1.62, 0.0, -3.09]` | 7 | 6 | Complete + connected off `ARCH_OPENING_001` |
| `work/bathroom-mode-b/` | Mode B | Bathing Bathroom (`BATHROOM_001`) | `[-0.56, 0.0, -4.375]` | 6 | 6 | Complete + connected via `UTILITY_DOOR_001` |
| `work/toilet-room-mode-b/` | Mode B | Indian Toilet Room (`TOILET_ROOM_001`) | `[-0.56, 0.0, -5.725]` | 7 | 6 | Complete + connected via `UTILITY_DOOR_002` |

---

## 8. Room Connectivity & House-Level Architecture

- **Implemented & Working**: All 7 rooms **are** connected in one shared world coordinate system via `work/room-mode-b/scene/combined-house-assembly.ts`, served together by `work/room-mode-b/scene/preview-server.mjs` (`http://127.0.0.1:4173/`), and navigable in 1st/3rd-person by `work/room-mode-b/scene/characterController.ts` (including interactive `E`-key door hinges, `0.22 m` toilet platform step-up, `CEILING_FAN_rotor` animation, and persistent `saved-edits.json` + object catalog placement).
- **Architectural Coupling**: The house-level assembly, server, and character controller live **inside** `work/room-mode-b/scene/` instead of a dedicated `work/house/` or `viewer/` module, and `characterController.ts` hardcodes world XZ bounding rectangles per room/door instead of reading `spatial-layout.ts` / `roomBounds`.

---

## 9. System Architecture & Execution Flows

```mermaid
flowchart TD
    U[User Reference Photos] --> CG[ChatGPT Master Instructions]
    CG -->|Copy-paste Prompt + Same Photos| AG[Antigravity Workspace Wrapper]
    AG -->|Mode A: Object / Character| MA[SKILL.md + forge/state.py + forge/next.py]
    MA --> S1[stage1_intake: probe + detailInventory + PBR]
    S1 --> S2[stage2_spec: ObjectSculptSpec]
    S2 --> S3[stage3_build: 8 Passes -> createModel.ts]
    S3 --> S4[stage4_review: Playwright Render + Visual Gate]

    AG -->|Mode B: Room / Environment| MB[docs/SCENE_MODE.md + forge/scene/]
    MB --> MC[register_cameras + validate_scene_spec]
    MC --> ARCH[validate_arch_spec -> 8-stage Architecture]
    MC --> MA
    ARCH --> ASM[validate_spatial + validate_lighting + assemble_scene]
    MA --> ASM
    ASM --> HUB[combined-house-assembly.ts + preview-server.mjs + characterController.ts]
```

---

## 10. Duplication, Coupling & Architectural Risks

1. **House Hub Coupled to `room-mode-b`**: `work/room-mode-b/scene/preview-server.mjs` (lines 6–13) hardcodes `../bedroom-mode-b` through `../toilet-room-mode-b`, mixing single-room output with the multi-room house viewer.
2. **Hardcoded Walkable Bounds in `characterController.ts`**: World-space `if/else` coordinates (`pos.x > 0.50`, `pos.z <= -3.70`, etc.) must be manually edited whenever any room expands or moves.
3. **Inconsistent Mode B Project Layouts**: `room-mode-b` and `bedroom-mode-b` store specs in `scene-analysis/` and per-asset `object-sculpt-spec.json` + `versions/`; `kitchen/next-room/utility` use `scene-analysis/` with lean `createModel.ts`; `bathroom/toilet` place the 6 JSON specs at the project root.
4. **Duplicated Procedural Materials**: Each of the 7 `work/*-mode-b/` rooms maintains its own `environment/materials/pbrMaterials.ts` with near-identical terrazzo, plaster, and green trim functions.
5. **Windows vs. POSIX Split**: `forge/_shared/decision_control.py` (`fcntl`), `test_browser_runtime.py` (`os.symlink` `WinError 1314`), `test_capture_delivered_glb.py` (`os.O_DIRECTORY`), and `/` path assertions fail on native Windows (`392 / 2,056` tests), while `forge/scene/` and core Mode A scripts run natively.

---

## 11. Proposed Future Repository Organisation

```text
img2threejs/
├── .agents/skills/                   # Agent skill wrappers (img2threejs, generic-extract, chatgpt-prompt-generator)
├── skills/                           # Canonical standalone skill definitions
├── docs/ & grimoire/                 # Architecture, guides, templates, ChatGPT master instructions
├── forge/                            # Deterministic Python engine (Mode A stages + Mode B scene/ + shared/)
├── runtime/                          # Reusable Three.js viewer, characterController, preview-server, PBR material library
├── work/
│   ├── objects/                      # Mode A standalone projects (chair-test-run, character-mode-a)
│   └── house/                        # Unified house project
│       ├── combined-house-assembly.ts
│       └── rooms/                    # room-mode-b, bedroom-mode-b, kitchen-mode-b, next-room-mode-b, utility-room-mode-b, bathroom-mode-b, toilet-room-mode-b
└── tests/                            # Node.js runtime tests + forge/tests/
```

### Preservation List (Must Not Be Altered During Reorganisation)
- `SKILL.md`, `CLAUDE.md`, `AGENTS.md`, `skills/generic-extract-skill.md`
- `IMG2THREEJS_CHATGPT_MASTER_INSTRUCTIONS.md`, `CHATGPT_SETUP.md`, `.agents/skills/*`
- `forge/` and `forge/scene/` core tooling
- All 7 room factories (`createModel.ts`, `createComponent.ts`), `saved-edits.json`, and `references/` inside `work/`
