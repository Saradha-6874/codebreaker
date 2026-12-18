import os
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from backend import create_puzzle, select_or_create_player
from db import initialize_database


class FastAPIPuzzleTest(unittest.TestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.database_path = str(
            Path(temporary_directory.name) / "test_codebreaker.db"
        )
        os.environ["CODEBREAKER_DB_PATH"] = self.database_path
        initialize_database(self.database_path)

        import api

        api.DATABASE_PATH = self.database_path
        self.client = TestClient(api.app)

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_create_and_get_puzzle_are_safe(self):
        owner_id = select_or_create_player("Student", self.database_path)
        response = self.client.post(
            "/puzzles",
            json={
                "owner_id": owner_id,
                "title": "Library challenge",
                "solution_text": "MEET",
                "symbol_map": {"△": "M", "○": "E", "□": "T"},
            },
        )

        self.assertEqual(response.status_code, 201)
        created = response.json()
        self.assertEqual(created["encoded_text"], "△○○□")
        self.assertNotIn("solution_text", created)
        self.assertNotIn("symbol_map", created)

        detail = self.client.get(f"/puzzles/{created['id']}")
        self.assertEqual(detail.status_code, 200)
        detail_json = detail.json()
        self.assertEqual(detail_json["frequencies"], {"△": 1, "○": 2, "□": 1})
        self.assertNotIn("solution_text", detail_json)
        self.assertNotIn("symbol_map_json", detail_json)

    def test_invalid_and_unknown_puzzles(self):
        invalid = self.client.post(
            "/puzzles",
            json={
                "owner_id": 1,
                "title": "Invalid",
                "solution_text": "MEET",
                "symbol_map": {"△": "MM"},
            },
        )
        self.assertEqual(invalid.status_code, 422)

        missing_owner = self.client.post(
            "/puzzles",
            json={
                "owner_id": 999,
                "title": "Missing owner",
                "solution_text": "MEET",
                "symbol_map": {"△": "M", "○": "E", "□": "T"},
            },
        )
        self.assertEqual(missing_owner.status_code, 404)

        missing_puzzle = self.client.get("/puzzles/999")
        self.assertEqual(missing_puzzle.status_code, 404)

        invalid_id = self.client.get("/puzzles/0")
        self.assertEqual(invalid_id.status_code, 422)

    def test_hint_is_safe_and_unknown_puzzle_returns_404(self):
        owner_id = select_or_create_player("Student", self.database_path)
        puzzle_id = create_puzzle(
            owner_id,
            "Library challenge",
            "MEET",
            {"△": "M", "○": "E", "□": "T"},
            self.database_path,
        )

        response = self.client.post(f"/puzzles/{puzzle_id}/hint", json={})
        self.assertEqual(response.status_code, 200)
        hint = response.json()["hint"]
        self.assertIn("symbol", hint.lower())
        self.assertNotIn("MEET", hint)
        self.assertNotIn("symbol_map", hint)

        missing = self.client.post("/puzzles/999/hint", json={})
        self.assertEqual(missing.status_code, 404)

    def test_database_unavailable_returns_503(self):
        import api

        directory_path = Path(self.database_path).parent / "database-directory"
        directory_path.mkdir()
        api.DATABASE_PATH = str(directory_path)

        response = self.client.get("/puzzles/1")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.json(),
            {"detail": "The puzzle database is unavailable."},
        )


if __name__ == "__main__":
    unittest.main()
