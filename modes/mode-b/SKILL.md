# Mode B — Complete Scene & Environment Generation

Mode B reconstructs a bounded room, building, or multi-room environment from one or more photographs into a unified, modular, editable Three.js TypeScript scene.

- **Authoritative Spec & Guide**: [`../../docs/SCENE_MODE.md`](../../docs/SCENE_MODE.md) & `grimoire/scene/`
- **Deterministic Tooling**: `forge/scene/` (`init_project.py`, `register_cameras.py`, `validate_scene_spec.py`, `validate_arch_spec.py`, `generate_arch_factory.py`, `validate_spatial.py`, `validate_lighting.py`, `asset_manager.py`, `assemble_scene.py`)
- **Object Reuse**: Run `python3 scripts/components/discover_components.py --query <object>` (backed by `config/component-library.json` and `img2threejs-components`) first to reuse matching shared components; for missing unique physical objects, run the full Mode A pipeline under `assets/<object-id>/`.
- **Output Location**: `workspaces/<owner>/projects/<project-name>/` (created via `scripts/workspace-init/create_project.py --mode mode-b`)
