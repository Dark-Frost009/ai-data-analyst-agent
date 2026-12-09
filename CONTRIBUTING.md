# Contributing

Thanks for taking an interest. Bug reports, ideas and pull requests are all
welcome.

## Reporting a bug or asking for a feature

Open an [issue](https://github.com/Dark-Frost009/ai-data-analyst-agent/issues/new/choose)
and pick the matching template. For security problems, follow
[SECURITY.md](SECURITY.md) instead of opening a public issue.

## Development setup

You need Python 3.11, 3.12 or 3.13 and, for analysis, a free
[Groq API key](https://console.groq.com/keys).

```bash
git clone https://github.com/Dark-Frost009/ai-data-analyst-agent.git
cd ai-data-analyst-agent
python -m venv .venv
source .venv/bin/activate            # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env                 # Windows: copy .env.example .env
python -m streamlit run app/main.py
```

Never commit `.env`, `.streamlit/secrets.toml` or real datasets. Use
synthetic data in tests and screenshots.

## Making a change

1. Create a branch from `main`.
2. Keep the change focused; one topic per pull request.
3. Add or update tests under `tests/`. Changes to SQL validation
   (`app/utils/security.py`) need tests for both the allowed and the rejected
   case.
4. Run the checks CI runs:

   ```bash
   pytest -q                            # includes the 70% coverage floor
   python scripts/check_dependencies.py # known-advisory check
   ```

5. Update `README.md`, `OPERATIONS.md` or `CHANGELOG.md` (under
   *Unreleased*) when behavior, configuration or deployment changes.
6. Open a pull request. CI must pass; `main` requires branches to be up to
   date before merging.

## Releases

Releases are cut by the maintainer; see the *Releases* section of the README.
