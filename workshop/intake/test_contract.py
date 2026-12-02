import unittest

from workshop.intake.contract import audit

ROW = {"ref": "AB-001", "destination": " Oslo ", "pieces": 2, "service": "standard"}


class ContractTests(unittest.TestCase):
    def test_strict_pieces_and_duplicate(self):
        result = audit([ROW, {**ROW, "pieces": "2"}, ROW])
        self.assertEqual(result["accepted"][0]["destination"], "Oslo")
        self.assertEqual(
            result["rejected"],
            [
                {"row": 2, "errors": [{"path": "pieces", "type": "int_type"}]},
                {"row": 3, "errors": [{"path": "ref", "type": "duplicate"}]},
            ],
        )

    def test_requires_a_list(self):
        with self.assertRaises(ValueError):
            audit({"oops": []})
