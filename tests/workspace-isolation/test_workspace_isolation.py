#!/usr/bin/env python3
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "scripts" / "workspace-init"
sys.path.insert(0, str(SCRIPTS_DIR))

from create_project import create_project  # noqa: E402
from create_workspace import create_workspace  # noqa: E402
from workspace_paths import WorkspaceIsolationError, assert_within_project  # noqa: E402


class TestWorkspaceIsolation(unittest.TestCase):
    def test_separate_workspaces_and_projects_stay_isolated(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "workspaces"
            ws2 = create_workspace("developer-02", root=root)
            ws3 = create_workspace("developer-03", root=root)
            self.assertTrue((ws2 / "projects").is_dir())
            self.assertTrue((ws3 / "projects").is_dir())

            p2 = create_project("developer-02", "office-environment", "mode-b", root=root)
            p3 = create_project("developer-03", "desk-lamp", "mode-a", root=root)
            self.assertTrue((p2 / "scene-analysis" / "scene-state.json").is_file())
            self.assertTrue((p3 / ".img2threejs").is_dir())

            # Duplicate workspace/project must fail
            with self.assertRaises(WorkspaceIsolationError):
                create_workspace("developer-02", root=root)
            with self.assertRaises(WorkspaceIsolationError):
                create_project("developer-02", "office-environment", "mode-b", root=root)

            # Cross-workspace write & path traversal must be rejected
            with self.assertRaises(WorkspaceIsolationError):
                assert_within_project(p3 / "model.ts", p2)
            with self.assertRaises(WorkspaceIsolationError):
                create_project("developer-02", "../developer-03", "mode-a", root=root)


if __name__ == "__main__":
    unittest.main()
