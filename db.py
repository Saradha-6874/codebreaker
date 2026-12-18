"""SQLite connection and schema initialization."""

import sqlite3
from datetime import datetime, timezone


DATABASE_PATH = "codebreaker.db"


class DatabaseUnavailableError(RuntimeError):
    """Raised when the SQLite database cannot be opened or initialized."""


def connect_database(database_path: str = DATABASE_PATH) -> sqlite3.Connection:
    """Open a SQLite connection with foreign-key checks enabled."""
    try:
        connection = sqlite3.connect(database_path)
    except sqlite3.Error as error:
        raise DatabaseUnavailableError(
            "The SQLite database is unavailable. Check the database path."
        ) from error
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database(database_path: str = DATABASE_PATH) -> None:
    """Create the Codebreaker tables and indexes if they do not exist."""
    connection = connect_database(database_path)
    try:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS players (
                id INTEGER PRIMARY KEY,
                display_name TEXT NOT NULL COLLATE NOCASE UNIQUE,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS puzzles (
                id INTEGER PRIMARY KEY,
                owner_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                encoded_text TEXT NOT NULL,
                solution_text TEXT NOT NULL,
                symbol_map_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (owner_id) REFERENCES players(id)
            );

            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY,
                player_id INTEGER NOT NULL,
                puzzle_id INTEGER,
                role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (player_id) REFERENCES players(id),
                FOREIGN KEY (puzzle_id) REFERENCES puzzles(id)
            );

            CREATE INDEX IF NOT EXISTS idx_puzzles_owner_created
                ON puzzles(owner_id, created_at);
            CREATE INDEX IF NOT EXISTS idx_chat_player_created
                ON chat_history(player_id, created_at);
            """
        )
        connection.commit()
    except sqlite3.Error as error:
        raise DatabaseUnavailableError(
            "The SQLite database could not be initialized."
        ) from error
    finally:
        connection.close()


def _utc_now() -> str:
    """Return the current UTC time in ISO-8601 format."""
    return datetime.now(timezone.utc).isoformat()


def create_or_get_player(
    display_name: str, database_path: str = DATABASE_PATH
) -> int:
    """Create a pseudonymous profile or return its existing ID."""
    if not isinstance(display_name, str):
        raise ValueError("A display name is required.")
    display_name = display_name.strip()
    if not display_name:
        raise ValueError("A display name is required.")

    connection = connect_database(database_path)
    try:
        connection.execute(
            "INSERT OR IGNORE INTO players (display_name, created_at) "
            "VALUES (?, ?)",
            (display_name, _utc_now()),
        )
        connection.commit()
        row = connection.execute(
            "SELECT id FROM players WHERE display_name = ? COLLATE NOCASE",
            (display_name,),
        ).fetchone()
        if row is None:
            raise RuntimeError("The profile could not be created.")
        return row[0]
    finally:
        connection.close()


def save_puzzle(
    owner_id: int,
    title: str,
    encoded_text: str,
    solution_text: str,
    symbol_map_json: str,
    database_path: str = DATABASE_PATH,
) -> int:
    """Save a puzzle and return its generated ID."""
    connection = connect_database(database_path)
    try:
        cursor = connection.execute(
            "INSERT INTO puzzles "
            "(owner_id, title, encoded_text, solution_text, symbol_map_json, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (
                owner_id,
                title,
                encoded_text,
                solution_text,
                symbol_map_json,
                _utc_now(),
            ),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def list_puzzles(database_path: str = DATABASE_PATH) -> list[dict]:
    """Return safe puzzle summaries without solution or mapping fields."""
    connection = connect_database(database_path)
    try:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            "SELECT id, title, encoded_text, created_at "
            "FROM puzzles ORDER BY created_at DESC, id DESC"
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


def get_puzzle(puzzle_id: int, database_path: str = DATABASE_PATH) -> dict | None:
    """Return a safe puzzle detail or None when it does not exist."""
    connection = connect_database(database_path)
    try:
        connection.row_factory = sqlite3.Row
        row = connection.execute(
            "SELECT id, title, encoded_text, created_at "
            "FROM puzzles WHERE id = ?",
            (puzzle_id,),
        ).fetchone()
        return dict(row) if row is not None else None
    finally:
        connection.close()


def save_chat_message(
    player_id: int,
    role: str,
    content: str,
    puzzle_id: int | None = None,
    database_path: str = DATABASE_PATH,
) -> int:
    """Save a chat message and return its generated ID."""
    if role not in ("user", "assistant"):
        raise ValueError("Chat role must be 'user' or 'assistant'.")
    if not isinstance(content, str) or not content.strip():
        raise ValueError("Chat content is required.")

    connection = connect_database(database_path)
    try:
        cursor = connection.execute(
            "INSERT INTO chat_history "
            "(player_id, puzzle_id, role, content, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (player_id, puzzle_id, role, content, _utc_now()),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def load_chat_history(
    player_id: int, database_path: str = DATABASE_PATH
) -> list[dict]:
    """Load one profile's chat history in chronological order."""
    connection = connect_database(database_path)
    try:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            "SELECT id, player_id, puzzle_id, role, content, created_at "
            "FROM chat_history WHERE player_id = ? "
            "ORDER BY created_at ASC, id ASC",
            (player_id,),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()
