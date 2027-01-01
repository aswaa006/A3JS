#!/usr/bin/env python3
"""Generate a starter procedural Three.js TypeScript module from an ArchitectureSculptSpec."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from validate_arch_spec import validate_arch_spec


def _pascal(name: str) -> str:
    parts = re.split(r"[^A-Za-z0-9]+", name)
    return "".join(p[:1].upper() + p[1:] for p in parts if p) or "ArchitecturalComponent"


def generate_arch_ts(spec: dict) -> str:
    arch_id = spec["archId"]
    kind = spec["kindType"]
    dims = spec["dimensions"]
    mats = spec["materials"]
    primary_mat = mats[0]
    color = primary_mat.get("baseColor", "#d8d4cc")
    rough = float(primary_mat.get("roughness", 0.75))
    metal = float(primary_mat.get("metalness", 0.0))
    fn_name = f"create{_pascal(arch_id)}"

    return f"""import * as THREE from 'three';

export type ArchitectureBuildOptions = {{
  wireframe?: boolean;
  castShadow?: boolean;
  receiveShadow?: boolean;
}};

/**
 * Starter procedural {kind} factory generated from ArchitectureSculptSpec ({arch_id}).
 * Refine geometry, openings, skirting/mouldings, and procedural textures through the
 * 8-stage architectural sculpting workflow before marking validation PASS.
 */
export function {fn_name}(options: ArchitectureBuildOptions = {{}}): THREE.Group {{
  const wireframe = options.wireframe ?? false;
  const castShadow = options.castShadow ?? true;
  const receiveShadow = options.receiveShadow ?? true;

  const group = new THREE.Group();
  group.name = {json.dumps(arch_id)};
  group.userData.archKind = {json.dumps(kind)};
  group.userData.estimated = {json.dumps(bool(dims.get('estimated', True)))};

  const primaryMat = new THREE.MeshStandardMaterial({{
    color: new THREE.Color().setStyle({json.dumps(color)}, THREE.SRGBColorSpace),
    roughness: {rough},
    metalness: {metal},
    wireframe,
  }});

  const bodyGeom = new THREE.BoxGeometry({dims['width']}, {dims['height']}, {dims['depth']});
  const bodyMesh = new THREE.Mesh(bodyGeom, primaryMat);
  bodyMesh.name = {json.dumps(arch_id + '_body')};
  bodyMesh.castShadow = castShadow;
  bodyMesh.receiveShadow = receiveShadow;
  group.add(bodyMesh);

  return group;
}}
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate starter Three.js TypeScript from ArchitectureSculptSpec.")
    parser.add_argument("spec_path", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)

    spec = json.loads(args.spec_path.read_text(encoding="utf-8"))
    ok, errors, _ = validate_arch_spec(spec)
    if not ok:
        for e in errors:
            print(f"error: {e}", file=sys.stderr)
        return 1

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(generate_arch_ts(spec), encoding="utf-8")
    print(str(args.out.resolve()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
