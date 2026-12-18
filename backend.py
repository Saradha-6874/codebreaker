"""Small shared operations for Codebreaker puzzles."""

from collections import Counter
import json

from db import (
    create_or_get_player,
    get_puzzle,
    initialize_database,
    list_puzzles,
    load_chat_history,
    save_chat_message,
    save_puzzle,
)


def validate_symbol_mapping(symbol_map: dict) -> None:
    """Validate a symbol-to-letter mapping."""
    if not isinstance(symbol_map, dict) or not symbol_map:
        raise ValueError("A symbol mapping must be a non-empty object.")

    seen_letters = set()
    for symbol, letter in symbol_map.items():
        if not isinstance(symbol, str) or len(symbol) != 1 or symbol.isspace():
            raise ValueError("Each mapping key must be one non-space symbol.")
        if not isinstance(letter, str) or len(letter) != 1 or not letter.isascii():
            raise ValueError("Each mapping value must be one ASCII letter.")
        if not letter.isalpha():
            raise ValueError("Each mapping value must be one ASCII letter.")

        normalized_letter = letter.upper()
        if normalized_letter in seen_letters:
            raise ValueError("Each mapping value must be a unique letter.")
        seen_letters.add(normalized_letter)


def encode_message(message: str, symbol_map: dict) -> str:
    """Encode letters with a symbol-to-letter mapping."""
    if not isinstance(message, str):
        raise ValueError("The message must be text.")

    validate_symbol_mapping(symbol_map)
    letter_to_symbol = {
        letter.upper(): symbol for symbol, letter in symbol_map.items()
    }

    encoded = []
    for character in message:
        if character.isalpha():
            symbol = letter_to_symbol.get(character.upper())
            if symbol is None:
                raise ValueError(
                    f"Missing symbol mapping for letter '{character.upper()}'."
                )
            encoded.append(symbol)
        else:
            encoded.append(character)

    return "".join(encoded)


def calculate_symbol_frequencies(encoded_text: str) -> dict[str, int]:
    """Count each symbol in an encoded puzzle."""
    if not isinstance(encoded_text, str):
        raise ValueError("Encoded text must be text.")

    symbols = [character for character in encoded_text if not character.isspace()]
    return dict(Counter(symbols))


def build_safe_solver_view(puzzle: dict) -> dict:
    """Return a solver view without the solution or symbol mapping."""
    required_fields = ("id", "title", "encoded_text", "created_at")
    missing_fields = [field for field in required_fields if field not in puzzle]
    if missing_fields:
        raise ValueError("Puzzle data is missing required fields.")

    return {
        "id": puzzle["id"],
        "title": puzzle["title"],
        "encoded_text": puzzle["encoded_text"],
        "frequencies": calculate_symbol_frequencies(puzzle["encoded_text"]),
        "created_at": puzzle["created_at"],
    }


def create_puzzle(
    owner_id: int,
    title: str,
    solution_text: str,
    symbol_map: dict,
    database_path: str = "codebreaker.db",
) -> int:
    """Validate, encode, and save a puzzle."""
    if not isinstance(title, str) or not title.strip():
        raise ValueError("A puzzle title is required.")
    if not isinstance(solution_text, str) or not solution_text.strip():
        raise ValueError("A solution message is required.")

    encoded_text = encode_message(solution_text, symbol_map)
    symbol_map_json = json.dumps(symbol_map, ensure_ascii=False)
    return save_puzzle(
        owner_id,
        title.strip(),
        encoded_text,
        solution_text,
        symbol_map_json,
        database_path,
    )


def generate_puzzle_hint(
    puzzle_id: int, database_path: str = "codebreaker.db"
) -> str:
    """Return a frequency hint without exposing a puzzle solution or mapping."""
    if isinstance(puzzle_id, bool) or not isinstance(puzzle_id, int) or puzzle_id <= 0:
        raise ValueError("A positive puzzle ID is required.")

    puzzle = get_puzzle(puzzle_id, database_path)
    if puzzle is None:
        raise ValueError("No puzzle was found for that puzzle ID.")

    frequencies = calculate_symbol_frequencies(puzzle["encoded_text"])
    if not frequencies:
        raise ValueError("The puzzle has no symbols to analyze.")

    highest_count = max(frequencies.values())
    most_frequent = [
        symbol
        for symbol, count in frequencies.items()
        if count == highest_count
    ]

    if len(most_frequent) == 1:
        symbol = most_frequent[0]
        return (
            f"The symbol '{symbol}' appears {highest_count} times, "
            "more than any other symbol."
        )

    symbols = "', '".join(most_frequent)
    return (
        f"The symbols '{symbols}' appear {highest_count} times each "
        "and tie for the highest frequency."
    )


def initialize_app_database(database_path: str) -> None:
    """Initialize the application database."""
    initialize_database(database_path)


def select_or_create_player(
    display_name: str, database_path: str = "codebreaker.db"
) -> int:
    """Create or select a pseudonymous profile."""
    return create_or_get_player(display_name, database_path)


def list_safe_puzzles(database_path: str = "codebreaker.db") -> list[dict]:
    """Return puzzle summaries without private fields."""
    return list_puzzles(database_path)


def get_safe_puzzle_view(
    puzzle_id: int, database_path: str = "codebreaker.db"
) -> dict | None:
    """Return a safe solver view for one puzzle."""
    puzzle = get_puzzle(puzzle_id, database_path)
    if puzzle is None:
        return None
    return build_safe_solver_view(puzzle)


def save_chat(
    player_id: int,
    role: str,
    content: str,
    puzzle_id: int | None = None,
    database_path: str = "codebreaker.db",
) -> int:
    """Save one profile chat message."""
    return save_chat_message(
        player_id,
        role,
        content,
        puzzle_id,
        database_path,
    )


def load_chat(
    player_id: int, database_path: str = "codebreaker.db"
) -> list[dict]:
    """Load one profile's chat history."""
    return load_chat_history(player_id, database_path)
