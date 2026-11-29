from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class ProjectValidationTests(unittest.TestCase):
    def test_project_validation_passes(self) -> None:
        result = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "validate.py")],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_mcaddon_is_reproducible_and_contains_linked_packs(self) -> None:
        with tempfile.TemporaryDirectory(prefix="gt-rpg-test-") as directory:
            first = Path(directory) / "first.mcaddon"
            second = Path(directory) / "second.mcaddon"
            for output in (first, second):
                subprocess.run(
                    [sys.executable, str(ROOT / "tools" / "build_addon.py"), "--output", str(output)],
                    cwd=ROOT,
                    check=True,
                    capture_output=True,
                    text=True,
                )

            self.assertEqual(hashlib.sha256(first.read_bytes()).digest(), hashlib.sha256(second.read_bytes()).digest())
            package_version = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["version"]
            expected = [f"GT-RPG-BP-{package_version}.mcpack", f"GT-RPG-RP-{package_version}.mcpack"]
            with zipfile.ZipFile(first, "r") as addon:
                self.assertEqual(sorted(addon.namelist()), sorted(expected))
                for pack_name in expected:
                    with zipfile.ZipFile(addon.open(pack_name), "r") as pack:
                        self.assertIn("manifest.json", pack.namelist())
                        manifest = json.loads(pack.read("manifest.json"))
                        self.assertEqual(manifest["format_version"], 2)


if __name__ == "__main__":
    unittest.main()
