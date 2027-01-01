# Repository File Inventory (`img2threejs`)

Searchable inventory of repository directories, entrypoints, core tooling, skills, documentation, tests, integrations, and generated `work/` projects.

> **Audit Note:** Generated on a read-only repository audit. Excludes `node_modules/`, `.git/`, `.cache/`, and `__pycache__/`.

---

## 1. Root Files & Configuration

| Path | Category | Purpose | Actively Referenced |
|---|---|---|---|
| `SKILL.md` | Instruction | Canonical Mode A (`procedural-generic` / `procedural-character`) entrypoint, extended with Mode B routing | Yes (Root skill) |
| `CLAUDE.md` | Instruction | Shared repository rules, change rules, and visual screenshot gate | Yes |
| `AGENTS.md` | Instruction | Windows 11 / Antigravity compatibility rules and skill preservation constraints | Yes |
| `IMG2THREEJS_CHATGPT_MASTER_INSTRUCTIONS.md` | Instruction | Single-file master ChatGPT prompt-generator instructions | Yes |
| `CHATGPT_SETUP.md` | Documentation | Single-file ChatGPT onboarding guide | Yes |
| `README.md` | Documentation | Project overview, quick start, plugin catalog, ChatGPT workflow | Yes |
| `package.json` | Configuration | Node.js package manifest (`three@0.186.1`, `playwright-core@1.57.0`, `bin/img2threejs.mjs`) | Yes |
| `package-lock.json` | Configuration | Node.js dependency lockfile | Yes |
| `.env.example` | Configuration | Optional environment variables (`IMG2THREEJS_SHOWCASE_ROOT`, `IMG2_HOME`, `IMG2_BLENDER_PYTHON`) | Yes |
| `CHANGELOG.md`, `ROADMAP.md`, `CONTRIBUTING.md`, `LAB-FINDINGS.md`, `LICENSE` | Documentation | Release history, roadmap, contribution guide, lab notes, Apache-2.0 license | Reference |

---

## 2. Skills & Agent Wrappers

| Path | Category | Purpose | Status |
|---|---|---|---|
| `SKILL.md` | Instruction (Mode A + routing) | Authoritative Mode A procedural Three.js skill | Active |
| `skills/generic-extract-skill.md` | Instruction (Extraction) | M.C.M.T (Macro, Components, Materials, Topology) 2D-to-JSON blueprint extractor | Active |
| `.agents/skills/img2threejs/SKILL.md` | Instruction (Antigravity Wrapper) | Workspace wrapper routing Mode A → `SKILL.md` and Mode B → `docs/SCENE_MODE.md` | Active |
| `.agents/skills/generic-extract/SKILL.md` | Instruction (Antigravity Wrapper) | Wrapper delegating to `skills/generic-extract-skill.md` | Active |
| `.agents/skills/chatgpt-prompt-generator/SKILL.md` | Instruction (Prompt Generator) | Antigravity skill wrapper pointing to `IMG2THREEJS_CHATGPT_MASTER_INSTRUCTIONS.md` & `references/` | Active |
| `.agents/skills/chatgpt-prompt-generator/references/architecture-and-templates.md` | Documentation / Templates | Mode A & Mode B templates + 4 worked examples | Active |

---

## 3. Core Python Tooling (`forge/`)

| Directory / Key Files | Category | Purpose | Windows Native |
|---|---|---|---|
| `forge/state.py`, `forge/next.py` | Core CLI | Resumable Mode A local checklist (`state.json`) and next-step router | Yes |
| `forge/preflight.py`, `forge/route.py` | Routing / Preflight | Plugin/domain preflight and routing (`fcntl`-dependent) | Linux/WSL2 |
| `forge/decision.py`, `forge/report.py`, `forge/terminal.py`, `forge/compose.py`, `forge/cs2_evidence.py`, `forge/omp_model_fallback.py`, `forge/benchmark_decisions.py` | Core CLI / Helpers | Decision control, terminal authority, reporting, composition | Mixed (`fcntl` in `decision_control`) |
| `forge/stage0_route/` (9 files) | Source (`stage0_route`) | Decomposition, discovery, fallback, model decider, route verification | Mixed |
| `forge/stage1_intake/` (23 files) | Source (`stage1_intake`) | `probe_image.py`, `check_reference_admission.py`, `build_detail_inventory.py`, `extract_pbr_evidence.py`, `extract_landmarks.py`, `material_region_analysis.py`, `solve_camera_pose.py` | Yes |
| `forge/stage2_spec/` (10 files) | Source (`stage2_spec`) | `new_sculpt_spec.py`, `validate_sculpt_spec.py`, `derive_geometry.py`, `detail_shapes.py`, `hair_profile.py`, `humanoid_proportions.py`, `apply_material_analysis.py` | Yes |
| `forge/stage3_build/` (11 files) | Source (`stage3_build`) | `orchestrate_passes.py`, `generate_threejs_factory.py`, `run_gates.py`, `bake_projected_texture.py`, `visual_hull.py`, `best_of_n.py` (`fcntl`) | Yes (except `best_of_n.py`) |
| `forge/stage4_review/` (39 files) | Source (`stage4_review`) | `diagnose_render.py`, `diagnose_render_multi_angle.py`, `make_comparison_sheet.py`, `material_gate.py`, `geometry_integrity.py`, `self_intersection.py`, `vlm_gate.py`, `append_review.py` | Yes |
| `forge/stage5_rig/` (14 files) | Source (`stage5_rig`) | `rig_spec.py`, `emit_rig.py`, `emit_animation_runtime.py`, `geodesic_skinning.py`, `rig_gates.py`, `action_design.py` | Yes |
| `forge/stage6_compose/` (7 files) | Source (`stage6_compose`) | `compose.py`, `geometry.py`, `measure.py`, `placement.py`, `request.py`, `runtime.mjs`, `measure_runtime.mjs` | Partial (`compose.py` imports `decision_control`) |
| `forge/scene/` (11 files) | Source (Mode B) | `init_project.py`, `state.py`, `register_cameras.py`, `validate_scene_spec.py`, `validate_arch_spec.py`, `generate_arch_factory.py`, `validate_spatial.py`, `validate_lighting.py`, `asset_manager.py`, `assemble_scene.py` | Yes (100% stdlib) |
| `forge/materials/` (3 files) | Source | Material compatibility and registry reference lookup | Yes |
| `forge/textured/` (12 files) | Source (Optional GLB) | Textured GLB workflow (`likeness.py` uses `fcntl`) | Mixed |
| `forge/_shared/` (48 files) | Shared Libraries | `workflow_state.py`, `workflow_decisions.py`, `material_physics.py`, `scene_quality.py`, `sdf_primitives.py`, `subdivision.py`, `vertex_paint.py`, `decision_control.py` (`fcntl`), `domains/character.py` | Mixed |
| `forge/tests/` | Tests | Python `unittest` suite (2,056 tests discovered; includes `test_scene_specs.py` for Mode B) | Mixed (POSIX tests fail on Windows) |

---

## 4. Reference Grimoire, Docs, Runtime, Scripts & Integrations

| Directory | Purpose | Key Files |
|---|---|---|
| `grimoire/` | Routed reference material for intake, build, character, feedback, readiness, review, and Mode B scenes | `scripts.md`, `scene/multi_view_intake.md`, `scene/architecture_pipeline.md`, `scene/lighting_and_assembly.md`, `character/reconstruction.md`, `build/detail_construction.md` |
| `docs/` | Architecture, installation, plugins, materials, specs, and standard prompts | `ARCHITECTURE.md`, `SCENE_MODE.md`, `INSTALL.md`, `PLUGINS.md`, `TEXTURED.md`, `action-runtime.md`, `materials/README.md` |
| `runtime/scripts/` | Opt-in Three.js runtime utilities shipped in npm package | `action-fx.mjs`, `detail-budget.mjs`, `mesh_export.mjs`, `export_mesh_geometry.mjs`, `export_mesh_buffers.mjs` |
| `tests/` | Node.js runtime & export tests | `action-runtime.test.mjs`, `action-runtime-browser.mjs`, `mesh-export.test.mjs` |
| `bin/` | npm CLI installer (`img2threejs`) for agent hosts | `img2threejs.mjs`, `img2threejs.mjs-test.mjs` |
| `scripts/` | CI, capture, E2E, and stats scripts | `capture_threejs_playwright.py`, `issue_triage.py`, `ci/*`, `e2e/*` |
| `integrations/` | Optional external/experimental pipelines | `glb_character_pipeline/` (27 files), `mesh3d/generate_reference_mesh.py`, `vision/reference_vision.py` |
| `assets/` | Logo and sponsor logomarks | `logo.svg`, `eos-m6-lens-studio.png`, `sponsors/*` |
| `.github/` | GitHub Actions CI/release workflows & templates | `workflows/ci.yml`, `workflows/docs-quality.yml`, `workflows/release.yml`, etc. |

---

## 5. Generated Projects (`work/`)

| Project Path | Mode | Subject / Room | Architecture Dirs | Asset Dirs | Key Files |
|---|---|---|---|---|---|
| `work/chair-test-run/` | Mode A | Wooden/cane chair | 0 | 0 (single asset) | `object-sculpt-spec.json`, `src/`, `renders/`, `comparison_sheet.png`, `render_chair.mjs` |
| `work/character-mode-a/` | Mode A | Human character (`CHARACTER_001`) | 0 | 0 (single asset) | `object-sculpt-spec.json`, `createModel.ts`, `createHead.ts`, `renders/`, `validation/`, `render_character.mjs` |
| `work/room-mode-b/` | Mode B + House Hub | Living room / Hall (`ROOM_001`) + Combined House Viewer | 14 | 19 | `scene/combined-house-assembly.ts`, `scene/preview-server.mjs`, `scene/characterController.ts`, `scene/saved-edits.json`, `scene-analysis/`, `final-renders/` |
| `work/bedroom-mode-b/` | Mode B | Bedroom (`BEDROOM_001`) | 9 | 14 | `scene/scene-assembly.ts`, `scene/spatial-layout.ts`, `scene-analysis/`, `environment/materials/pbrMaterials.ts`, `final-renders/` |
| `work/kitchen-mode-b/` | Mode B | Kitchen (`KITCHEN_001`) | 10 | 12 | `scene/scene-assembly.ts`, `scene/spatial-layout.ts`, `scene-analysis/`, `environment/materials/pbrMaterials.ts`, `renders/` |
| `work/next-room-mode-b/` | Mode B | Computer / Next Room (`NEXT_ROOM_001`) | 6 | 8 | `scene/scene-assembly.ts`, `scene/spatial-layout.ts`, `scene-analysis/`, `environment/materials/pbrMaterials.ts`, `renders/` |
| `work/utility-room-mode-b/` | Mode B | L-Shaped Utility Corridor (`UTILITY_ROOM_001`) | 7 | 6 | `scene/scene-assembly.ts`, `scene/spatial-layout.ts`, `scene-analysis/`, `environment/materials/pbrMaterials.ts`, `renders/` |
| `work/bathroom-mode-b/` | Mode B | Bathing Bathroom (`BATHROOM_001`) | 6 | 6 | Root JSON specs (`scene-sculpt-spec.json`, etc.), `scene/scene-assembly.ts`, `environment/materials/pbrMaterials.ts`, `renders/`, `versions/` |
| `work/toilet-room-mode-b/` | Mode B | Indian-Style Toilet Room (`TOILET_ROOM_001`) | 7 | 6 | Root JSON specs, `TOILET_PLATFORM_001`, `SQUAT_TOILET_001`, `scene/scene-assembly.ts`, `renders/`, `versions/` |
