"""Unit tests for Mode B scene, camera, architecture, spatial, lighting, and asset tooling."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "forge" / "scene"))

import assemble_scene  # noqa: E402
import asset_manager  # noqa: E402
import generate_arch_factory  # noqa: E402
import init_project  # noqa: E402
import register_cameras  # noqa: E402
import validate_arch_spec  # noqa: E402
import validate_lighting  # noqa: E402
import validate_scene_spec  # noqa: E402
import validate_spatial  # noqa: E402


class TestModeBSceneTooling(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.ref_n = self.root / "north.png"
        self.ref_s = self.root / "south.png"
        self.ref_n.write_bytes(b"PNG_NORTH")
        self.ref_s.write_bytes(b"PNG_SOUTH")
        self.proj = self.root / "room_proj"
        init_project.init_scene_project(
            self.proj,
            "Test Living Room",
            "ROOM_001",
            [("north", self.ref_n), ("south", self.ref_s)],
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_camera_registration_requires_shared_landmarks(self) -> None:
        bad = {
            "kind": "img2threejs.camera-poses",
            "version": 1,
            "coordinateSystem": {"upAxis": "+Y", "floorY": 0.0},
            "cameras": [
                {"imageId": "IMG_001", "declaredViewpoint": "north", "position": [0, 1.5, 2], "target": [0, 1, 0], "fovDegrees": 55, "poseConfidence": 0.8, "uncertainty": "est"},
                {"imageId": "IMG_002", "declaredViewpoint": "south", "position": [0, 1.5, -2], "target": [0, 1, 0], "fovDegrees": 55, "poseConfidence": 0.8, "uncertainty": "est"},
            ],
            "landmarks": [],
        }
        ok, errs, _ = register_cameras.validate_camera_registration(bad)
        self.assertFalse(ok)
        self.assertTrue(any("landmarks" in e for e in errs))

        bad["landmarks"] = [{"id": "LM_CORNER_NE", "observations": [{"imageId": "IMG_001"}, {"imageId": "IMG_002"}]}]
        ok2, errs2, _ = register_cameras.validate_camera_registration(bad)
        self.assertTrue(ok2, errs2)

    def test_cross_view_object_identity_and_unresolved(self) -> None:
        reg = {
            "kind": "img2threejs.object-registry",
            "version": 1,
            "objects": [
                {
                    "objectId": "CHAIR_001",
                    "category": "major-furniture",
                    "observations": [{"imageId": "IMG_001"}, {"imageId": "IMG_002"}],
                    "evidenceClass": "observed",
                    "associationConfidence": 0.91,
                    "associationStatus": "resolved",
                }
            ],
            "unresolvedAssociations": [{"candidate": "LAMP_MAYBE", "reason": "occluded"}],
        }
        ok, _, _ = validate_scene_spec.validate_object_registry(reg, allow_unresolved=False)
        self.assertFalse(ok)
        ok_warn, _, warns = validate_scene_spec.validate_object_registry(reg, allow_unresolved=True)
        self.assertTrue(ok_warn)
        self.assertTrue(warns)

    def test_arch_spec_and_factory_generation(self) -> None:
        spec = {
            "kind": "img2threejs.architecture-sculpt-spec",
            "version": 1,
            "archId": "FLOOR_001",
            "kindType": "floor",
            "name": "Tiled Living Room Floor",
            "dimensions": {"width": 4.5, "height": 0.08, "depth": 3.8, "estimated": True},
            "position": [0.0, -0.04, 0.0],
            "orientation": [0.0, 0.0, 0.0],
            "materials": [{"id": "tile_mat", "baseColor": "#dcd6cc", "roughness": 0.45, "metalness": 0.0}],
            "surfaceDetails": ["60x60cm ceramic tiles with 3mm grout"],
            "sourceImages": ["IMG_001", "IMG_002"],
            "evidenceClass": "observed",
            "confidence": 0.85,
        }
        ok, errs, _ = validate_arch_spec.validate_arch_spec(spec)
        self.assertTrue(ok, errs)
        ts = generate_arch_factory.generate_arch_ts(spec)
        self.assertIn("export function createFLOOR001", ts)

    def test_spatial_validation_classifications(self) -> None:
        layout = {
            "roomBounds": {"width": 4.0, "depth": 4.0, "height": 2.8},
            "intendedOverlaps": [["CHAIR_001", "DESK_001"]],
            "placements": [
                {"id": "DESK_001", "position": [0.0, 0.0, 0.0], "bounds": [1.4, 0.75, 0.7], "rotation": [0, 0, 0], "support": "floor"},
                {"id": "CHAIR_001", "position": [0.0, 0.0, 0.2], "bounds": [0.6, 1.0, 0.6], "rotation": [0, 0.3, 0], "support": "floor"},
            ],
        }
        ok, rep = validate_spatial.validate_spatial_layout(layout)
        self.assertTrue(ok, rep)
        self.assertEqual(rep["findings"][0]["classification"], "intended-overlap")

        # Piercing floor -> confirmed-intersection
        layout["placements"][1]["position"][1] = -0.1
        ok2, rep2 = validate_spatial.validate_spatial_layout(layout)
        self.assertFalse(ok2)
        self.assertEqual(rep2["findings"][0]["classification"], "confirmed-intersection")

    def test_asset_manager_versioning_rollback_and_impact(self) -> None:
        asset_dir = self.proj / "assets" / "CHAIR_001"
        asset_dir.mkdir(parents=True)
        model_ts = asset_dir / "createModel.ts"
        model_ts.write_text("// v1", encoding="utf-8")

        asset_manager.register_dependency(
            self.proj, "WALL_NORTH_001", kind="architecture", path="architecture/WALL_NORTH_001", viewpoints=["north"]
        )
        asset_manager.register_dependency(
            self.proj, "CHAIR_001", kind="object", path="assets/CHAIR_001",
            arch_attachments=["WALL_NORTH_001"], viewpoints=["north", "east"],
        )
        v1 = asset_manager.snapshot_version(self.proj, "assets", "CHAIR_001", note="validated v1")
        self.assertEqual(v1, "v1")
        model_ts.write_text("// broken edit", encoding="utf-8")
        asset_manager.rollback_version(self.proj, "assets", "CHAIR_001", "v1")
        self.assertEqual(model_ts.read_text(encoding="utf-8"), "// v1")

        impact = asset_manager.compute_impacted(self.proj, "WALL_NORTH_001")
        self.assertIn("CHAIR_001", impact["impactedComponents"])
        self.assertEqual(impact["affectedViewpoints"], ["east", "north"])

        # Cross-scene reuse import
        other_proj = self.root / "other_room"
        other_proj.mkdir()
        imported = asset_manager.import_reusable_asset(asset_dir, other_proj, "CHAIR_COPY")
        self.assertTrue((imported / "createModel.ts").is_file())

    def test_lighting_and_scene_assembly(self) -> None:
        lighting = json.loads((self.proj / "environment" / "lighting" / "environment-lighting-spec.json").read_text(encoding="utf-8"))
        ok, errs, _ = validate_lighting.validate_environment_lighting(lighting)
        self.assertTrue(ok, errs)
        res = assemble_scene.assemble_scene_project(self.proj, ROOT / "node_modules" / "three")
        self.assertTrue(res["ok"])
        self.assertTrue((self.proj / "scene" / "scene-assembly.ts").is_file())
        self.assertTrue((self.proj / "scene" / "render_scene.mjs").is_file())


if __name__ == "__main__":
    unittest.main()
