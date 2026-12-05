# MUST Academic Advising System (AI 303 course project)

Rule-based advising expert system in **SWI-Prolog** and **Python + Streamlit** for the AI, CS and IS programs.
Course structure comes from the MUST curriculum charts. It is a student project, not an official university service; open items are listed in `docs/extraction_report.md`.

## Install and run
Python 3.10+. For Prolog: SWI-Prolog (tick "Add to PATH" on Windows).

    pip install -r requirements.txt
    set ADVISOR_ADMIN_PASSWORD=choose-a-long-password        (Windows cmd)
    $env:ADVISOR_ADMIN_PASSWORD="choose-a-long-password"     (PowerShell)
    export ADVISOR_ADMIN_PASSWORD=choose-a-long-password     (Linux/macOS)
    streamlit run app.py

## First use
1. **Administrator** tab: username `admin` and your password.
2. **Student Accounts**: enter an 8-digit University ID; copy the activation code; sign out.
3. **Activate account**: `ID@must.edu.eg`, the code, a new application password (never the university password).
4. Complete **Student Profile**.

Streamlit Cloud: put the admin password in Settings > Secrets (see `.streamlit/secrets.toml.example`); keep `packages.txt` so Prolog is installed. Cloud storage is not persistent. See `docs/authentication.md`.

## Prolog (independent)
    swipl prolog/main.pl
    ?- report('90000002','Fall').
    ?- explain('90000002','AI.466').
    ?- eligible('90000002', C).
    ?- halt.
`9000000x` are invented test records. Tests: `swipl -g run_tests -t halt prolog/test_queries.pl`

## Tests and tools
    python -m pytest -q
    python scripts/compare.py              # Prolog vs Python table
    python scripts/export_prolog.py        # after editing data by hand
    python scripts/extraction_report.py

## Layout
`data/` shared knowledge base · `prolog/` · `src/` · `app.py` · `docs/` · `reports/` · `tests/`
