#!/usr/bin/env python3
"""Validate EnvironmentLightingSpec JSON for Mode B scenes."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def validate_environment_lighting(spec: dict) -> tuple[bool, list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if spec.get("kind") != "img2threejs.environment-lighting" or spec.get("version") != 1:
        errors.append("environment-lighting-spec.json must have kind='img2threejs.environment-lighting' and version=1")
        return False, errors, warnings

    nat = spec.get("naturalLight", [])
    art = spec.get("artificialLights", [])
    if not isinstance(nat, list) or not isinstance(art, list):
        errors.append("naturalLight and artificialLights must be arrays")
    elif not nat and not art:
        warnings.append("no naturalLight or artificialLights declared; relying on ambient fill only")

    amb = spec.get("ambient")
    if not isinstance(amb, dict) or not isinstance(amb.get("intensity"), (int, float)):
        errors.append("ambient must be an object with numeric intensity")

    sh = spec.get("shadows")
    if not isinstance(sh, dict) or not isinstance(sh.get("enabled"), bool):
        errors.append("shadows must declare boolean enabled")

    atm = spec.get("atmosphere")
    if not isinstance(atm, dict) or not isinstance(atm.get("exposure"), (int, float)):
        errors.append("atmosphere must declare numeric exposure and toneMapping")

    return len(errors) == 0, errors, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Mode B EnvironmentLightingSpec.")
    parser.add_argument("lighting_spec", type=Path)
    args = parser.parse_args(argv)
    if not args.lighting_spec.is_file():
        print(f"FAIL: file not found: {args.lighting_spec}", file=sys.stderr)
        return 1
    ok, errors, warnings = validate_environment_lighting(json.loads(args.lighting_spec.read_text(encoding="utf-8")))
    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error: {e}", file=sys.stderr)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
