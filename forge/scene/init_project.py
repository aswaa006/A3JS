#!/usr/bin/env python3
"""Initialize a modular Mode B scene-reconstruction project directory."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

SCENE_DIRS = (
    "references",
    "references/additional",
    "scene-analysis",
    "assets",
    "architecture",
    "environment",
    "environment/materials",
    "environment/lighting",
    "environment/atmosphere",
    "environment/textures",
    "scene",
    "final-renders",
    "reports",
)

SCENE_STEPS = [
    {"id": "multi-view-intake", "title": "Preserve and probe all input photographs", "status": "pending", "evidence": []},
    {"id": "camera-registration", "title": "Register cameras, shared landmarks, and world axes", "status": "pending", "evidence": []},
    {"id": "scene-understanding", "title": "Create SceneSculptSpec and unified room inventory", "status": "pending", "evidence": []},
    {"id": "object-association", "title": "Associate cross-view observations into persistent IDs", "status": "pending", "evidence": []},
    {"id": "architecture-specs", "title": "Author and validate ArchitectureSculptSpecs", "status": "pending", "evidence": []},
    {"id": "architecture-build", "title": "Generate, render, and validate architectural components", "status": "pending", "evidence": []},
    {"id": "object-generation", "title": "Run Mode A pipeline per unique physical object", "status": "pending", "evidence": []},
    {"id": "spatial-validation", "title": "Validate shared world-coordinate spatial layout", "status": "pending", "evidence": []},
    {"id": "environment-lighting", "title": "Author and validate EnvironmentLightingSpec", "status": "pending", "evidence": []},
    {"id": "scene-assembly", "title": "Assemble modular Three.js scene and camera rig", "status": "pending", "evidence": []},
    {"id": "multi-view-verification", "title": "Render all viewpoints and compare against references", "status": "pending", "evidence": []},
    {"id": "final-reports", "title": "Emit scene analysis, generation, and validation reports", "status": "pending", "evidence": []},
]


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def init_scene_project(
    project_dir: Path,
    room_name: str,
    room_id: str,
    refs: list[tuple[str, Path]],
    *,
    force: bool = False,
) -> dict:
    project_dir = project_dir.resolve()
    state_file = project_dir / "scene-analysis" / "scene-state.json"
    if state_file.exists() and not force:
        raise FileExistsError(f"Scene project already initialized at {state_file}; pass --force to reinitialize.")

    for rel in SCENE_DIRS:
        (project_dir / rel).mkdir(parents=True, exist_ok=True)

    ref_records = []
    for idx, (viewpoint, src_path) in enumerate(refs, start=1):
        src = src_path.resolve()
        if not src.is_file():
            raise FileNotFoundError(f"Reference image not found: {src}")
        ext = src.suffix.lower() or ".png"
        safe_vp = "".join(c if c.isalnum() or c in "-_" else "_" for c in viewpoint.lower())
        dest_name = f"{safe_vp}{ext}"
        dest = project_dir / "references" / dest_name
        if dest.exists() and dest != src:
            dest_name = f"{safe_vp}_{idx}{ext}"
            dest = project_dir / "references" / dest_name
        if dest != src:
            shutil.copy2(src, dest)
        ref_records.append({
            "imageId": f"IMG_{idx:03d}",
            "declaredViewpoint": viewpoint,
            "path": f"references/{dest_name}",
            "originalPath": str(src),
            "sha256": _sha256_file(dest),
        })

    now = datetime.now(timezone.utc).isoformat()
    state = {
        "kind": "img2threejs.scene-state",
        "version": 1,
        "roomId": room_id,
        "roomName": room_name,
        "createdAt": now,
        "updatedAt": now,
        "references": ref_records,
        "steps": [dict(s) for s in SCENE_STEPS],
        "queues": {
            "architecture": [],
            "objects": [],
        },
        "gateStatus": {
            "multiViewIntake": "PENDING",
            "cameraRegistration": "PENDING",
            "sceneUnderstanding": "PENDING",
            "objectAssociation": "PENDING",
            "architecture": "PENDING",
            "objects": "PENDING",
            "spatialConsistency": "PENDING",
            "environmentLighting": "PENDING",
            "sceneAssembly": "PENDING",
            "multiViewVerification": "PENDING",
        },
    }
    state_file.write_text(json.dumps(state, indent=2), encoding="utf-8")

    # Seed empty starter manifests so downstream tools have canonical paths
    starters = {
        "scene-analysis/camera-poses.json": {
            "kind": "img2threejs.camera-poses",
            "version": 1,
            "roomId": room_id,
            "coordinateSystem": {"upAxis": "+Y", "floorY": 0.0, "units": "meters", "originDescription": "Room center on floor plane"},
            "landmarks": [],
            "cameras": [],
            "overlapPairs": [],
        },
        "scene-analysis/object-registry.json": {
            "kind": "img2threejs.object-registry",
            "version": 1,
            "roomId": room_id,
            "objects": [],
            "unresolvedAssociations": [],
        },
        "scene-analysis/architectural-registry.json": {
            "kind": "img2threejs.architectural-registry",
            "version": 1,
            "roomId": room_id,
            "components": [],
        },
        "scene-analysis/spatial-layout.json": {
            "kind": "img2threejs.spatial-layout",
            "version": 1,
            "roomId": room_id,
            "roomBounds": {"width": 4.0, "depth": 4.0, "height": 2.8, "estimated": True},
            "placements": [],
        },
        "environment/lighting/environment-lighting-spec.json": {
            "kind": "img2threejs.environment-lighting",
            "version": 1,
            "roomId": room_id,
            "naturalLight": [],
            "artificialLights": [],
            "ambient": {"type": "hemisphere", "skyColor": "#ffffff", "groundColor": "#d0d0d0", "intensity": 0.6, "estimated": True},
            "shadows": {"enabled": True, "type": "PCFSoftShadowMap", "softness": "medium", "intensity": 0.35},
            "atmosphere": {"toneMapping": "ACESFilmic", "exposure": 1.0, "colorBalance": "neutral", "notes": ""},
        },
    }
    for rel, payload in starters.items():
        target = project_dir / rel
        if not target.exists() or force:
            target.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    return state


def parse_ref_arg(raw: str) -> tuple[str, Path]:
    if "=" in raw:
        vp, p = raw.split("=", 1)
        return vp.strip() or "view", Path(p.strip())
    p = Path(raw.strip())
    return p.stem or "view", p


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Initialize a Mode B scene project directory.")
    parser.add_argument("project_dir", type=Path, help="Target scene project directory")
    parser.add_argument("--name", default="Reconstructed Room", help="Human-readable room name")
    parser.add_argument("--room-id", default="ROOM_001", help="Persistent room ID")
    parser.add_argument("--ref", action="append", default=[], help="Reference photo as viewpoint=path or path (repeatable)")
    parser.add_argument("--force", action="store_true", help="Overwrite existing starter files")
    args = parser.parse_args(argv)

    refs = [parse_ref_arg(r) for r in args.ref]
    try:
        state = init_scene_project(args.project_dir, args.name, args.room_id, refs, force=args.force)
    except (FileExistsError, FileNotFoundError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({
        "ok": True,
        "projectDir": str(args.project_dir.resolve()),
        "roomId": state["roomId"],
        "references": len(state["references"]),
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
