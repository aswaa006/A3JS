#!/usr/bin/env python3
"""Deterministic search CLI for the central img2threejs component registry."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from component_library import resolve_library_root, resolve_registry_path


def discover_components(
    query: str = "",
    category: str = "",
    registry_path: Path | None = None,
) -> list[dict[str, Any]]:
    """Return matching component entries from the official component registry sorted by relevance."""
    reg_path = registry_path if registry_path is not None else resolve_registry_path()
    lib_root = resolve_library_root() if registry_path is None else reg_path.parent.parent
    data = json.loads(reg_path.read_text(encoding="utf-8"))
    components: list[dict[str, Any]] = data.get("components", [])

    q = query.strip().lower()
    cat = category.strip().lower()
    tokens = [t for t in q.split() if t]

    scored: list[tuple[int, dict[str, Any]]] = []
    for comp in components:
        comp_cat = str(comp.get("category", "")).lower()
        if cat and comp_cat != cat and not comp_cat.startswith(f"{cat}/"):
            continue

        if not tokens:
            scored.append((1, comp))
            continue

        comp_id = str(comp.get("id", "")).lower()
        name = str(comp.get("name", "")).lower()
        desc = str(comp.get("description", "")).lower()
        features = " ".join(str(f).lower() for f in comp.get("features", []))
        haystack = f"{comp_id} {name} {comp_cat} {desc} {features}"

        if not all(tok in haystack for tok in tokens):
            continue

        score = 0
        for tok in tokens:
            if tok == comp_id:
                score += 10
            elif tok in comp_id or tok in name:
                score += 5
            elif tok in features:
                score += 3
            else:
                score += 1
        scored.append((score, comp))

    scored.sort(key=lambda item: (-item[0], str(item[1].get("id", ""))))
    return [item[1] for item in scored]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Search components/registry.json for reusable procedural Three.js components."
    )
    parser.add_argument("--query", "-q", default="", help="Keyword(s) to match against id, name, description, features.")
    parser.add_argument("--category", "-c", default="", help="Filter by category (e.g. furniture, appliances).")
    parser.add_argument("--registry", default="", help="Optional explicit path to registry.json.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    args = parser.parse_args()

    matches = discover_components(
        query=args.query,
        category=args.category,
        registry_path=Path(args.registry) if args.registry else None,
    )

    if args.json:
        print(json.dumps({"count": len(matches), "components": matches}, indent=2))
    else:
        print(f"Found {len(matches)} component(s):")
        for comp in matches:
            print(
                f"  - {comp.get('id')} [{comp.get('category')}]: {comp.get('name')} "
                f"({comp.get('entrypoint')} :: {comp.get('factory')})"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
