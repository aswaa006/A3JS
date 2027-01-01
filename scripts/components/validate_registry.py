#!/usr/bin/env python3
"""Validate components/registry.json entries, entrypoints, dependencies, and imports."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from component_library import resolve_library_root, resolve_registry_path

IMPORT_RE = re.compile(r"""from\s+['"](\.[^'"]+)['"]""")


class ComponentRegistryError(ValueError):
    """Raised when registry.json or a component entrypoint is invalid."""


def validate_registry(registry_path: Path | None = None, library_root: Path | None = None) -> list[str]:
    reg_path = registry_path if registry_path is not None else resolve_registry_path()
    root = library_root if library_root is not None else resolve_library_root()
    if not reg_path.is_file():
        raise ComponentRegistryError(f"Registry file not found: {reg_path}")
    data = json.loads(reg_path.read_text(encoding="utf-8"))
    components = data.get("components")
    if not isinstance(components, list) or not components:
        raise ComponentRegistryError("Registry must contain a non-empty 'components' list")

    seen_ids: set[str] = set()
    ids = {c.get("id") for c in components if isinstance(c, dict)}
    errors: list[str] = []

    for idx, comp in enumerate(components):
        if not isinstance(comp, dict):
            errors.append(f"Entry #{idx} is not an object")
            continue
        cid = comp.get("id", "")
        if not cid:
            errors.append(f"Entry #{idx} missing 'id'")
            continue
        if cid in seen_ids:
            errors.append(f"Duplicate component id: {cid}")
        seen_ids.add(cid)

        entry = comp.get("entrypoint", "")
        entry_path = (root / entry).resolve()
        if not entry or not entry_path.is_file():
            errors.append(f"{cid}: missing entrypoint {entry!r}")
            continue

        # Check relative TS imports inside entrypoint and factory.ts
        for ts_file in {entry_path, entry_path.parent / "factory.ts"}:
            if not ts_file.is_file():
                continue
            txt = ts_file.read_text(encoding="utf-8")
            if "work/" in txt:
                errors.append(f"{cid}: forbidden legacy 'work/' reference in {ts_file.name}")
            for match in IMPORT_RE.finditer(txt):
                rel = match.group(1)
                resolved = (ts_file.parent / rel).resolve()
                if not resolved.exists():
                    errors.append(f"{cid}: broken relative import {rel!r} in {ts_file.name}")

        for dep in comp.get("dependencies", []):
            if dep not in ids and not (root / dep).exists():
                errors.append(f"{cid}: unresolved dependency {dep!r}")

    if errors:
        raise ComponentRegistryError("\n".join(errors))
    return sorted(seen_ids)


def main() -> int:
    try:
        ids = validate_registry()
    except ComponentRegistryError as exc:
        print(f"REGISTRY_VALIDATION_FAILED:\n{exc}", file=sys.stderr)
        return 1
    print(f"REGISTRY_OK: {len(ids)} components validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
