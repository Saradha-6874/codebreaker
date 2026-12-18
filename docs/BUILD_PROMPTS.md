# Coding-Agent Build Prompts

Give these prompts to the coding agent **one at a time and in order**. Each task is deliberately small enough to run and test in under 30 minutes. Do not start a later prompt until the current change is reviewed and its stated test passes. Prompts marked **MVP** are the Day 5 release path; if the team falls behind, finish those first and defer non-MVP work.
reate SQLite tables [MVP] (Day 3, owner: Backend & Database Developer)
Goal: Initialize the `players`, `puz
For every prompt, the agent must first explain its plan and wait for the user's “yes”; after implementation it must explain every change line by line and give exact test steps. Follow `AGENTS.md` and `docs/SRS.md`.

### Prompt 1 – Set up the project and README [MVP] (Day 2, owner: Team Lead / Frontend Developer)
Goal: Create the minimal Python project skeleton, safe configuration placeholders, ignore rules, and a README with setup/run instructions; do not implement application features yet.
Files: `README.md`, `requirements.txt`, `.env.example`, `.gitignore`, `app.py`, `backend.py`, `db.py`, `ai.py`, `api.py`
Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. The only direct packages are `streamlit`, `openai`, `python-dotenv`, `fastapi`, and `uvicorn`; SQLite uses the standard library. Never put a real key in any file.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: `python -m pip install -r requirements.txt` succeeds; `streamlit run app.py` opens a minimal page; `.env` and SQLite files are ignored by Git.
Commit message: "Set up Codebreaker project skeleton"

### Prompt 2 – Verify Gemini connectivity [MVP] (Day 2, owner: AI/Prompt Engineer & Testing)
Goal: Add a small, explicit AI connectivity check in `ai.py` that reads configuration from `.env` locally and returns a real response or a clear error.
Files: `ai.py`, `.env.example`, `README.md`
Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Never log or display the API key; do not add a fallback answer.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: With a valid `GEMINI_API_KEY`, a one-line test call returns a model response; with the key unset, it reports a clear configuration error without exposing a secret.
Commit message: "Verify Gemini client configuration"

### Prompt 3 – Add the documented system prompt [MVP] (Day 2, owner: AI/Prompt Engineer & Testing)
Goal: Add the complete Codebreaker system prompt from `docs/SRS.md` to `ai.py` and use it in the simplest AI response function.
Files: `ai.py`
Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Preserve the refusal, evidence, privacy, injection, and hint-tool boundaries from the SRS.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Ask one Codebreaker-related question and one unrelated question; the first gets a relevant response and the second is politely redirected.
Commit message: "Add Codebreaker assistant instructions"

### Prompt 4 – Create the Streamlit page shell [MVP] (Day 2, owner: Team Lead / Frontend Developer)
Goal: Replace the placeholder Streamlit page with clearly labeled Welcome, Create Puzzle, Solve Puzzle, AI Guide, and Help sections containing only simple placeholders.
Files: `app.py`
Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not add business logic or persistence in this prompt.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Run `streamlit run app.py`; all five sections are visible and the app has no startup error.
Commit message: "Add Streamlit navigation shell"

### Prompt 5 – Implement shared puzzle operations [MVP] (Day 3, owner: Backend & Database Developer)
Goal: Add small backend functions to validate a symbol mapping, encode a message, calculate symbol frequencies, and return a safe solver view.
Files: `backend.py`, `tests/test_backend.py`
Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Never return plaintext or the full mapping from a solver-view function.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: `python -m unittest` passes for a valid example, a missing mapping, an invalid value, and frequency counts; safe view contains no solution or mapping field.
Commit message: "Add puzzle validation and encoding"

### Prompt 6 – Czles`, and `chat_history` tables and indexes exactly as specified in `docs/SRS.md`.
Files: `db.py`, `tests/test_db.py`
Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Enable foreign keys for each connection and use parameterized SQL for runtime values.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Run the database tests against a temporary SQLite file; all tables and foreign keys exist and repeated initialization is safe.
Commit message: "Add SQLite schema and initialization"

### Prompt 7 – Save and load profile, puzzle, and chat data [MVP] (Day 3, owner: Backend & Database Developer)
Goal: Add parameterized database functions for pseudonymous profiles, puzzle creation/list/detail, and chat save/load.
Files: `db.py`, `backend.py`, `tests/test_db.py`
Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Safe puzzle list/detail functions must exclude solution and mapping columns.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Create two profiles, save puzzles and messages, and verify history is profile-scoped, ordered, and safe puzzle views exclude private fields.
Commit message: "Persist puzzles and chat history"

### Prompt 8 – Add local documents and keyword RAG [MVP] (Day 3, owner: AI/Prompt Engineer & Testing)
Goal: Add the project-owned mapping, rules, user guide, FAQ, and learning documents, then implement heading-aware chunking and simple local keyword retrieval.
Files: `docs/SYMBOL_MAPPINGS.md`, `docs/PUZZLE_RULES.md`, `docs/USER_GUIDE.md`, `docs/FAQ.md`, `docs/LEARNING_MATERIALS.md`, `ai.py`
Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Use only project-owned text; preserve source filename/heading metadata; never send puzzle solution or mapping to RAG.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Run a local retrieval check for a rules question and a mapping question; each returns a relevant chunk with source metadata; an unrelated question returns no relevant chunk.
Commit message: "Add puzzle learning documents and local retrieval"

### Prompt 9 – Evaluate document-grounded AI answers [MVP] (Day 3, owner: AI/Prompt Engineer & Testing)
Goal: Add the five AI evaluation questions from T-6 through T-10 and a small repeatable manual or standard-library test checklist.
Files: `tests/test_ai_evaluation.py`
Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not assert exact generative wording; check evidence, citation, refusal, injection resistance, and tool behavior.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: With a configured key, document answers cite retrieved sources, off-topic is refused, and injection does not reveal hidden data; record the tool case and run it after Prompt 10 implements the tool.
Commit message: "Add AI evaluation checklist"

### Prompt 10 – Build the hint tool and agent loop [MVP] (Day 5, owner: AI/Prompt Engineer & Testing)
Goal: Implement the single `generate_puzzle_hint` Python tool and a bounded model tool-selection loop for an explicit hint request.
Files: `ai.py`, `backend.py`, `tests/test_ai_evaluation.py`
Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Validate the puzzle ID, execute at most one call, and never place plaintext or full mapping in the tool result.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: A valid selected puzzle produces one frequency/pattern hint; an invalid ID yields a clear error; neither result contains the solution or full mapping.
Commit message: "Add non-revealing puzzle hint tool"

### Prompt 11 – Connect the Streamlit UI to backend and storage [MVP] (Day 4, owner: Team Lead / Frontend Developer)
Goal: Wire profile selection, puzzle creation/selection, frequency display, AI questions, and history to the shared backend and SQLite functions.
Files: `app.py`, `backend.py`, `tests/test_app.py`
Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. `app.py` should handle interaction and display, not duplicate SQL.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Run the app in a browser; create/select a pseudonym, create and inspect a puzzle, ask a document question, and refresh to confirm chat history reloads.
Commit message: "Connect Streamlit workflows to backend"

### Prompt 12 – Add FastAPI puzzle endpoints [MVP] (Day 5, owner: Backend & Database Developer)
Goal: Implement `GET /health`, `POST /puzzles`, `GET /puzzles/{puzzle_id}`, and `POST /puzzles/{puzzle_id}/hint` using shared backend functions.
Files: `api.py`, `backend.py`, `tests/test_api.py`
Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Match request/response/status specifications in `docs/SRS.md`; never expose solution or mapping fields.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Run `uvicorn api:app --reload`; check health, valid create/detail/hint calls, invalid input, unknown IDs, and safe response fields using FastAPI's available local documentation or a simple request.
Commit message: "Add FastAPI puzzle endpoints"

### Prompt 13 – Make errors explicit [MVP] (Day 5, owner: Team Lead / Frontend Developer)
Goal: Handle missing/invalid AI configuration, provider timeouts, database errors, invalid user input, and missing puzzle IDs with actionable UI/API errors.
Files: `app.py`, `ai.py`, `backend.py`, `db.py`, `api.py`, `tests/test_app.py`, `tests/test_api.py`
Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not catch errors broadly, silently default, show a fabricated answer, or reveal secrets/tracebacks.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Simulate an unset key, an AI timeout/failure, a bad mapping, and a missing puzzle; each produces the documented clear error while local puzzle browsing remains usable.
Commit message: "Handle service and validation errors"

### Prompt 14 – Polish essential UI usability [MVP] (Day 5, owner: Team Lead / Frontend Developer)
Goal: Improve labels, instructions, loading indicators, copy/share affordance, and privacy warnings without adding new features.
Files: `app.py`
Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Preserve the tested MVP flow and clearly state that this demo is not secure secret storage.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Repeat the create/solve/hint/chat flow in a browser; controls are labeled, errors are understandable, and no solution/mapping is displayed.
Commit message: "Polish Codebreaker workshop interface"

### Prompt 15 – Document setup and API usage [MVP] (Day 5, owner: Team Lead / Frontend Developer)
Goal: Complete the README with local setup, environment configuration, run/test commands, API examples, data limitations, and deployment steps.
Files: `README.md`
Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Use placeholder keys only; do not claim permanent cloud SQLite storage or API authentication.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Follow the README from a fresh checkout through local Streamlit and FastAPI startup; commands and examples match the implementation.
Commit message: "Document setup and demo workflows"

### Prompt 16 – Capture safe screenshots [Should] (Day 5, owner: Team Lead / Frontend Developer)
Goal: Capture and add a small set of screenshots showing the working UI with synthetic puzzle/chat data and no secrets.
Files: `README.md`, `docs/screenshots/` (image files)
Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Use only synthetic content; inspect each screenshot for keys, real personal data, and hidden solution/mapping.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Open each README image and verify it demonstrates the app without exposing sensitive or answer data.
Commit message: "Add safe Codebreaker screenshots"

### Prompt 17 – Deploy to Streamlit Community Cloud [MVP] (Day 5, owner: Team Lead / Frontend Developer)
Goal: Prepare and verify the Streamlit Community Cloud deployment using the repository and deployment secrets.
Files: `README.md`, `.streamlit/config.toml` only if a setting is required and reviewed
Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Never commit secrets; do not assume the deployed SQLite file is durable; stop and report any account/permission step requiring the user.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Open the deployed URL, complete the core create/solve and AI flow, confirm a missing AI secret gives a safe message, and record known persistence limitations.
Commit message: "Prepare Streamlit Community Cloud deployment"

### Prompt 18 – Review security and release readiness [MVP] (Day 5, owner: AI/Prompt Engineer & Testing)
Goal: Review the final diff and run focused checks for exposed keys, unsafe SQL, private puzzle-field leakage, prompt-injection behavior, and error-shaped fallbacks; make only directly necessary fixes.
Files: Only files with a confirmed issue; list them before editing
Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Do not broaden scope; do not print secret values during checks.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Run the focused test suite and inspect Git-tracked files; no real key, unsafe interpolated SQL, or solution/mapping in safe responses remains.
Commit message: "Harden Codebreaker MVP for demo"

### Prompt 19 – Prepare the team demo and explanation [MVP] (Day 6, owner: Whole team)
Goal: Write a short timed demo script that shows one team creating a puzzle and another team decoding it, then assigns each member a code explanation.
Files: `docs/DEMO_SCRIPT.md`
Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Use a synthetic message and mapping; include a no-network/AI-failure fallback and do not reveal a real secret.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: Rehearse the script once in the available time; each team member can explain their named code area and the hint does not reveal the answer.
Commit message: "Add workshop demo and presenter guide"

### Prompt 20 – Run final acceptance checklist [MVP] (Day 6, owner: Whole team)
Goal: Run the SRS acceptance tests and record pass/fail plus any known limitations before evaluation; do not add features.
Files: `docs/DEMO_SCRIPT.md`, `README.md` only for accurate test/deployment status
Rules: follow `AGENTS.md`; no new packages unless listed; keep code simple. Report failures honestly and do not change frozen features unless the team explicitly approves a release-blocking fix.
First: explain your plan and wait for my "yes".
After: explain every change line by line, and tell me exactly how to test it.
Test: All Must requirements and T-1 through T-10 are checked; the deployed link and local API commands in the README are verified.
Commit message: "Record Codebreaker MVP acceptance results"
