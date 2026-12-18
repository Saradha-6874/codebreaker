import tempfile
import unittest
from pathlib import Path

from backend import create_puzzle
from db import (
    connect_database,
    create_or_get_player,
    get_puzzle,
    initialize_database,
    list_puzzles,
    load_chat_history,
    save_chat_message,
)


class DatabaseSchemaTest(unittest.TestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.database_path = str(
            Path(temporary_directory.name) / "test_codebreaker.db"
        )

    def test_schema_and_indexes_are_created(self):
        initialize_database(self.database_path)

        connection = connect_database(self.database_path)
        try:
            table_rows = connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            ).fetchall()
            table_names = {row[0] for row in table_rows}
            self.assertTrue(
                {"players", "puzzles", "chat_history"}.issubset(table_names)
            )

            index_rows = connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'index'"
            ).fetchall()
            index_names = {row[0] for row in index_rows}
            self.assertIn("idx_puzzles_owner_created", index_names)
            self.assertIn("idx_chat_player_created", index_names)

            foreign_keys = connection.execute(
                "PRAGMA foreign_key_list(puzzles)"
            ).fetchall()
            self.assertEqual(foreign_keys[0][2], "players")

            chat_foreign_keys = connection.execute(
                "PRAGMA foreign_key_list(chat_history)"
            ).fetchall()
            referenced_tables = {row[2] for row in chat_foreign_keys}
            self.assertEqual(referenced_tables, {"players", "puzzles"})
        finally:
            connection.close()

    def test_foreign_keys_are_enabled(self):
        initialize_database(self.database_path)
        connection = connect_database(self.database_path)
        try:
            foreign_keys = connection.execute("PRAGMA foreign_keys").fetchone()[0]
            self.assertEqual(foreign_keys, 1)
        finally:
            connection.close()

    def test_repeated_initialization_is_safe(self):
        initialize_database(self.database_path)
        initialize_database(self.database_path)

        connection = connect_database(self.database_path)
        try:
            table_count = connection.execute(
                "SELECT COUNT(*) FROM sqlite_master "
                "WHERE type = 'table' AND name IN (?, ?, ?)",
                ("players", "puzzles", "chat_history"),
            ).fetchone()[0]
            self.assertEqual(table_count, 3)
        finally:
            connection.close()

    def test_profiles_puzzles_and_chat_history_are_persisted(self):
        initialize_database(self.database_path)
        first_player = create_or_get_player("Student One", self.database_path)
        second_player = create_or_get_player("Student Two", self.database_path)
        duplicate_player = create_or_get_player("student one", self.database_path)
        self.assertEqual(first_player, duplicate_player)

        symbol_map = {"△": "M", "○": "E", "□": "T"}
        puzzle_id = create_puzzle(
            first_player,
            "Library challenge",
            "MEET",
            symbol_map,
            self.database_path,
        )

        save_chat_message(
            first_player,
            "user",
            "What is a symbol mapping?",
            puzzle_id,
            self.database_path,
        )
        save_chat_message(
            first_player,
            "assistant",
            "It connects a symbol to a letter.",
            puzzle_id,
            self.database_path,
        )
        save_chat_message(
            second_player,
            "user",
            "Second profile message",
            database_path=self.database_path,
        )

        first_history = load_chat_history(first_player, self.database_path)
        second_history = load_chat_history(second_player, self.database_path)
        self.assertEqual(
            [message["role"] for message in first_history],
            ["user", "assistant"],
        )
        self.assertEqual(
            [message["content"] for message in first_history],
            ["What is a symbol mapping?", "It connects a symbol to a letter."],
        )
        self.assertEqual(len(second_history), 1)
        self.assertEqual(second_history[0]["content"], "Second profile message")

        puzzle_list = list_puzzles(self.database_path)
        puzzle_detail = get_puzzle(puzzle_id, self.database_path)
        self.assertEqual(puzzle_list[0]["encoded_text"], "△○○□")
        self.assertEqual(puzzle_detail["encoded_text"], "△○○□")
        for puzzle in puzzle_list + [puzzle_detail]:
            self.assertNotIn("solution_text", puzzle)
            self.assertNotIn("symbol_map_json", puzzle)
            self.assertNotIn("symbol_map", puzzle)


if __name__ == "__main__":
    unittest.main()
