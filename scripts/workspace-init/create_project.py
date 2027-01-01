#!/usr/bin/env python3
"""Initialize an isolated Mode A or Mode B project inside workspaces/<owner>/projects/<name>/."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from workspace_paths import (  # noqa: E402
    REPO_ROOT,
    WORKSPACES_ROOT,
    WorkspaceIsolationError,
    resolve_project_dir,
    resolve_workspace_dir,
)


def create_project(owner: str, name: str, mode: str, root: Path = WORKSPACES_ROOT) -> Path:
    ws_dir = resolve_workspace_dir(owner, root=root)
    if not ws_dir.exists():
        raise WorkspaceIsolationError(
            f"Workspace for owner {owner!r} does not exist. Run create_workspace.py --owner {owner} first."
        )
    proj_dir = resolve_project_dir(owner, name, root=root)
    if proj_dir.exists():
        raise WorkspaceIsolationError(f"Project already exists: {proj_dir}")

    if mode == "mode-b":
        # Delegate to shared forge/scene/init_project.py when available
        sys.path.insert(0, str(REPO_ROOT / "forge" / "scene"))
        from init_project import init_scene_project  # type: ignore  # noqa: E402

        room_id = name.upper().replace("-", "_") + "_001"
        init_scene_project(proj_dir, room_name=name, room_id=room_id, refs={})
    else:
        for sub in ("references", "renders", "validation", "versions", ".img2threejs"):
            (proj_dir / sub).mkdir(parents=True, exist_ok=True)

    meta = {
        "kind": "img2threejs.project",
        "version": 1,
        "owner": owner,
        "project": name,
        "mode": mode,
        "createdAt": datetime.now(timezone.utc).isoformat(),
    }
    (proj_dir / "project.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return proj_dir


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create an isolated project inside a developer workspace")
    parser.add_argument("--owner", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--mode", choices=("mode-a", "mode-b"), required=True)
    parser.add_argument("--root", type=Path, default=WORKSPACES_ROOT)
    args = parser.parse_args(argv)
    try:
        proj = create_project(args.owner, args.name, args.mode, root=args.root)
    except WorkspaceIsolationError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"CREATED_PROJECT: {proj}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
