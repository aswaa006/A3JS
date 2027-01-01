# Automatic Workspace Initialisation & Shared Runtime Launch

## 1. Overview

Developers using `img2threejs` in Google Antigravity do **not** need to run workspace or project setup scripts manually. Antigravity reads `AGENTS.md` and `SKILL.md` and executes initialisation automatically before generating any 3D assets.

## 2. Owner Identification Rules

1. If the user supplies an owner identifier (e.g., *"My workspace owner is `developer-02`"*), or an active owner is already established in the current task, Antigravity uses it.
2. If no owner is known, Antigravity asks **one concise question** for the preferred workspace slug (`^[a-z0-9][a-z0-9_-]{0,63}$`).
3. Antigravity never invents a personal name, assumes every user is `aswath`, or claims automatic OS/account identity detection.

## 3. Idempotent Workspace & Project Creation

- **Workspace**: If `workspaces/<owner>/` does not exist, Antigravity executes:
  ```powershell
  python3 scripts/workspace-init/create_workspace.py --owner <owner>
  ```
  If it already exists, it reuses it without overwriting.
- **Project**: Antigravity determines Mode A (`mode-a`) or Mode B (`mode-b`), derives a `<project-name>` slug, and if `workspaces/<owner>/projects/<project-name>/` does not exist, executes:
  ```powershell
  python3 scripts/workspace-init/create_project.py --owner <owner> --name <project-name> --mode <mode-a|mode-b>
  ```
  Existing projects are reused without overwriting prior assets.

## 4. Workspace Isolation & Core Protection

- `scripts/workspace-init/workspace_paths.py` enforces slug validation and `assert_within_project()` boundary checks.
- All references, specs, TypeScript factories, renders, validation reports, and `versions/` stay inside `workspaces/<owner>/projects/<project-name>/`.
- `forge/`, `grimoire/`, `runtime/`, `modes/`, `.agents/skills/`, and `SKILL.md` remain shared and unmodified during normal project generation.

## 5. Shared Runtime Launch (`runtime/server/preview-server.mjs`)

```powershell
node runtime/server/preview-server.mjs --owner <owner> --project <project>
```

- Antigravity checks `/api/projects` (or running background tasks) first and reuses an already-running server if it matches the active `(owner, project)`.
- Path traversal outside the active project is blocked (`safeJoin()`).
- **Known Limitations**: Designed as a single-project local development server (one active `(owner, project)` per server process on port `4173` unless `PORT` is overridden), without multi-tenant authentication or concurrent per-user session isolation.
