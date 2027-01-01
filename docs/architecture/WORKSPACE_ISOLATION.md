# Workspace Isolation & Shared Runtime

## 1. Workspace Structure

Every developer operates exclusively inside `workspaces/<owner>/projects/<project>/`:

```bash
python3 scripts/workspace-init/create_workspace.py --owner developer-02
python3 scripts/workspace-init/create_project.py --owner developer-02 --name office-scene --mode mode-b
```

## 2. Boundary Enforcement

- **Central Path Resolution**: `scripts/workspace-init/workspace_paths.py` validates owner/project slugs (`^[a-z0-9][a-z0-9_-]{0,63}$`) and rejects `..` or cross-project paths via `assert_within_project()`.
- **Agent Rules**: `AGENTS.md` forbids an agent working on one user's project from modifying another user's workspace, `forge/`, `runtime/`, or global skills.
- **Shared Preview Server**:
  ```bash
  node runtime/server/preview-server.mjs --owner <owner> --project <project>
  ```
  - `safeJoin(rootDir, relPath)` blocks path traversal outside the active project directory (returns HTTP `404`).
  - `/api/projects` lists available `(owner, project)` pairs.

## 3. Concurrency & Security Limitations

- The shared preview server is a **local development server** designed to load one active `(owner, project)` context at a time. It does **not** implement multi-tenant authentication, per-user sessions, or OS-level sandboxing for concurrent untrusted users.
