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
        module_count = len(list((ROOT / "BP" / "scripts").rglob("*.js")))
        self.assertIn(f"{module_count} JavaScript modules", result.stdout)

    def test_four_review_weapons_have_renderable_content(self) -> None:
        weapons = {
            "training_sword",
            "training_greatsword",
            "training_bow",
            "training_staff",
        }
        item_root = ROOT / "BP" / "items"
        attachable_root = ROOT / "RP" / "attachables"
        for name in weapons:
            item_path = item_root / f"{name}.json"
            attachable_path = attachable_root / f"{name}.player.json"
            self.assertTrue(item_path.is_file(), item_path)
            self.assertTrue(attachable_path.is_file(), attachable_path)
            item = json.loads(item_path.read_text(encoding="utf-8"))["minecraft:item"]
            attachable = json.loads(attachable_path.read_text(encoding="utf-8"))["minecraft:attachable"]
            self.assertEqual(item["description"]["identifier"], attachable["description"]["identifier"])
            self.assertIn("minecraft:icon", item["components"])
            self.assertIn("minecraft:swing_duration", item["components"])
            if name != "training_bow":
                self.assertEqual(item["components"]["minecraft:use_animation"], "none")

        bow = json.loads((item_root / "training_bow.json").read_text(encoding="utf-8"))["minecraft:item"]
        self.assertIn("minecraft:shooter", bow["components"])
        self.assertGreater(
            json.loads((item_root / "training_greatsword.json").read_text(encoding="utf-8"))["minecraft:item"]["components"]["minecraft:swing_duration"],
            json.loads((item_root / "training_sword.json").read_text(encoding="utf-8"))["minecraft:item"]["components"]["minecraft:swing_duration"],
        )
        rune = json.loads((item_root / "practice_skill_rune.json").read_text(encoding="utf-8"))["minecraft:item"]
        self.assertTrue(rune["components"]["minecraft:allow_off_hand"]["value"])
        self.assertEqual(rune["components"]["minecraft:use_animation"], "none")
        self.assertTrue((ROOT / "BP" / "scripts" / "input.js").is_file())
        self.assertTrue((ROOT / "BP" / "scripts" / "weapons.js").is_file())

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
