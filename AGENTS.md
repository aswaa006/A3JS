# Antigravity Workspace Rules for img2threejs

This repository is the canonical `img2threejs` checkout. Follow [`CLAUDE.md`](CLAUDE.md) and
[`SKILL.md`](SKILL.md) as the authoritative project instructions.

## Environment & Compatibility (Windows 11)

- **Python**: `python3` resolves to Python 3.12.10; `python` resolves to Python 3.13.7.
- **Node.js**: `node` v22.14.0, `npm` v10.9.2. Local `devDependencies` (`playwright-core`, `three`)
  are installed in `node_modules/`.
- **Native Windows vs POSIX**:
  - Core procedural pipeline scripts (`forge/state.py`, `forge/next.py`, `forge/stage1_intake/*`,
    `forge/stage2_spec/*`, `forge/stage3_build/*` except `best_of_n.py`, `forge/stage4_review/*`)
    run natively on Windows.
  - Scripts importing POSIX `fcntl` (`forge/preflight.py`, `forge/route.py`,
    `forge/stage3_build/best_of_n.py`, `forge/textured/likeness.py`) and `bin/img2threejs.mjs-test.mjs`
    (`which`) require Linux/WSL2.
- **Skills**: Workspace skills are registered under `.agents/skills/` (`img2threejs`,
  `generic-extract`) pointing to the original files without modifying them.
- **Preservation**: Do not modify `SKILL.md`, `CLAUDE.md`, `skills/generic-extract-skill.md`, or core
  pipeline architecture during setup.

## Workspace Isolation & Core Protection

- **Shared Core & Runtime (`forge/`, `grimoire/`, `runtime/`, `modes/`, `.agents/skills/`, `SKILL.md`)**:
  Protected shared infrastructure. Do not modify these files during normal Mode A or Mode B project generation.
- **Isolated Developer Workspaces (`workspaces/<owner>/projects/<project>/`)**:
  All project references, specs, TypeScript factories, renders, and edits must stay inside the active owner's project folder.
- **Cross-Project Boundary**: Never modify another developer's workspace (`workspaces/<other-owner>/`) or another project's files.
- **Shared Viewer**: Launch any project with `node runtime/server/preview-server.mjs --owner <owner> --project <project>`.

## AUTOMATIC WORKSPACE AND PROJECT INITIALISATION

Developers must **never** be required to manually run workspace or project creation commands.
Antigravity must execute workspace and project initialisation automatically using its terminal:

1. **Owner Identification**:
   - Check if the user supplied a workspace owner identifier or if an active workspace/project is already established in the current task.
   - If neither is available, ask **one concise question** for their preferred workspace identifier (must match `^[a-z0-9][a-z0-9_-]{0,63}$`). Never invent a personal name or assume every developer is `aswath`.
2. **Idempotent Workspace Creation**:
   - Check if `workspaces/<owner>/` exists. If it exists, reuse it.
   - If it does not exist, execute:
     ```powershell
     python3 scripts/workspace-init/create_workspace.py --owner <owner>
     ```
   - Verify `workspaces/<owner>/workspace.json` exists before proceeding.
3. **Idempotent Project Creation**:
   - Determine **Mode A** (`mode-a`) or **Mode B** (`mode-b`) and derive a meaningful `<project-name>` slug.
   - Check if `workspaces/<owner>/projects/<project-name>/` exists. If it exists, reuse it without overwriting existing data. (If multiple existing projects could match an ambiguous request, ask the user.)
   - If it does not exist, execute:
     ```powershell
     python3 scripts/workspace-init/create_project.py --owner <owner> --name <project-name> --mode <mode-a|mode-b>
     ```
   - Verify `workspaces/<owner>/projects/<project-name>/project.json` exists and set that folder as the output root for all references, specs, TypeScript factories, renders, validation reports, and `versions/`.
4. **Hard Boundaries**:
   - Never create new user projects in legacy `work/` or at the repository root.
   - Never duplicate `forge/`, `grimoire/`, `runtime/`, or `SKILL.md` into a workspace.
   - Never modify another developer's workspace (`workspaces/<other-owner>/`).

## AUTOMATIC APPLICATION LAUNCH (`runtime/server/preview-server.mjs`)

1. Identify the active `--owner` and `--project` (never assume `aswath/my-house` when working on another project).
2. Check if `runtime/server/preview-server.mjs` is already running for that exact `(owner, project)` (e.g., via `GET http://127.0.0.1:4173/api/projects` or active background tasks).
3. If already running for the active project, reuse it instead of starting a duplicate server.
4. Otherwise, launch:
   ```powershell
   node runtime/server/preview-server.mjs --owner <owner> --project <project>
   ```
5. Never launch legacy `work/` preview servers or kill unrelated processes. Always verify the server responds and inspect the live Chrome preview.
