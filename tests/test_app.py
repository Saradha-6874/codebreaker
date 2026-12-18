import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from streamlit.testing.v1 import AppTest

from ai import (
    GeminiConfigurationError,
    GeminiServiceError,
    ask_codebreaker,
)
from backend import (
    create_puzzle,
    load_chat,
    save_chat,
    select_or_create_player,
)
from db import initialize_database


class StreamlitWorkflowTest(unittest.TestCase):
    def setUp(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        self.database_path = str(
            Path(temporary_directory.name) / "test_codebreaker.db"
        )
        initialize_database(self.database_path)

    def test_backend_workflow_for_streamlit(self):
        player_id = select_or_create_player("Student", self.database_path)
        puzzle_id = create_puzzle(
            player_id,
            "Library challenge",
            "MEET",
            {"△": "M", "○": "E", "□": "T"},
            self.database_path,
        )
        save_chat(
            player_id,
            "user",
            "What is a symbol mapping?",
            database_path=self.database_path,
        )
        save_chat(
            player_id,
            "assistant",
            "It connects a symbol to a letter.",
            database_path=self.database_path,
        )

        history = load_chat(player_id, self.database_path)
        self.assertEqual(puzzle_id, 1)
        self.assertEqual(
            [message["role"] for message in history],
            ["user", "assistant"],
        )

    def test_streamlit_shell_renders_without_exception(self):
        previous_database_path = os.environ.get("CODEBREAKER_DB_PATH")
        os.environ["CODEBREAKER_DB_PATH"] = self.database_path
        try:
            app_path = Path(__file__).resolve().parents[1] / "app.py"
            app = AppTest.from_file(str(app_path)).run()
        finally:
            if previous_database_path is None:
                os.environ.pop("CODEBREAKER_DB_PATH", None)
            else:
                os.environ["CODEBREAKER_DB_PATH"] = previous_database_path

        self.assertFalse(app.exception)
        self.assertEqual(
            [tab.label for tab in app.tabs],
            ["Welcome", "Create Puzzle", "Solve Puzzle", "AI Guide", "Help"],
        )

    def test_streamlit_create_solve_and_history_flow(self):
        previous_database_path = os.environ.get("CODEBREAKER_DB_PATH")
        os.environ["CODEBREAKER_DB_PATH"] = self.database_path
        app_path = Path(__file__).resolve().parents[1] / "app.py"
        try:
            with patch(
                "ai.ask_codebreaker",
                return_value="A symbol mapping connects symbols to letters.",
            ):
                app = AppTest.from_file(str(app_path)).run(timeout=10)
                app.tabs[0].text_input(key="profile_name").set_value("Student")
                app.tabs[0].button[0].click()
                app.run(timeout=10)

                app.tabs[1].text_input(key="puzzle_title").set_value(
                    "Library challenge"
                )
                app.tabs[1].text_area(key="puzzle_solution").set_value("MEET")
                app.tabs[1].button[0].click()
                app.run(timeout=10)

                self.assertEqual(
                    [item.value for item in app.tabs[1].success],
                    ["Puzzle 1 created."],
                )
                self.assertEqual(
                    [item.value for item in app.tabs[2].code],
                    ["△○○□"],
                )

                app.tabs[3].text_area(key="ai_question").set_value(
                    "What is a symbol mapping?"
                )
                app.tabs[3].button[0].click()
                app.run(timeout=10)
                self.assertEqual(len(app.tabs[3].chat_message), 2)

                refreshed_app = AppTest.from_file(str(app_path)).run(timeout=10)
                refreshed_app.tabs[0].text_input(
                    key="profile_name"
                ).set_value("Student")
                refreshed_app.tabs[0].button[0].click()
                refreshed_app.run(timeout=10)
                self.assertEqual(
                    len(refreshed_app.tabs[3].chat_message),
                    2,
                )
        finally:
            if previous_database_path is None:
                os.environ.pop("CODEBREAKER_DB_PATH", None)
            else:
                os.environ["CODEBREAKER_DB_PATH"] = previous_database_path

        self.assertFalse(app.exception)
        self.assertFalse(refreshed_app.exception)

    def test_ai_configuration_and_timeout_errors_are_clear(self):
        previous_database_path = os.environ.get("CODEBREAKER_DB_PATH")
        os.environ["CODEBREAKER_DB_PATH"] = self.database_path
        app_path = Path(__file__).resolve().parents[1] / "app.py"
        try:
            for error, expected_text in (
                (
                    GeminiConfigurationError(
                        "GEMINI_API_KEY is missing. Add it to .env."
                    ),
                    "GEMINI_API_KEY is missing",
                ),
                (
                    GeminiServiceError(
                        "Gemini request timed out. Check your network and try again."
                    ),
                    "timed out",
                ),
            ):
                with self.subTest(error=error):
                    with patch("ai.ask_codebreaker", side_effect=error):
                        app = AppTest.from_file(str(app_path)).run(timeout=10)
                        app.tabs[0].text_input(
                            key="profile_name"
                        ).set_value("Student")
                        app.tabs[0].button[0].click()
                        app.run(timeout=10)
                        app.tabs[1].text_input(
                            key="puzzle_title"
                        ).set_value("Library")
                        app.tabs[1].text_area(
                            key="puzzle_solution"
                        ).set_value("MEET")
                        app.tabs[1].button[0].click()
                        app.run(timeout=10)
                        self.assertEqual(
                            [item.value for item in app.tabs[2].code],
                            ["△○○□"],
                        )
                        app.tabs[3].text_area(key="ai_question").set_value(
                            "What is a symbol mapping?"
                        )
                        app.tabs[3].button[0].click()
                        app.run(timeout=10)

                    error_text = app.tabs[3].error[0].value
                    self.assertIn(expected_text, error_text)
                    self.assertFalse(app.exception)
        finally:
            if previous_database_path is None:
                os.environ.pop("CODEBREAKER_DB_PATH", None)
            else:
                os.environ["CODEBREAKER_DB_PATH"] = previous_database_path

    def test_bad_mapping_error_is_clear(self):
        previous_database_path = os.environ.get("CODEBREAKER_DB_PATH")
        os.environ["CODEBREAKER_DB_PATH"] = self.database_path
        app_path = Path(__file__).resolve().parents[1] / "app.py"
        try:
            app = AppTest.from_file(str(app_path)).run(timeout=10)
            app.tabs[0].text_input(key="profile_name").set_value("Student")
            app.tabs[0].button[0].click()
            app.run(timeout=10)
            app.tabs[1].text_input(key="puzzle_title").set_value("Invalid")
            app.tabs[1].text_area(key="puzzle_solution").set_value("MEET")
            app.tabs[1].text_area(key="puzzle_mapping").set_value(
                '{"△": "MM"}'
            )
            app.tabs[1].button[0].click()
            app.run(timeout=10)
        finally:
            if previous_database_path is None:
                os.environ.pop("CODEBREAKER_DB_PATH", None)
            else:
                os.environ["CODEBREAKER_DB_PATH"] = previous_database_path

        self.assertIn("one ASCII letter", app.tabs[1].error[0].value)
        self.assertFalse(app.exception)

    def test_unset_key_and_provider_timeout_raise_clear_errors(self):
        with patch.dict(
            os.environ,
            {
                "GEMINI_API_KEY": "",
                "GEMINI_MODEL": "test-model",
            },
        ):
            with patch("ai.load_dotenv"):
                with self.assertRaisesRegex(
                    GeminiConfigurationError,
                    "GEMINI_API_KEY is missing",
                ):
                    ask_codebreaker("What is a symbol mapping?")

        with patch.dict(
            os.environ,
            {
                "GEMINI_API_KEY": "test-key",
                "GEMINI_MODEL": "test-model",
            },
        ):
            fake_client = MagicMock()
            fake_client.chat.completions.create.side_effect = TimeoutError
            with patch("ai.OpenAI", return_value=fake_client):
                with self.assertRaisesRegex(
                    GeminiServiceError,
                    "timed out",
                ):
                    ask_codebreaker("What is a symbol mapping?")


if __name__ == "__main__":
    unittest.main()
