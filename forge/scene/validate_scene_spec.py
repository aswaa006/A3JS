#!/usr/bin/env python3
"""Validate SceneSculptSpec, object-registry.json, and architectural-registry.json."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

VALID_OBJECT_CATEGORIES = (
    "major-furniture",
    "electronics-appliance",
    "storage-unit",
    "smaller-furniture",
    "decorative-object",
    "small-accessory",
    "lighting-fixture",
    "built-in-fixture",
)
VALID_EVIDENCE_CLASSES = ("observed", "partially-observed", "inferred", "estimated")


def validate_object_registry(reg: dict, *, allow_unresolved: bool = False) -> tuple[bool, list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if reg.get("kind") != "img2threejs.object-registry" or reg.get("version") != 1:
        errors.append("object-registry.json must have kind='img2threejs.object-registry' and version=1")
        return False, errors, warnings

    objects = reg.get("objects")
    if not isinstance(objects, list):
        errors.append("object-registry.json objects must be an array")
        return False, errors, warnings

    seen_ids: set[str] = set()
    for idx, obj in enumerate(objects):
        if not isinstance(obj, dict):
            errors.append(f"objects[{idx}] must be an object")
            continue
        oid = obj.get("objectId")
        if not isinstance(oid, str) or not oid:
            errors.append(f"objects[{idx}].objectId is required")
        elif oid in seen_ids:
            errors.append(f"duplicate physical objectId {oid!r} — consolidate multi-view observations under one ID")
        else:
            seen_ids.add(oid)

        cat = obj.get("category")
        if cat not in VALID_OBJECT_CATEGORIES:
            warnings.append(f"objects[{idx}] ({oid}) has non-standard category {cat!r}")

        obs = obj.get("observations", [])
        if not isinstance(obs, list) or not obs:
            errors.append(f"objects[{idx}] ({oid}) must reference at least one source image observation")
        else:
            for o_idx, o in enumerate(obs):
                if not isinstance(o, dict) or not isinstance(o.get("imageId"), str) or not o["imageId"]:
                    errors.append(f"objects[{idx}].observations[{o_idx}] requires imageId")

        ev = obj.get("evidenceClass")
        if ev not in VALID_EVIDENCE_CLASSES:
            errors.append(f"objects[{idx}] ({oid}) evidenceClass must be one of {VALID_EVIDENCE_CLASSES}")

        conf = obj.get("associationConfidence")
        if not isinstance(conf, (int, float)) or not (0.0 <= conf <= 1.0):
            errors.append(f"objects[{idx}] ({oid}) associationConfidence must be in [0.0, 1.0]")

        status = obj.get("associationStatus", "resolved")
        if status == "unresolved":
            msg = f"objects[{idx}] ({oid}) has unresolved cross-view association"
            if allow_unresolved:
                warnings.append(msg)
            else:
                errors.append(msg)

    unresolved = reg.get("unresolvedAssociations", [])
    if isinstance(unresolved, list) and unresolved:
        msg = f"{len(unresolved)} unresolved cross-view object association(s) remain in unresolvedAssociations[]"
        if allow_unresolved:
            warnings.append(msg)
        else:
            errors.append(msg)

    return len(errors) == 0, errors, warnings


def validate_arch_registry(reg: dict) -> tuple[bool, list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    if reg.get("kind") != "img2threejs.architectural-registry" or reg.get("version") != 1:
        errors.append("architectural-registry.json must have kind='img2threejs.architectural-registry' and version=1")
        return False, errors, warnings
    comps = reg.get("components")
    if not isinstance(comps, list) or not comps:
        errors.append("architectural-registry.json must contain a non-empty components[] list")
        return False, errors, warnings
    seen: set[str] = set()
    for idx, c in enumerate(comps):
        if not isinstance(c, dict) or not isinstance(c.get("archId"), str) or not c["archId"]:
            errors.append(f"components[{idx}].archId is required")
            continue
        aid = c["archId"]
        if aid in seen:
            errors.append(f"duplicate architectural archId {aid!r}")
        seen.add(aid)
        if not isinstance(c.get("kind"), str) or not c["kind"]:
            errors.append(f"components[{idx}] ({aid}).kind is required")
    return len(errors) == 0, errors, warnings


def validate_scene_sculpt_spec(spec: dict) -> tuple[bool, list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    if spec.get("kind") != "img2threejs.scene-sculpt-spec" or spec.get("version") != 1:
        errors.append("scene-sculpt-spec.json must have kind='img2threejs.scene-sculpt-spec' and version=1")
        return False, errors, warnings
    for req in ("roomId", "roomName", "roomBoundaries", "inventory"):
        if req not in spec:
            errors.append(f"missing required field {req!r}")
    bounds = spec.get("roomBoundaries", {})
    if isinstance(bounds, dict):
        if bounds.get("dimensionSource") == "estimated" and not bounds.get("estimated", False):
            warnings.append("roomBoundaries marked estimated in dimensionSource should set estimated=true")
    return len(errors) == 0, errors, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Mode B scene specs and registries.")
    parser.add_argument("--scene-spec", type=Path)
    parser.add_argument("--object-registry", type=Path, required=True)
    parser.add_argument("--arch-registry", type=Path, required=True)
    parser.add_argument("--allow-unresolved", action="store_true")
    args = parser.parse_args(argv)

    all_ok = True
    all_errors: list[str] = []
    all_warnings: list[str] = []

    if args.scene_spec:
        ok, errs, warns = validate_scene_sculpt_spec(json.loads(args.scene_spec.read_text(encoding="utf-8")))
        all_ok = all_ok and ok
        all_errors.extend(errs)
        all_warnings.extend(warns)

    ok, errs, warns = validate_object_registry(
        json.loads(args.object_registry.read_text(encoding="utf-8")),
        allow_unresolved=args.allow_unresolved,
    )
    all_ok = all_ok and ok
    all_errors.extend(errs)
    all_warnings.extend(warns)

    ok, errs, warns = validate_arch_registry(json.loads(args.arch_registry.read_text(encoding="utf-8")))
    all_ok = all_ok and ok
    all_errors.extend(errs)
    all_warnings.extend(warns)

    for w in all_warnings:
        print(f"warning: {w}")
    for e in all_errors:
        print(f"error: {e}", file=sys.stderr)
    print("PASS" if all_ok else "FAIL")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
