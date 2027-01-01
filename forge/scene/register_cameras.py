#!/usr/bin/env python3
"""Validate multi-view camera registration before cross-view object association & placement."""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path


def _is_vec3(v: object) -> bool:
    return isinstance(v, list) and len(v) == 3 and all(isinstance(x, (int, float)) and math.isfinite(x) for x in v)


def validate_camera_registration(data: dict, *, min_confidence: float = 0.4) -> tuple[bool, list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if data.get("kind") != "img2threejs.camera-poses" or data.get("version") != 1:
        errors.append("camera-poses.json must have kind='img2threejs.camera-poses' and version=1")
        return False, errors, warnings

    coord = data.get("coordinateSystem")
    if not isinstance(coord, dict) or coord.get("upAxis") not in ("+Y", "Y"):
        errors.append("coordinateSystem.upAxis must be '+Y'")
    if not isinstance(coord, dict) or not isinstance(coord.get("floorY"), (int, float)):
        errors.append("coordinateSystem.floorY must be numeric")

    cameras = data.get("cameras")
    if not isinstance(cameras, list) or not cameras:
        errors.append("cameras must be a non-empty list")
        return False, errors, warnings

    cam_ids: set[str] = set()
    for idx, cam in enumerate(cameras):
        if not isinstance(cam, dict):
            errors.append(f"cameras[{idx}] must be an object")
            continue
        cid = cam.get("imageId")
        if not isinstance(cid, str) or not cid:
            errors.append(f"cameras[{idx}].imageId is required")
        elif cid in cam_ids:
            errors.append(f"duplicate camera imageId {cid!r}")
        else:
            cam_ids.add(cid)

        if not isinstance(cam.get("declaredViewpoint"), str) or not cam["declaredViewpoint"]:
            errors.append(f"cameras[{idx}].declaredViewpoint must preserve user viewpoint label")
        if not _is_vec3(cam.get("position")):
            errors.append(f"cameras[{idx}].position must be a 3-number [x, y, z] array")
        if not _is_vec3(cam.get("target")):
            errors.append(f"cameras[{idx}].target must be a 3-number [x, y, z] array")
        if cam.get("position") == cam.get("target"):
            errors.append(f"cameras[{idx}] position and target must not be identical")

        fov = cam.get("fovDegrees")
        if not isinstance(fov, (int, float)) or not (15 <= fov <= 120):
            errors.append(f"cameras[{idx}].fovDegrees must be between 15 and 120")

        conf = cam.get("poseConfidence")
        if not isinstance(conf, (int, float)) or not (0.0 <= conf <= 1.0):
            errors.append(f"cameras[{idx}].poseConfidence must be in [0.0, 1.0]")
        elif conf < min_confidence:
            warnings.append(f"cameras[{idx}] ({cid}) has low poseConfidence {conf:.2f} < {min_confidence:.2f}; verify alignment")

        if not isinstance(cam.get("uncertainty"), str) or not cam["uncertainty"].strip():
            warnings.append(f"cameras[{idx}] ({cid}) should document pose uncertainty explicitly")

    landmarks = data.get("landmarks", [])
    if len(cameras) > 1:
        if not isinstance(landmarks, list) or not landmarks:
            errors.append("multi-view camera registration requires shared visual landmarks in landmarks[]")
        else:
            for l_idx, lm in enumerate(landmarks):
                if not isinstance(lm, dict):
                    errors.append(f"landmarks[{l_idx}] must be an object")
                    continue
                obs = lm.get("observations", [])
                if not isinstance(obs, list) or len(obs) < 2:
                    errors.append(f"landmarks[{l_idx}] ({lm.get('id')}) must link at least 2 camera observations")
                    continue
                obs_cams = {o.get("imageId") for o in obs if isinstance(o, dict)}
                unknown = obs_cams - cam_ids
                if unknown:
                    errors.append(f"landmarks[{l_idx}] references unknown cameras: {sorted(unknown)}")

        overlaps = data.get("overlapPairs", [])
        if not isinstance(overlaps, list) or not overlaps:
            warnings.append("overlapPairs is empty; document viewpoint overlap analysis between camera pairs")

    return len(errors) == 0, errors, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Mode B camera-poses.json registration")
    parser.add_argument("camera_poses", type=Path)
    parser.add_argument("--min-confidence", type=float, default=0.4)
    args = parser.parse_args(argv)

    if not args.camera_poses.is_file():
        print(f"FAIL: file not found: {args.camera_poses}", file=sys.stderr)
        return 1
    data = json.loads(args.camera_poses.read_text(encoding="utf-8"))
    ok, errors, warnings = validate_camera_registration(data, min_confidence=args.min_confidence)
    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error: {e}", file=sys.stderr)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
