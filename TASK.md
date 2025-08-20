# Task: Phase 1 - Social Media Management Tool

## Background
We are building a productivity tool for a social media management agency.  
The tool should allow creating client profiles, generating post ideas + captions (AI-powered), suggesting hashtags, and exporting everything to Google Sheets for collaboration.

## Scope (Phase 1)
- **Client Management**
  - Dropdowns for `Name`, `Industry`, `Target Audience`.
  - Support “➕ Add new…” flow for each field. Newly added values should persist in DB and be reusable in the future.
  - Save/update clients in SQLite database.
- **Content Generation**
  - For a selected client and a campaign theme, generate N (default 8) **post ideas** and **captions** in the chosen brand voice.
  - Store AI prompts as Jinja2 templates in `core/prompts/`.
- **Hashtag Generator**
  - For each generated caption, generate hashtags grouped into:
    - `broad` (5–8)  
    - `niche` (8–12)  
    - `trending` (5–8)  
  - Return as JSON.
- **Export**
  - Export ideas, captions, and hashtags to Google Sheets.
  - Each client gets a new sheet tab named `{{client_name}}_{{YYYY_MM}}`.
  - Columns: `Date | Idea | Caption | Hashtags (broad) | Hashtags (niche) | Hashtags (trending) | Status`.

## Tech Choices (fixed)
- **Language:** Python 3.11
- **UI:** Streamlit
- **DB:** SQLite + SQLModel
- **AI:** OpenAI API (`openai>=1.50.0`) with **Responses API**  
  - Model: `gpt-4.1-mini`
- **Prompt templates:** Jinja2
- **Export:** Google Sheets API (`gspread`)
- **Config:** `.env` + `pydantic-settings`
- **Tests:** pytest
- **Lint/format:** ruff + black

## Acceptance Criteria
- [ ] `pages/01_Clients.py` has dropdowns for Name, Industry, and Target Audience, with an **“Add new…”** option that persists values in DB.
- [ ] Client creation and update works and persists to `data/app.db`.
- [ ] `core/models.py` defines normalized tables: `ClientProfile`, `Industry`, `Audience`.
- [ ] `pages/02_Ideas_Captions.py`:
  - Lets user select a client and campaign theme.
  - Generates 5–10 JSON-valid ideas + captions using `core/prompts/captions.j2`.
- [ ] `pages/02_Ideas_Captions.py` can generate hashtags per caption using `core/prompts/hashtags.j2`, returned as structured JSON.
- [ ] `pages/03_Export.py` exports ideas/captions/hashtags to Google Sheets with required columns.
- [ ] `.env.example` includes:
  - `OPENAI_API_KEY`
  - `GOOGLE_SERVICE_ACCOUNT_JSON_B64`
- [ ] `requirements.txt` lists all deps (Streamlit, OpenAI, SQLModel, gspread, etc.).
- [ ] `pytest` includes at least:
  - DB CRUD test (client round-trip).
  - Prompt JSON test (mock OpenAI).
  - Export test (mock Google Sheets).
- [ ] `README.md` documents:
  - Setup: venv + install deps
  - Env vars
  - Running locally (`streamlit run app.py`)
  - Example usage

## Constraints
- Do not hardcode secrets.
- All new values for dropdowns must persist in DB.
- Prompts must be external Jinja2 templates, not inline strings.
- Keep each plan cycle ≤8 steps. Request approval before running commands.

## Deliverables
- Working app runnable with `streamlit run app.py`.
- Updated `README.md`, `.env.example`, `requirements.txt`.
- `pages/01_Clients.py`, `pages/02_Ideas_Captions.py`, `pages/03_Export.py`.
- SQLModel models for client/taxonomies in `core/models.py`.
- Prompt templates in `core/prompts/`.
- Minimal test suite in `tests/`.

