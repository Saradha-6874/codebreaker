# Coding-Agent Rules

These rules apply to every coding-agent change in this repository.

1. Keep code simple, readable, and small enough for a III-year CSE student to explain line by line.
2. Use plain-English comments only when a comment is needed to explain non-obvious behavior. Do not add comments that merely repeat the code.
3. Never put API keys, passwords, tokens, or other secrets in source, tests, screenshots, or documentation. Read local secrets from `.env`; use deployment secrets in Streamlit Community Cloud. Commit only placeholder values in `.env.example`.
4. Use only the fixed technology and approved direct packages listed in `docs/SRS.md`. Ask the user before adding a package, changing the stack, or introducing a service.
5. Change only the files named in the current build prompt. If another file must change, stop and explain why, then wait for approval.
6. Before editing, read the relevant existing files and preserve unrelated work. Do not overwrite or revert changes that are not part of the task.
7. Use parameterized SQL for every runtime value. Never interpolate user input into SQL.
8. Validate user and tool inputs. Surface errors clearly; do not silently ignore failures, fabricate successful results, or show raw tracebacks/secrets to users.
9. Never expose a puzzle's stored solution or full symbol mapping in solver views, normal API responses, AI context, or hint output.
10. Use synthetic/public data only. The project is a classroom demo, not secure secret storage or authenticated messaging.
11. Follow `docs/SRS.md` for behavior and `docs/BUILD_PROMPTS.md` for task order. Do not implement future prompts early.
12. Before finishing, run the smallest relevant test or check, report the exact command and outcome, and explain every changed line in plain English.
13. For every prompt, first explain the proposed plan and wait for the user's explicit “yes” before editing. Afterward, give exact steps to test the change.
