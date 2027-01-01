# Core Engine and Mode Separation

## 1. Shared Core (`forge/` + `grimoire/`)

Maintained centrally and never duplicated into `workspaces/`:
- **Intake & PBR**: `forge/stage1_intake/` (`probe_image.py`, `check_reference_admission.py`, `extract_pbr_evidence.py`)
- **Validation & Review**: `forge/stage4_review/` (`diagnose_render.py`, `make_comparison_sheet.py`, `material_gate.py`, `geometry_integrity.py`)
- **State & Registry**: `forge/state.py`, `forge/next.py`, `forge/materials/`

## 2. Mode A vs. Mode B Ownership

- **Mode A (`SKILL.md`, `modes/mode-a/`, `forge/stage2_spec/`, `forge/stage3_build/`, `forge/stage5_rig/`)**:
  - Individual object and character reconstruction (`ObjectSculptSpec`, 8 sculpting passes, `createModel.ts`).
- **Mode B (`docs/SCENE_MODE.md`, `modes/mode-b/`, `forge/scene/`)**:
  - Multi-view scene and architectural reconstruction (`SceneSculptSpec`, `ArchitectureSculptSpec`, `EnvironmentLightingSpec`, `camera-poses.json`, `asset_manager.py`, `assemble_scene.py`).
  - Delegates each unique physical object to Mode A under `assets/<object-id>/`.
