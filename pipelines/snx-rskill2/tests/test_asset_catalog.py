import importlib.util
import json
import struct
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


PIPELINE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = Path(__file__).resolve().parents[3]


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


asset_catalog = load_module("asset_catalog", PIPELINE_DIR / "asset_catalog.py")
sys.modules["asset_catalog"] = asset_catalog
pipeline = load_module("snx_pipeline", PIPELINE_DIR / "pipeline.py")


class AssetCatalogTests(unittest.TestCase):
    def test_default_skill_bundle_is_discoverable(self):
        _, scripts = pipeline.skill_scripts()
        self.assertTrue((scripts / "setup_check.py").is_file())
        self.assertTrue((scripts / "build_scene.py").is_file())

    def test_catalog_separates_direct_archived_invalid_and_license_blocked_assets(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            glb = root / "UAL1_Standard.glb"
            glb.write_bytes(b"glTF" + struct.pack("<II", 2, 20) + bytes(8))
            (root / "broken.png").write_bytes(b"not a png")
            (root / "smoke.vdb").write_bytes(b"vdb data")
            archive = root / "animation_quaternius_Universal_Animation_Library_2[Standard].zip"
            with zipfile.ZipFile(archive, "w") as package:
                package.writestr("UAL2_Standard.glb", b"placeholder")

            result = asset_catalog.scan_assets(root)
            by_name = {Path(item["path"]).name: item for item in result["assets"]}

            self.assertEqual(by_name["UAL1_Standard.glb"]["role"], "animation")
            self.assertEqual(by_name["UAL1_Standard.glb"]["status"], "directly_consumable")
            self.assertEqual(by_name[archive.name]["status"], "ready_after_prepare")
            self.assertFalse(by_name["broken.png"]["valid_format"])
            self.assertTrue(by_name["broken.png"]["license_blocker"])
            self.assertEqual(by_name["smoke.vdb"]["status"], "pipeline_unsupported")
            self.assertIn("smoke.vdb", result["push_blockers"])
            self.assertEqual(result["invalid_count"], 1)
            self.assertEqual(result["pipeline_blocker_count"], 1)

    def test_write_catalog_is_machine_readable_and_deterministic(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "assets"
            root.mkdir()
            (root / "voice.wav").write_bytes(b"RIFF\x04\x00\x00\x00WAVE")
            output = Path(temporary) / "catalog.json"

            first = asset_catalog.write_catalog(root, output)
            second = json.loads(output.read_text(encoding="utf-8"))

            self.assertEqual(first, second)
            self.assertEqual(first["directly_consumable_count"], 1)


if __name__ == "__main__":
    unittest.main()
