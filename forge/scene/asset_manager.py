#!/usr/bin/env python3
"""Dependency-aware asset versioning, rollback, impact analysis, and cross-scene reuse."""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path


def _registry_path(project_dir: Path) -> Path:
    return project_dir / "scene" / "asset-dependencies.json"


def load_dep_graph(project_dir: Path) -> dict:
    p = _registry_path(project_dir)
    if p.is_file():
        return json.loads(p.read_text(encoding="utf-8"))
    return {"kind": "img2threejs.asset-dependencies", "version": 1, "nodes": {}}


def save_dep_graph(project_dir: Path, graph: dict) -> None:
    p = _registry_path(project_dir)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(graph, indent=2), encoding="utf-8")


def register_dependency(
    project_dir: Path,
    node_id: str,
    *,
    kind: str,
    path: str,
    parent: str | None = None,
    materials: list[str] | None = None,
    spatial_deps: list[str] | None = None,
    arch_attachments: list[str] | None = None,
    viewpoints: list[str] | None = None,
) -> dict:
    graph = load_dep_graph(project_dir)
    nodes = graph.setdefault("nodes", {})
    existing = nodes.get(node_id, {})
    nodes[node_id] = {
        "id": node_id,
        "kind": kind,
        "path": path,
        "parent": parent if parent is not None else existing.get("parent"),
        "materials": materials if materials is not None else existing.get("materials", []),
        "spatialDependencies": spatial_deps if spatial_deps is not None else existing.get("spatialDependencies", []),
        "architectureAttachments": arch_attachments if arch_attachments is not None else existing.get("architectureAttachments", []),
        "affectedViewpoints": viewpoints if viewpoints is not None else existing.get("affectedViewpoints", []),
        "currentVersion": existing.get("currentVersion", "v0"),
    }
    save_dep_graph(project_dir, graph)
    return nodes[node_id]


def snapshot_version(project_dir: Path, kind_dir: str, item_id: str, *, note: str = "") -> str:
    """Snapshot validated spec, TypeScript factory, and validation files into versions/vN/."""
    item_root = project_dir / kind_dir / item_id
    if not item_root.is_dir():
        raise FileNotFoundError(f"Asset/architecture directory not found: {item_root}")
    versions_dir = item_root / "versions"
    versions_dir.mkdir(parents=True, exist_ok=True)
    existing = sorted(
        [int(d.name[1:]) for d in versions_dir.iterdir() if d.is_dir() and d.name.startswith("v") and d.name[1:].isdigit()]
    )
    next_num = (existing[-1] + 1) if existing else 1
    ver = f"v{next_num}"
    dest = versions_dir / ver
    dest.mkdir(parents=True, exist_ok=True)

    for entry in item_root.iterdir():
        if entry.name == "versions":
            continue
        target = dest / entry.name
        if entry.is_dir():
            shutil.copytree(entry, target, dirs_exist_ok=True)
        elif entry.is_file():
            shutil.copy2(entry, target)

    meta = {"version": ver, "createdAt": datetime.now(timezone.utc).isoformat(), "note": note}
    (dest / "version-meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    graph = load_dep_graph(project_dir)
    if item_id in graph.get("nodes", {}):
        graph["nodes"][item_id]["currentVersion"] = ver
        save_dep_graph(project_dir, graph)
    return ver


def rollback_version(project_dir: Path, kind_dir: str, item_id: str, version: str) -> None:
    item_root = project_dir / kind_dir / item_id
    src = item_root / "versions" / version
    if not src.is_dir():
        raise FileNotFoundError(f"Version {version} not found at {src}")
    for entry in src.iterdir():
        if entry.name == "version-meta.json":
            continue
        target = item_root / entry.name
        if entry.is_dir():
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(entry, target)
        elif entry.is_file():
            shutil.copy2(entry, target)

    graph = load_dep_graph(project_dir)
    if item_id in graph.get("nodes", {}):
        graph["nodes"][item_id]["currentVersion"] = version
        save_dep_graph(project_dir, graph)


def compute_impacted(project_dir: Path, changed_id: str) -> dict:
    """Return impacted assets, architecture, materials, and camera viewpoints for selective revalidation."""
    graph = load_dep_graph(project_dir)
    nodes = graph.get("nodes", {})
    impacted_ids: set[str] = {changed_id}
    queue = [changed_id]
    while queue:
        cur = queue.pop(0)
        for nid, info in nodes.items():
            if nid in impacted_ids:
                continue
            refs = set()
            if info.get("parent"):
                refs.add(info["parent"])
            refs.update(info.get("materials", []))
            refs.update(info.get("spatialDependencies", []))
            refs.update(info.get("architectureAttachments", []))
            if cur in refs:
                impacted_ids.add(nid)
                queue.append(nid)

    viewpoints: set[str] = set()
    for nid in impacted_ids:
        viewpoints.update(nodes.get(nid, {}).get("affectedViewpoints", []))

    return {
        "changed": changed_id,
        "impactedComponents": sorted(impacted_ids),
        "affectedViewpoints": sorted(viewpoints),
        "requiresSceneReassembly": True,
    }


def import_reusable_asset(src_asset_dir: Path, target_project_dir: Path, new_object_id: str) -> Path:
    """Import an existing validated asset directory into another Mode B scene project."""
    if not src_asset_dir.is_dir():
        raise FileNotFoundError(f"Source asset directory not found: {src_asset_dir}")
    dest = target_project_dir / "assets" / new_object_id
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(src_asset_dir, dest, dirs_exist_ok=True)
    return dest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Dependency-aware Mode B asset & version manager.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    reg = sub.add_parser("register")
    reg.add_argument("project_dir", type=Path)
    reg.add_argument("node_id")
    reg.add_argument("--kind", required=True, choices=("object", "architecture", "material"))
    reg.add_argument("--path", required=True)
    reg.add_argument("--parent", default=None)
    reg.add_argument("--material", action="append", default=None)
    reg.add_argument("--spatial-dep", action="append", default=None)
    reg.add_argument("--arch-attachment", action="append", default=None)
    reg.add_argument("--viewpoint", action="append", default=None)

    snap = sub.add_parser("snapshot")
    snap.add_argument("project_dir", type=Path)
    snap.add_argument("kind_dir", choices=("assets", "architecture"))
    snap.add_argument("item_id")
    snap.add_argument("--note", default="")

    rb = sub.add_parser("rollback")
    rb.add_argument("project_dir", type=Path)
    rb.add_argument("kind_dir", choices=("assets", "architecture"))
    rb.add_argument("item_id")
    rb.add_argument("version")

    imp = sub.add_parser("impact")
    imp.add_argument("project_dir", type=Path)
    imp.add_argument("changed_id")

    ex = sub.add_parser("import-asset")
    ex.add_argument("src_asset_dir", type=Path)
    ex.add_argument("target_project_dir", type=Path)
    ex.add_argument("new_object_id")

    args = parser.parse_args(argv)
    if args.cmd == "register":
        node = register_dependency(
            args.project_dir, args.node_id, kind=args.kind, path=args.path,
            parent=args.parent, materials=args.material, spatial_deps=args.spatial_dep,
            arch_attachments=args.arch_attachment, viewpoints=args.viewpoint,
        )
        print(json.dumps(node, indent=2))
    elif args.cmd == "snapshot":
        ver = snapshot_version(args.project_dir, args.kind_dir, args.item_id, note=args.note)
        print(json.dumps({"ok": True, "itemId": args.item_id, "version": ver}))
    elif args.cmd == "rollback":
        rollback_version(args.project_dir, args.kind_dir, args.item_id, args.version)
        print(json.dumps({"ok": True, "itemId": args.item_id, "rolledBackTo": args.version}))
    elif args.cmd == "impact":
        print(json.dumps(compute_impacted(args.project_dir, args.changed_id), indent=2))
    elif args.cmd == "import-asset":
        dest = import_reusable_asset(args.src_asset_dir, args.target_project_dir, args.new_object_id)
        print(json.dumps({"ok": True, "importedTo": str(dest)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
