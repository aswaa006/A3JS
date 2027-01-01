#!/usr/bin/env python3
"""Initialize an isolated developer workspace under workspaces/<owner>/."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from workspace_paths import WORKSPACES_ROOT, WorkspaceIsolationError, resolve_workspace_dir  # noqa: E402


def create_workspace(owner: str, root: Path = WORKSPACES_ROOT) -> Path:
    ws_dir = resolve_workspace_dir(owner, root=root)
    if ws_dir.exists():
        raise WorkspaceIsolationError(f"Workspace already exists: {ws_dir}")

    (ws_dir / "projects").mkdir(parents=True, exist_ok=False)
    meta = {
        "kind": "img2threejs.workspace",
        "version": 1,
        "owner": owner,
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "projectsDir": "projects",
    }
    (ws_dir / "workspace.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    (ws_dir / "README.md").write_text(
        f"# Workspace: `{owner}`\n\n"
        f"All Mode A and Mode B projects owned by `{owner}` live under `projects/`.\n\n"
        "## Isolation Rules\n"
        "- Do not modify files outside this workspace (`core/`, `forge/`, `runtime/`, or other owners' `workspaces/`).\n"
        "- Create new projects with:\n"
        f"  ```bash\n  python3 scripts/workspace-init/create_project.py --owner {owner} --name <project-name> --mode mode-b\n  ```\n",
        encoding="utf-8",
    )
    return ws_dir


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create an isolated developer workspace")
    parser.add_argument("--owner", required=True, help="Workspace owner slug (e.g. developer-02)")
    parser.add_argument("--root", type=Path, default=WORKSPACES_ROOT, help="Workspaces root directory")
    args = parser.parse_args(argv)
    try:
        ws = create_workspace(args.owner, root=args.root)
    except WorkspaceIsolationError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"CREATED_WORKSPACE: {ws}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
