# Codebreaker

Codebreaker is a workshop web application for creating and solving invented symbol-substitution puzzles. It uses a Streamlit interface, shared Python backend logic, SQLite storage, local document RAG, a Gemini-compatible AI client, and a FastAPI demo service.

This is a classroom project. It is **not secure secret storage**, it has no user authentication, and it should use only pseudonyms and synthetic or public puzzle content.

## Requirements

- Python 3.11 or newer
- Git
- A Gemini API key for AI questions and live AI evaluation
- Windows PowerShell commands are shown below

## Fresh local setup

From the project folder:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and replace the placeholder values:

```env
GEMINI_API_KEY=replace_with_your_key
GEMINI_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
GEMINI_MODEL=your_gemini_model_name
```

Use your real key only in the ignored `.env` file. Never commit or share it. The model name must be supported by your Gemini account.

## Run the Streamlit app

From the activated virtual environment:

```powershell
python -m streamlit run app.py
```

Open the URL printed by Streamlit, normally `http://localhost:8501`.

The app supports:

1. Creating or selecting a pseudonymous profile.
2. Creating a puzzle from a plaintext message and JSON symbol mapping.
3. Selecting a puzzle and viewing its encoded text and symbol frequencies.
4. Requesting a safe frequency hint.
5. Asking the AI Guide project-document questions and reviewing saved chat history.

The app creates `codebreaker.db` in the project folder if it does not exist. Set `CODEBREAKER_DB_PATH` to another writable path when needed:

```powershell
$env:CODEBREAKER_DB_PATH = "C:\path\to\codebreaker.db"
```

## Verify Gemini connectivity

With a real key and model in `.env`, run:

```powershell
python -c "from ai import check_gemini_connection; print(check_gemini_connection())"
```

Expected result:

```text
Codebreaker connection OK
```

To test the missing-key error without a real key, temporarily remove or blank `GEMINI_API_KEY`, then run:

```powershell
python -c "from ai import check_gemini_connection; check_gemini_connection()"
```

The command should report a clear missing-key configuration error without printing the key.

## Run the FastAPI service

In a second terminal with the virtual environment activated:

```powershell
python -m uvicorn api:app --reload
```

The service runs at `http://127.0.0.1:8000`. Interactive API documentation is available at `http://127.0.0.1:8000/docs`.

FastAPI uses the same `CODEBREAKER_DB_PATH` setting as Streamlit. It does not authenticate users.

## API examples

The examples below use PowerShell `Invoke-RestMethod`.

### Health

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/health"
```

Expected:

```text
status
------
ok
```

### Create a puzzle

First create a profile through the Streamlit app, then use its numeric profile ID. The example below assumes profile ID `1`.

```powershell
$body = @{
    owner_id = 1
    title = "Library challenge"
    solution_text = "MEET"
    symbol_map = @{
        "△" = "M"
        "○" = "E"
        "□" = "T"
    }
} | ConvertTo-Json

Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/puzzles" `
    -ContentType "application/json" -Body $body
```

The response contains the generated puzzle ID, title, encoded text, and timestamp. It does not contain the solution or mapping.

### Get a puzzle

Replace `1` with the generated puzzle ID:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/puzzles/1"
```

The response contains the title, encoded text, symbol frequencies, and timestamp. It never returns `solution_text` or `symbol_map_json`.

### Request a hint

```powershell
Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:8000/puzzles/1/hint" `
    -ContentType "application/json" -Body "{}"
```

The response contains a safe frequency/pattern hint, not the plaintext answer or complete mapping.

## Run tests

Run the complete standard-library test suite:

```powershell
python -m unittest discover -s tests -v
```

Live Gemini document-answer tests are skipped until `GEMINI_API_KEY` and `GEMINI_MODEL` are configured in `.env`. The hint-tool test uses a mocked model response and does not require a real key.

## Data and privacy limitations

- Use pseudonyms and synthetic/public puzzle content only.
- SQLite stores profiles, puzzles, solution text, mapping JSON, and chat messages locally.
- Normal puzzle list/detail responses and hint results omit solution and mapping fields.
- The app does not authenticate users or protect confidential data.
- Streamlit Community Cloud filesystem storage may not persist across redeployments or restarts. Do not promise permanent cloud SQLite history.
- AI requests require internet access. Local puzzle browsing and database operations remain available when AI is unavailable.

## Deploy Streamlit Community Cloud

1. Push the repository to GitHub.
2. Open Streamlit Community Cloud and create an app from the repository.
3. Set the main file to `app.py`.
4. Add `GEMINI_API_KEY`, `GEMINI_BASE_URL`, and `GEMINI_MODEL` in the deployment's secret settings. Do not paste real secrets into the repository.
5. Deploy and open the generated URL.
6. Verify profile selection, puzzle creation, solve view, AI question, and chat history.

The deployed SQLite file is local to the app filesystem and is not guaranteed to persist across redeployments or restarts. The FastAPI service is run locally for this workshop; Streamlit Community Cloud is used for the Streamlit app.

## Project files

- `app.py` - Streamlit interface and user interaction
- `backend.py` - shared validation, puzzle, hint, and chat operations
- `db.py` - SQLite connection, schema, and parameterized persistence
- `ai.py` - Gemini client, system prompt, local RAG, and hint agent
- `api.py` - FastAPI health and puzzle endpoints
- `docs/` - SRS, build prompts, puzzle rules, mapping guide, FAQ, and learning material
- `tests/` - standard-library and Streamlit/FastAPI checks
