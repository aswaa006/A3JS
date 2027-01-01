#!/usr/bin/env python3
"""Geometry-aware spatial consistency validation for Mode B scenes.

Distinguishes:
  - confirmed-intersection
  - possible-intersection
  - intended-overlap
  - uncertain-contact
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path


def _obb_corners_xz(pos: list[float], dims: list[float], yaw_rad: float) -> list[tuple[float, float]]:
    hx, hz = dims[0] * 0.5, dims[2] * 0.5
    c, s = math.cos(yaw_rad), math.sin(yaw_rad)
    px, pz = pos[0], pos[2]
    corners = []
    for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        lx, lz = sx * hx, sz * hz
        corners.append((px + lx * c - lz * s, pz + lx * s + lz * c))
    return corners


def _sat_overlap_xz(c1: list[tuple[float, float]], c2: list[tuple[float, float]]) -> float:
    """Return minimum penetration depth in XZ via Separating Axis Theorem (0.0 if separated)."""
    min_pen = float("inf")
    for poly in (c1, c2):
        for i in range(4):
            p1, p2 = poly[i], poly[(i + 1) % 4]
            ax, az = -(p2[1] - p1[1]), p2[0] - p1[0]
            length = math.hypot(ax, az)
            if length < 1e-9:
                continue
            ax, az = ax / length, az / length
            proj1 = [p[0] * ax + p[1] * az for p in c1]
            proj2 = [p[0] * ax + p[1] * az for p in c2]
            overlap = min(max(proj1), max(proj2)) - max(min(proj1), min(proj2))
            if overlap <= 1e-5:
                return 0.0
            min_pen = min(min_pen, overlap)
    return min_pen if min_pen < float("inf") else 0.0


def validate_spatial_layout(layout: dict) -> tuple[bool, dict]:
    placements = layout.get("placements", [])
    bounds = layout.get("roomBounds", {})
    rw = float(bounds.get("width", 4.0))
    rd = float(bounds.get("depth", 4.0))
    rh = float(bounds.get("height", 2.8))

    findings: list[dict] = []
    confirmed_failures = 0

    for p in placements:
        oid = p.get("id", "unknown")
        pos = p.get("position", [0.0, 0.0, 0.0])
        dims = p.get("bounds", [0.5, 0.5, 0.5])  # [width, height, depth]
        rot = p.get("rotation", [0.0, 0.0, 0.0])
        support = p.get("support", "floor")

        # Floor / ceiling contact check
        min_y = pos[1]
        max_y = pos[1] + dims[1]
        if support == "floor":
            if min_y < -0.015:
                findings.append({"id": oid, "classification": "confirmed-intersection", "reason": f"pierces floor (minY={min_y:.3f}m)"})
                confirmed_failures += 1
            elif min_y > 0.03:
                cls = "uncertain-contact" if p.get("contactOccluded") else "confirmed-intersection"
                findings.append({"id": oid, "classification": cls, "reason": f"floats above floor (minY={min_y:.3f}m)"})
                if cls == "confirmed-intersection":
                    confirmed_failures += 1

        if max_y > rh + 0.02:
            findings.append({"id": oid, "classification": "confirmed-intersection", "reason": f"exceeds ceiling height ({max_y:.3f}m > {rh:.3f}m)"})
            confirmed_failures += 1

        # Wall boundary check using rotated OBB corners
        corners = _obb_corners_xz(pos, dims, float(rot[1]))
        half_w, half_d = rw * 0.5, rd * 0.5
        for cx, cz in corners:
            if abs(cx) > half_w + 0.02 or abs(cz) > half_d + 0.02:
                if p.get("wallMounted") or p.get("kind") == "architecture":
                    findings.append({"id": oid, "classification": "intended-overlap", "reason": "wall-mounted or architectural boundary contact"})
                else:
                    findings.append({"id": oid, "classification": "confirmed-intersection", "reason": f"extends outside room walls ({cx:.2f}, {cz:.2f})"})
                    confirmed_failures += 1
                break

    # Pairwise OBB + Y-interval checks
    for i in range(len(placements)):
        a = placements[i]
        for j in range(i + 1, len(placements)):
            b = placements[j]
            ay0, ay1 = a["position"][1], a["position"][1] + a["bounds"][1]
            by0, by1 = b["position"][1], b["position"][1] + b["bounds"][1]
            y_overlap = min(ay1, by1) - max(ay0, by0)
            if y_overlap <= 0.01:
                continue
            ca = _obb_corners_xz(a["position"], a["bounds"], float(a.get("rotation", [0, 0, 0])[1]))
            cb = _obb_corners_xz(b["position"], b["bounds"], float(b.get("rotation", [0, 0, 0])[1]))
            xz_pen = _sat_overlap_xz(ca, cb)
            if xz_pen <= 0.01:
                continue

            pair = [a["id"], b["id"]]
            allowed_pairs = {tuple(sorted(x)) for x in layout.get("intendedOverlaps", [])}
            if tuple(sorted(pair)) in allowed_pairs or a.get("support") == b["id"] or b.get("support") == a["id"]:
                findings.append({"pair": pair, "classification": "intended-overlap", "xzOverlap": round(xz_pen, 3), "yOverlap": round(y_overlap, 3)})
            elif xz_pen < 0.06 or y_overlap < 0.06:
                findings.append({"pair": pair, "classification": "possible-intersection", "xzOverlap": round(xz_pen, 3), "yOverlap": round(y_overlap, 3)})
            else:
                findings.append({"pair": pair, "classification": "confirmed-intersection", "xzOverlap": round(xz_pen, 3), "yOverlap": round(y_overlap, 3)})
                confirmed_failures += 1

    ok = confirmed_failures == 0
    return ok, {"passed": ok, "confirmedFailures": confirmed_failures, "findings": findings}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Geometry-aware Mode B spatial layout validation.")
    parser.add_argument("spatial_layout", type=Path)
    args = parser.parse_args(argv)
    if not args.spatial_layout.is_file():
        print(f"FAIL: file not found: {args.spatial_layout}", file=sys.stderr)
        return 1
    layout = json.loads(args.spatial_layout.read_text(encoding="utf-8"))
    ok, report = validate_spatial_layout(layout)
    print(json.dumps(report, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
