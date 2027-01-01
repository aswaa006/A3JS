#!/usr/bin/env python3
"""Resolve and validate the external A3JS-components (legacy img2threejs-components) library for A3JS."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = REPO_ROOT / "config" / "component-library.json"


class ComponentLibraryError(RuntimeError):
    """Base error for component library resolution or compatibility issues."""


class ComponentNotFoundError(ComponentLibraryError):
    """Raised when a requested component ID is not in the official registry."""


class ComponentVersionMismatchError(ComponentLibraryError):
    """Raised when the connected component library major version is incompatible."""


def load_library_config(config_path: Path = CONFIG_PATH) -> dict[str, Any]:
    if not config_path.exists():
        return {
            "expectedMajorVersion": 1,
            "expectedVersion": "1.0.0",
            "mountPath": "components",
            "localSiblingPaths": ["../A3JS-components", "../img2threejs-components"],
            "registryRelativePaths": ["registry/registry.json", "registry.json"],
            "schemaRelativePaths": ["schemas/manifest.schema.json", "manifest.schema.json"],
        }
    return json.loads(config_path.read_text(encoding="utf-8"))


def resolve_library_root(
    override_dir: str | Path | None = None,
    config_path: Path = CONFIG_PATH,
    check_version: bool = True,
) -> Path:
    """Locate img2threejs-components via override, env var, sibling checkout, or submodule mount."""
    cfg = load_library_config(config_path)
    candidates: list[Path] = []

    if override_dir:
        candidates.append(Path(override_dir))
    for env_key in ("A3JS_COMPONENTS_DIR", "IMG2THREEJS_COMPONENTS_DIR"):
        env_dir = os.environ.get(env_key)
        if env_dir:
            candidates.append(Path(env_dir))

    sibling_paths = cfg.get("localSiblingPaths") or [cfg.get("localSiblingPath", "../img2threejs-components")]
    for rel_sibling in sibling_paths:
        candidates.append((REPO_ROOT / rel_sibling).resolve())
    candidates.append((REPO_ROOT / cfg.get("mountPath", "components")).resolve())

    chosen: Path | None = None
    for cand in candidates:
        if cand.exists() and any((cand / rel).exists() for rel in cfg["registryRelativePaths"]):
            chosen = cand
            break

    if chosen is None:
        raise ComponentLibraryError(
            "Official component library not found. Clone img2threejs-components as a sibling "
            "directory (../img2threejs-components), mount it at ./components, or set IMG2THREEJS_COMPONENTS_DIR."
        )

    if check_version:
        pkg_path = chosen / "package.json"
        if pkg_path.exists():
            pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
            ver_str = str(pkg.get("version", "0.0.0"))
            major = int(ver_str.split(".")[0]) if ver_str.split(".")[0].isdigit() else 0
            expected_major = int(cfg.get("expectedMajorVersion", 1))
            if major != expected_major:
                raise ComponentVersionMismatchError(
                    f"Component library major version {major} ({ver_str}) is incompatible with "
                    f"engine expectedMajorVersion={expected_major}."
                )

    return chosen


def resolve_registry_path(override_dir: str | Path | None = None) -> Path:
    root = resolve_library_root(override_dir=override_dir)
    cfg = load_library_config()
    for rel in cfg["registryRelativePaths"]:
        candidate = root / rel
        if candidate.exists():
            return candidate
    raise ComponentLibraryError(f"registry.json not found inside {root}")


def resolve_schema_path(override_dir: str | Path | None = None) -> Path:
    root = resolve_library_root(override_dir=override_dir)
    cfg = load_library_config()
    for rel in cfg["schemaRelativePaths"]:
        candidate = root / rel
        if candidate.exists():
            return candidate
    raise ComponentLibraryError(f"manifest.schema.json not found inside {root}")


def resolve_component(component_id: str, override_dir: str | Path | None = None) -> dict[str, Any]:
    """Return component metadata plus resolved absolute entrypoint/factory paths."""
    root = resolve_library_root(override_dir=override_dir)
    reg_path = resolve_registry_path(override_dir=root)
    data = json.loads(reg_path.read_text(encoding="utf-8"))
    for comp in data.get("components", []):
        if comp.get("id") == component_id:
            resolved = dict(comp)
            resolved["library_root"] = str(root)
            resolved["resolved_entrypoint"] = str((root / comp["entrypoint"]).resolve())
            resolved["resolved_factory"] = str((root / comp["factory"]).resolve())
            return resolved
    raise ComponentNotFoundError(
        f"Component '{component_id}' not found in official registry ({reg_path})."
    )
