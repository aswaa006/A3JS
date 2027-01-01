# New Repository Architecture (`img2threejs`)

`img2threejs` follows the **One Shared Core Engine + One Shared Runtime + Multiple Isolated User Workspaces** architecture.

## Directory Responsibilities

| Directory | Responsibility | Ownership / Mutability |
|---|---|---|
| `SKILL.md`, `CLAUDE.md`, `AGENTS.md` | Canonical Mode A entrypoint & repository-wide agent rules | Core-protected |
| `.agents/skills/` & `skills/` | Antigravity skill wrappers (`img2threejs`, `generic-extract`, `chatgpt-prompt-generator`) | Core-protected |
| `forge/` & `grimoire/` | Shared Core Engine (Mode A `stage0`–`stage6`, Mode B `forge/scene/`, `materials/`, `_shared/`) | Core-protected |
| `components/` | Central Reusable Component Library (`registry.json`, procedural Three.js factories by category) | Shared / Tracked |
| `modes/mode-a/`, `modes/mode-b/` | Clean mode documentation & routing entrypoints | Core-protected |
| `runtime/` | Shared preview server (`runtime/server/preview-server.mjs`), `character-controller/`, and opt-in runtime scripts | Core-protected |
| `scripts/workspace-init/` | Deterministic workspace (`create_workspace.py`) and project (`create_project.py`) initialization + path boundary guards | Core-protected |
| `workspaces/<owner>/projects/<project>/` | Isolated per-developer projects (references, specs, TypeScript factories, renders, validation, versions) | Owner-writable |
| `docs/` & `tests/` | Architecture/migration docs, `forge/tests/`, and `tests/workspace-isolation/` | Core-protected |
