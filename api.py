import os
import sqlite3

from fastapi import FastAPI, HTTPException, Path
from pydantic import BaseModel, Field

from db import DatabaseUnavailableError

app = FastAPI(title="Codebreaker API")

DATABASE_PATH = os.getenv("CODEBREAKER_DB_PATH", "codebreaker.db")


class PuzzleCreateRequest(BaseModel):
    owner_id: int = Field(gt=0)
    title: str = Field(min_length=1)
    solution_text: str = Field(min_length=1)
    symbol_map: dict[str, str]


class PuzzleCreateResponse(BaseModel):
    id: int
    title: str
    encoded_text: str
    created_at: str


class PuzzleDetailResponse(BaseModel):
    id: int
    title: str
    encoded_text: str
    frequencies: dict[str, int]
    created_at: str


class PuzzleHintResponse(BaseModel):
    puzzle_id: int
    hint: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/puzzles", response_model=PuzzleCreateResponse, status_code=201)
def create_puzzle(request: PuzzleCreateRequest):
    from backend import create_puzzle, get_safe_puzzle_view
    from backend import initialize_app_database

    try:
        initialize_app_database(DATABASE_PATH)
        puzzle_id = create_puzzle(
            request.owner_id,
            request.title,
            request.solution_text,
            request.symbol_map,
            DATABASE_PATH,
        )
        puzzle = get_safe_puzzle_view(puzzle_id, DATABASE_PATH)
    except sqlite3.IntegrityError as error:
        raise HTTPException(
            status_code=404,
            detail="The owner profile does not exist.",
        ) from error
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except DatabaseUnavailableError as error:
        raise HTTPException(
            status_code=503,
            detail="The puzzle database is unavailable.",
        ) from error
    except (DatabaseUnavailableError, sqlite3.Error) as error:
        raise HTTPException(
            status_code=503,
            detail="The puzzle database is unavailable.",
        ) from error

    if puzzle is None:
        raise HTTPException(status_code=404, detail="The puzzle was not found.")

    return {
        "id": puzzle["id"],
        "title": puzzle["title"],
        "encoded_text": puzzle["encoded_text"],
        "created_at": puzzle["created_at"],
    }


@app.get("/puzzles/{puzzle_id}", response_model=PuzzleDetailResponse)
def get_puzzle(puzzle_id: int = Path(gt=0)):
    from backend import get_safe_puzzle_view, initialize_app_database

    try:
        initialize_app_database(DATABASE_PATH)
        puzzle = get_safe_puzzle_view(puzzle_id, DATABASE_PATH)
    except (DatabaseUnavailableError, sqlite3.Error) as error:
        raise HTTPException(
            status_code=503,
            detail="The puzzle database is unavailable.",
        ) from error

    if puzzle is None:
        raise HTTPException(status_code=404, detail="The puzzle was not found.")

    return puzzle


@app.post("/puzzles/{puzzle_id}/hint", response_model=PuzzleHintResponse)
def get_puzzle_hint(puzzle_id: int = Path(gt=0)):
    from backend import generate_puzzle_hint, initialize_app_database

    try:
        initialize_app_database(DATABASE_PATH)
        hint = generate_puzzle_hint(puzzle_id, DATABASE_PATH)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except (DatabaseUnavailableError, sqlite3.Error) as error:
        raise HTTPException(
            status_code=503,
            detail="The puzzle database is unavailable.",
        ) from error

    return {"puzzle_id": puzzle_id, "hint": hint}
