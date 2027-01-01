#!/usr/bin/env python3
"""Central workspace & project path resolution with strict isolation checks."""
from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
WORKSPACES_ROOT = REPO_ROOT / "workspaces"
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")


class WorkspaceIsolationError(ValueError):
    """Raised when an owner/project identifier or target path violates workspace boundaries."""


def validate_slug(value: str, label: str = "identifier") -> str:
    if not value or not SLUG_RE.match(value):
        raise WorkspaceIsolationError(
            f"Invalid {label} {value!r}: must match ^[a-z0-9][a-z0-9_-]{{0,63}}$"
        )
    return value


def resolve_workspace_dir(owner: str, root: Path = WORKSPACES_ROOT) -> Path:
    validate_slug(owner, "owner")
    base = root.resolve()
    target = (base / owner).resolve()
    if target.parent != base:
        raise WorkspaceIsolationError(f"Path traversal rejected for owner {owner!r}")
    return target


def resolve_project_dir(owner: str, project: str, root: Path = WORKSPACES_ROOT) -> Path:
    ws = resolve_workspace_dir(owner, root=root)
    validate_slug(project, "project")
    projects_dir = (ws / "projects").resolve()
    target = (projects_dir / project).resolve()
    if target.parent != projects_dir:
        raise WorkspaceIsolationError(f"Path traversal rejected for project {project!r}")
    return target


def assert_within_project(candidate: Path, project_dir: Path) -> Path:
    resolved_project = project_dir.resolve()
    resolved_candidate = candidate.resolve()
    try:
        resolved_candidate.relative_to(resolved_project)
    except ValueError as exc:
        raise WorkspaceIsolationError(
            f"Cross-project write/access blocked: {resolved_candidate} is outside {resolved_project}"
        ) from exc
    return resolved_candidate
