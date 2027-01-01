# Mode A — Individual Object & Character Generation

Mode A reconstructs a single physical object, appliance, furniture piece, prop, or human character from one or more reference photographs into a modular procedural Three.js TypeScript factory (`createModel.ts` returning `THREE.Group`).

- **Authoritative Skill**: [`../../SKILL.md`](../../SKILL.md)
- **Component Reuse**: Run `python3 scripts/components/discover_components.py --query <object>` (backed by `config/component-library.json` and `img2threejs-components`) before generating a new object; reuse or parameterize existing procedural components when suitable.
- **Deterministic Tooling**: `forge/state.py`, `forge/next.py`, `forge/stage1_intake/`, `forge/stage2_spec/`, `forge/stage3_build/`, `forge/stage4_review/`, `forge/stage5_rig/`
- **Output Location**: `workspaces/<owner>/projects/<project-name>/` (created via `scripts/workspace-init/create_project.py --mode mode-a`)
