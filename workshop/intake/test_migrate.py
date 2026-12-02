import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from workshop.intake.migrate import migrate_file

ROW = {"ref": "AB-001", "destination": " Oslo ", "pieces": 2, "service": "express"}


class MigrationTests(unittest.TestCase):
    def test_success_and_failed_run_preserves_file(self):
        with TemporaryDirectory() as directory:
            source = Path(directory) / "legacy.json"
            target = Path(directory) / "v2.json"
            source.write_text(json.dumps([ROW]))
            migrate_file(source, target)
            output = target.read_bytes()
            self.assertEqual(
                json.loads(output),
                {
                    "version": 2,
                    "shipments": [
                        {
                            "reference": "AB-001",
                            "city": "Oslo",
                            "quantity": 2,
                            "priority": "high",
                        },
                    ],
                },
            )
            source.write_text(json.dumps([ROW, {**ROW, "pieces": "two"}]))
            with self.assertRaises(ValueError):
                migrate_file(source, target)
            self.assertEqual(target.read_bytes(), output)

    def test_prevents_overwriting_source(self):
        with self.assertRaises(ValueError):
            migrate_file(Path("legacy.json"), Path("./legacy.json"))
