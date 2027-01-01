#!/usr/bin/env python3
"""Validate ArchitectureSculptSpec JSON for Mode B architectural components."""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

VALID_ARCH_KINDS = ("floor", "wall", "ceiling", "door", "window", "column", "archway", "built-in", "trim")
ARCH_STAGES = (
    "structural-blockout",
    "dimensional-refinement",
    "architectural-detailing",
    "surface-material",
    "fine-detailing",
    "lighting-interaction",
    "functional-elements",
    "optimization-validation",
)


def _vec3(v: object) -> bool:
    return isinstance(v, list) and len(v) == 3 and all(isinstance(x, (int, float)) and math.isfinite(x) for x in v)


def validate_arch_spec(spec: dict) -> tuple[bool, list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if spec.get("kind") != "img2threejs.architecture-sculpt-spec" or spec.get("version") != 1:
        errors.append("ArchitectureSculptSpec must have kind='img2threejs.architecture-sculpt-spec' and version=1")
        return False, errors, warnings

    for field in ("archId", "kindType", "name", "dimensions", "position", "orientation", "materials", "sourceImages", "evidenceClass", "confidence"):
        if field not in spec:
            errors.append(f"missing required field {field!r}")

    if spec.get("kindType") not in VALID_ARCH_KINDS:
        errors.append(f"kindType must be one of {VALID_ARCH_KINDS}")

    dims = spec.get("dimensions")
    if not isinstance(dims, dict) or not all(isinstance(dims.get(k), (int, float)) and dims[k] > 0 for k in ("width", "height", "depth")):
        errors.append("dimensions must specify positive width, height, and depth (meters)")

    if not _vec3(spec.get("position")):
        errors.append("position must be [x, y, z]")
    if not _vec3(spec.get("orientation")):
        errors.append("orientation must be [rx, ry, rz] radians")

    mats = spec.get("materials")
    if not isinstance(mats, list) or not mats:
        errors.append("materials must be a non-empty list of PBR material definitions")

    details = spec.get("surfaceDetails", [])
    if not isinstance(details, list) or not details:
        warnings.append("surfaceDetails is empty; architectural components should specify tiles, skirting, frames, mouldings, or finish details")

    imgs = spec.get("sourceImages")
    if not isinstance(imgs, list) or not imgs:
        errors.append("sourceImages must reference at least one source imageId")

    conf = spec.get("confidence")
    if not isinstance(conf, (int, float)) or not (0.0 <= conf <= 1.0):
        errors.append("confidence must be in [0.0, 1.0]")

    return len(errors) == 0, errors, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate an ArchitectureSculptSpec JSON file.")
    parser.add_argument("spec_path", type=Path)
    args = parser.parse_args(argv)
    if not args.spec_path.is_file():
        print(f"FAIL: file not found: {args.spec_path}", file=sys.stderr)
        return 1
    ok, errors, warnings = validate_arch_spec(json.loads(args.spec_path.read_text(encoding="utf-8")))
    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error: {e}", file=sys.stderr)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
