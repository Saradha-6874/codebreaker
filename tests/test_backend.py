import unittest

from backend import (
    build_safe_solver_view,
    calculate_symbol_frequencies,
    encode_message,
    validate_symbol_mapping,
)


class PuzzleOperationsTest(unittest.TestCase):
    def setUp(self):
        self.symbol_map = {
            "△": "M",
            "○": "E",
            "□": "T",
            "◇": "A",
            "☆": "N",
            "☼": "O",
        }

    def test_valid_mapping_and_message_encoding(self):
        validate_symbol_mapping(self.symbol_map)
        encoded = encode_message("MEET AT NOON", self.symbol_map)
        self.assertEqual(encoded, "△○○□ ◇□ ☆☼☼☆")

    def test_missing_mapping_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Missing symbol mapping"):
            encode_message("MEET", {"△": "M", "○": "E"})

    def test_invalid_mapping_value_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "one ASCII letter"):
            validate_symbol_mapping({"△": "MM"})

    def test_symbol_frequencies_are_counted(self):
        frequencies = calculate_symbol_frequencies("△○○□ ◇□")
        self.assertEqual(frequencies, {"△": 1, "○": 2, "□": 2, "◇": 1})

    def test_safe_solver_view_excludes_private_fields(self):
        puzzle = {
            "id": 12,
            "title": "Library challenge",
            "encoded_text": "△○○□",
            "solution_text": "MEET",
            "symbol_map_json": '{"△":"M","○":"E","□":"T"}',
            "created_at": "2026-12-16T12:00:00+00:00",
        }

        safe_view = build_safe_solver_view(puzzle)

        self.assertEqual(safe_view["frequencies"], {"△": 1, "○": 2, "□": 1})
        self.assertNotIn("solution_text", safe_view)
        self.assertNotIn("symbol_map_json", safe_view)
        self.assertNotIn("symbol_map", safe_view)


if __name__ == "__main__":
    unittest.main()
