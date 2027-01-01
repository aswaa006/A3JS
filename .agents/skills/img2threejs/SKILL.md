---
name: img2threejs
description: >-
  Dual-mode procedural Three.js reconstruction from photographs: Mode A (individual object
  via the original 8-stage forge/ + grimoire/ pipeline) and Mode B (multi-view complete
  room/environment with camera registration, architecture generation, cross-view object
  identity, environment lighting, and modular scene assembly).
---

# img2threejs (Antigravity Workspace Entrypoint)

This workspace skill adapts the canonical [`SKILL.md`](../../../SKILL.md) for Google Antigravity
without replacing or weakening the original Mode A instructions.

## Workspace & Mode Selection

1. **Automatic Workspace & Project Setup**: Follow [`AGENTS.md`](../../../AGENTS.md#automatic-workspace-and-project-initialisation)
   to identify `<owner>` and automatically run `create_workspace.py` / `create_project.py` when needed.
   Store all outputs inside `workspaces/<owner>/projects/<project>/`.
2. **Mode A (Individual Object)**: Follow [`SKILL.md`](../../../SKILL.md) and [`modes/mode-a/SKILL.md`](../../../modes/mode-a/SKILL.md)
   (`procedural-generic` or `procedural-character` via `forge/state.py` + `forge/next.py`).
3. **Mode B (Complete Scene / Environment)**: Follow [`docs/SCENE_MODE.md`](../../../docs/SCENE_MODE.md),
   [`modes/mode-b/SKILL.md`](../../../modes/mode-b/SKILL.md), and `forge/scene/` (`init_project.py`, `state.py`,
   `register_cameras.py`, `validate_scene_spec.py`, `validate_arch_spec.py`, `generate_arch_factory.py`,
   `validate_spatial.py`, `validate_lighting.py`, `asset_manager.py`, `assemble_scene.py`), while running
   Mode A per unique object under `assets/<id>/`.
4. **Shared Runtime Preview**: Launch via `node runtime/server/preview-server.mjs --owner <owner> --project <project>`.
- If the user's prompt is genuinely ambiguous between Mode A and Mode B, ask which mode they intend.

## Windows / Antigravity Environment Notes

- **Python**: Use `python3` (Python 3.12.10) or `python` (Python 3.13.7). All `forge/` and
  `forge/scene/` scripts use Python 3.10+ standard library only (no `fcntl`).
- **POSIX `fcntl` limitation**: `forge/preflight.py`, `forge/route.py`,
  `forge/stage3_build/best_of_n.py`, and `forge/textured/likeness.py` require Linux/WSL2.
- **Rendering & TypeScript**: `node` v22.14.0 (`--experimental-strip-types`), `three`, and
  `playwright-core` Chromium are installed in `node_modules/`.
