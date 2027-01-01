#!/usr/bin/env python3
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "scripts" / "components"
sys.path.insert(0, str(SCRIPTS_DIR))

from component_library import (  # noqa: E402
    ComponentNotFoundError,
    ComponentVersionMismatchError,
    resolve_component,
    resolve_library_root,
    resolve_schema_path,
)
from discover_components import discover_components  # noqa: E402
from validate_registry import validate_registry  # noqa: E402


class TestComponentRegistry(unittest.TestCase):
    def test_registry_entries_and_imports_are_valid(self) -> None:
        ids = validate_registry()
        self.assertEqual(len(ids), 30)
        self.assertIn("plastic-chair", ids)
        self.assertIn("squat-toilet", ids)
        self.assertIn("human-character-rigged", ids)

    def test_discover_components_by_query_and_category(self) -> None:
        chairs = discover_components(query="chair", category="furniture")
        chair_ids = [c["id"] for c in chairs]
        self.assertIn("plastic-chair", chair_ids)
        self.assertTrue(all(c["category"] == "furniture" or c["category"].startswith("furniture/") for c in chairs))

        all_components = discover_components()
        self.assertEqual(len(all_components), 30)

    def test_resolve_component_entrypoint_and_missing_error(self) -> None:
        comp = resolve_component("plastic-chair")
        self.assertTrue(Path(comp["resolved_entrypoint"]).is_file())
        self.assertTrue(Path(comp["resolved_factory"]).is_file())

        with self.assertRaises(ComponentNotFoundError):
            resolve_component("nonexistent-component-xyz")

    def test_version_mismatch_raises_clear_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            (tmp_root / "registry").mkdir()
            (tmp_root / "registry" / "registry.json").write_text('{"components": []}', encoding="utf-8")
            (tmp_root / "package.json").write_text('{"version": "2.0.0"}', encoding="utf-8")
            with self.assertRaises(ComponentVersionMismatchError):
                resolve_library_root(override_dir=tmp_root, check_version=True)

    def test_manifest_schema_exists_and_is_valid_json(self) -> None:
        schema_path = resolve_schema_path()
        self.assertTrue(schema_path.exists())
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        self.assertEqual(
            schema.get("properties", {}).get("kind", {}).get("enum"),
            ["a3js.component-manifest", "img2threejs.component-manifest"],
        )
        self.assertIn("submit_to_official", schema.get("properties", {}))


if __name__ == "__main__":
    unittest.main()
