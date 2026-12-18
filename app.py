import json
import os
import sqlite3

import streamlit as st

import backend
from ai import (
    GeminiConfigurationError,
    GeminiServiceError,
    ask_codebreaker,
)
from db import DatabaseUnavailableError


DATABASE_PATH = os.getenv("CODEBREAKER_DB_PATH", "codebreaker.db")

st.set_page_config(page_title="Codebreaker")
st.title("Codebreaker")
st.warning(
    "This is a classroom demo, not secure secret storage. Use sample or "
    "public puzzle content only."
)

try:
    backend.initialize_app_database(DATABASE_PATH)
except (DatabaseUnavailableError, sqlite3.Error):
    st.error(
        "The SQLite database is unavailable. Check the database path and try again."
    )

welcome, create, solve, ai_guide, help = st.tabs(
    ["Welcome", "Create Puzzle", "Solve Puzzle", "AI Guide", "Help"]
)

with welcome:
    st.header("Welcome")
    st.write("Choose a pseudonym to create or reopen a local demo profile.")
    profile_name = st.text_input(
        "Pseudonym",
        key="profile_name",
        help="Use a display name, not your real name.",
    )
    if st.button("Select profile", use_container_width=True):
        try:
            player_id = backend.select_or_create_player(
                profile_name, DATABASE_PATH
            )
            st.session_state["player_id"] = player_id
            st.session_state["selected_profile_name"] = profile_name.strip()
            st.success(f"Selected profile: {profile_name.strip()}")
        except (DatabaseUnavailableError, sqlite3.Error):
            st.error(
                "The SQLite database is unavailable. Check the database path "
                "and try again."
            )
        except (ValueError, RuntimeError) as error:
            st.error(str(error))

    if "selected_profile_name" in st.session_state:
        st.caption(
            f"Current profile: {st.session_state['selected_profile_name']}"
        )

with create:
    st.header("Create Puzzle")
    if "player_id" not in st.session_state:
        st.info("Select a profile on the Welcome tab first.")
    else:
        st.write(
            "Enter a short sample message and a complete symbol-to-letter "
            "mapping. The app will encode the message for you."
        )
        title = st.text_input(
            "Puzzle title",
            key="puzzle_title",
            placeholder="Example: Library challenge",
        )
        solution = st.text_area(
            "Plaintext message",
            key="puzzle_solution",
            placeholder="Example: MEET AT NOON",
        )
        mapping_text = st.text_area(
            "Symbol-to-letter mapping as JSON",
            value='{"△": "M", "○": "E", "□": "T"}',
            key="puzzle_mapping",
            help="Use one symbol key and one ASCII letter value for each mapping.",
        )
        if st.button("Create puzzle", use_container_width=True):
            try:
                with st.spinner("Creating and encoding puzzle..."):
                    symbol_map = json.loads(mapping_text)
                    puzzle_id = backend.create_puzzle(
                        st.session_state["player_id"],
                        title,
                        solution,
                        symbol_map,
                        DATABASE_PATH,
                    )
                st.success(f"Puzzle {puzzle_id} created.")
            except json.JSONDecodeError:
                st.error("The mapping must be valid JSON.")
            except (DatabaseUnavailableError, sqlite3.Error):
                st.error(
                    "The SQLite database is unavailable. Check the database path "
                    "and try again."
                )
            except (ValueError, RuntimeError) as error:
                st.error(str(error))

with solve:
    st.header("Solve Puzzle")
    try:
        puzzles = backend.list_safe_puzzles(DATABASE_PATH)
    except (DatabaseUnavailableError, sqlite3.Error):
        st.error(
            "The SQLite database is unavailable. Check the database path "
            "and try again."
        )
        puzzles = []

    if not puzzles:
        st.info("No puzzles have been created yet.")
    else:
        puzzle_labels = {
            f"{puzzle['id']} - {puzzle['title']}": puzzle["id"]
            for puzzle in puzzles
        }
        selected_label = st.selectbox(
            "Choose a puzzle to solve",
            list(puzzle_labels),
            key="selected_puzzle",
        )
        puzzle_id = puzzle_labels[selected_label]
        try:
            puzzle = backend.get_safe_puzzle_view(puzzle_id, DATABASE_PATH)
        except (DatabaseUnavailableError, sqlite3.Error):
            st.error(
                "The SQLite database is unavailable. Check the database path "
                "and try again."
            )
            puzzle = None
        except (ValueError, RuntimeError) as error:
            st.error(str(error))
            puzzle = None

        if puzzle is None:
            st.warning(
                "The selected puzzle no longer exists. Select another puzzle."
            )
        else:
            st.subheader(puzzle["title"])
            st.caption(
                "Encoded text is shareable. Use the copy button in the box "
                "below to copy it."
            )
            st.code(puzzle["encoded_text"], language=None)
            st.write("Symbol frequencies")
            st.dataframe(
                [
                    {"symbol": symbol, "count": count}
                    for symbol, count in puzzle["frequencies"].items()
                ],
                hide_index=True,
            )
            if st.button("Request a safe hint", use_container_width=True):
                try:
                    with st.spinner("Generating a safe hint..."):
                        hint = backend.generate_puzzle_hint(
                            puzzle_id, DATABASE_PATH
                        )
                    st.info(hint)
                except (DatabaseUnavailableError, sqlite3.Error):
                    st.error(
                        "The SQLite database is unavailable. Check the database "
                        "path and try again."
                    )
                except (ValueError, RuntimeError) as error:
                    st.error(str(error))

with ai_guide:
    st.header("AI Guide")
    if "player_id" not in st.session_state:
        st.info("Select a profile on the Welcome tab first.")
    else:
        st.write(
            "Ask about Codebreaker rules, mappings, user guidance, FAQ, or "
            "beginner cryptography."
        )
        question = st.text_area(
            "Your question",
            key="ai_question",
            placeholder="Example: What should a solver look at before guessing?",
        )
        if st.button("Ask AI Guide", use_container_width=True):
            try:
                with st.spinner("Asking the AI Guide..."):
                    backend.save_chat(
                        st.session_state["player_id"],
                        "user",
                        question,
                        database_path=DATABASE_PATH,
                    )
                    answer = ask_codebreaker(question)
                    backend.save_chat(
                        st.session_state["player_id"],
                        "assistant",
                        answer,
                        database_path=DATABASE_PATH,
                    )
            except GeminiConfigurationError as error:
                st.error(str(error))
            except GeminiServiceError as error:
                st.error(str(error))
            except (DatabaseUnavailableError, sqlite3.Error):
                st.error(
                    "The SQLite database is unavailable. Check the database path "
                    "and try again."
                )
            except (ValueError, RuntimeError) as error:
                st.error(str(error))

        try:
            history = backend.load_chat(
                st.session_state["player_id"], DATABASE_PATH
            )
        except (DatabaseUnavailableError, sqlite3.Error):
            st.error(
                "The SQLite database is unavailable. Check the database path "
                "and try again."
            )
            history = []

        for message in history:
            with st.chat_message(message["role"]):
                st.write(message["content"])

with help:
    st.header("Help")
    st.write(
        "1. Select a pseudonym on Welcome.\n"
        "2. Create a complete mapping and short sample message.\n"
        "3. Select the puzzle on Solve Puzzle.\n"
        "4. Compare symbol frequencies and request a safe hint.\n"
        "5. Ask the AI Guide about project documents."
    )
    st.write(
        "Codebreaker stores local demo data. It is not secure secret storage "
        "and does not authenticate users."
    )


