# Unwall

Read `README.md` for the product and `BACKLOG.md` before proposing features.

- Python: `~/code/.venv`, `uv pip install`. Frontend: `cd web && npm run build`. Tests: `python -m pytest tests`.
- Public repo. Commits use the repo-local `consistent-eventuality` identity. Scan staged changes for secrets and personal details before pushing.
- **Never commit `data/`.** It holds jobs, research notes, experiments, and outreach lists. The research and outreach notes there are private, even when they support decisions recorded in `BACKLOG.md`. Don't copy experiment results or lead names into tracked files either. A local pre-commit hook blocks `data/` files; never bypass it with `git add -f` or `--no-verify`.
- Tests must never call paid engines. `tests/conftest.py` sets `UNWALL_BASELINE=0` and tests use fake engines.
- Real API experiments cost money and draw on shared OpenAI and Anthropic credits. Say how many calls before running them.
