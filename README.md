<<<<<<< HEAD
# Playwright Python Test Framework

Quick scaffold for running Playwright tests with Python (sync API) using pytest.

Setup

1. Create and activate a virtual environment (Windows example):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies and browsers:

```powershell
pip install -r requirements.txt
playwright install

Configuration

Create a `.env` file at the project root (or export env vars) with QA values. Example in `.env.example`.

Example `.env` contents:

```
QA_URL=https://qa-smartpal.cybage.com
QA_USER=rsingh
QA_PASSWORD=ArgoPilot@2026
```

You can also configure a production URL and choose which environment to run against using the `--env` pytest option.

Add to `.env`:

```
PROD_URL=https://smartpal.cybage.com
```

Run tests against production:

```powershell
pytest --env=prod
```
```

Run tests

- Run default tests (Chromium):

```powershell
pytest
```

- Run tests with another browser:

```powershell
pytest --browser=firefox
```

Structure

- `tests/` – test files
- `pages/` – page objects (page object pattern)
- `conftest.py` – pytest fixtures (Playwright setup)
=======
# Cybage-Smartpal-QA
QA Repository to perform automation
>>>>>>> 14f4097d3520f1a192a067dbaeab0c455704028c
