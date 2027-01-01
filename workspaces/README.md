# Developer Workspaces (`workspaces/`)

Every developer works inside an isolated directory under `workspaces/<owner>/projects/<project-name>/`.

## Automatic Setup in Google Antigravity (Recommended)

You do **not** need to run terminal setup commands manually. Open this repository in Google Antigravity and say, for example:

> *"Hi, I am `developer-02`. Reconstruct my office from these photographs."*

Antigravity automatically:
1. Identifies `developer-02` as your workspace owner (or asks once if not provided).
2. Creates `workspaces/developer-02/` if it does not exist.
3. Selects **Mode A** (object/character) or **Mode B** (complete room/environment).
4. Creates `workspaces/developer-02/projects/<project-name>/` if it does not exist (reusing existing projects without overwriting).
5. Runs the shared `forge/` / `forge/scene/` pipeline and launches `runtime/server/preview-server.mjs` for your project.

*(Note: Owner identity is supplied by you in chat, not read automatically from your OS or Antigravity account.)*

## Optional Manual Commands (Advanced / Troubleshooting)

```bash
# Create workspace
python3 scripts/workspace-init/create_workspace.py --owner <your-id>

# Create Mode A or Mode B project
python3 scripts/workspace-init/create_project.py --owner <your-id> --name desk-lamp --mode mode-a
python3 scripts/workspace-init/create_project.py --owner <your-id> --name office-scene --mode mode-b

# Launch shared preview server
node runtime/server/preview-server.mjs --owner <your-id> --project <project-name>
```

## Isolation & Git Rules
- Never modify another developer's workspace (`workspaces/<other-owner>/`).
- Never modify `forge/`, `runtime/`, or root `SKILL.md` during normal project generation (core engine changes belong in dedicated PRs with tests).
- Never place new projects in the legacy `work/` directory.
- All personal workspaces (`workspaces/*/`), local archives (`archive/`), and `**/references/` folders are `.gitignore`-excluded so you can supply private reference images locally without committing them.
