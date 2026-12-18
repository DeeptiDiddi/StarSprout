# StarSprout – AI Quest Composer for Indie RPGs

> **Repository Description:** StarSprout – A fantasy RPG quest generation application built with Python, FastAPI, and a responsive web interface.

---

## 1. Introduction

**StarSprout** is a lightweight, full-stack quest composition tool built for indie RPG narrative designers and game masters. Using a theme and a difficulty rating (`1` to `5`), it generates structured, playable quests complete with titles, story hooks, primary objectives, difficulty-scaled challenges, and rewards—served through a FastAPI REST API and a dark-fantasy responsive web interface.

Built as a technical assignment for an **AI/ML Fresher** position at **AidenAI**.

---

## 2. Project Overview

Indie RPG teams frequently need fresh side quests, bounty contracts, and regional hooks without setting up complex databases, external API keys, or heavy AI pipelines. StarSprout provides a fast, zero-dependency-bloat solution that combines strict Pydantic input validation, a modular Python procedural quest engine, an in-memory recent history tracker, and a clean web UI connected directly to the backend.

---

## 3. Problem Statement

Game writers and indie RPG designers often spend repetitive effort drafting quest skeletons across common world archetypes while keeping challenge count, narrative stakes, and rewards balanced to player level. StarSprout solves this by automating structured quest generation across six core genres and five difficulty tiers, while maintaining immediate access to the five most recently generated quests for side-by-side review.

---

## 4. Key Features

- **Six Predefined RPG Themes**: `Forest`, `Heist`, `Dungeon`, `Mystery`, `Dragon`, and `Space`.
- **Five Difficulty Tiers (`1`–`5`)**: `Novice`, `Apprentice`, `Veteran`, `Heroic`, and `Mythic` with progressive complexity scaling.
- **Procedural Story Composition**: Combines curated setting, quest-giver, threat, objective, challenge, twist, and reward pools with consecutive title repeat avoidance.
- **Strict Input Validation & Error Handling**: Rejects empty/whitespace themes, unsupported themes, out-of-range difficulties, missing fields, malformed JSON, and invalid data types with clear `422` JSON responses.
- **Recent Quest History**: Retains the latest 5 generated quests in an in-memory Python list, returned newest first.
- **Responsive Dark-Fantasy Web UI**: Built with semantic HTML, CSS, and vanilla JavaScript `fetch` calls—featuring live API health status, loading states, duplicate-submit protection, and clickable history inspection.
- **Interactive API Docs**: Automatic Swagger UI (`/docs`) and ReDoc (`/redoc`) powered by FastAPI.
- **Automated Test Suite**: 40 Pytest tests using FastAPI `TestClient` with isolated storage per test.

---

## 5. Technology Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Backend Framework** | Python 3.10, FastAPI | REST API routing, dependency injection, OpenAPI docs |
| **Validation & Schemas** | Pydantic v2 | Strict request/response validation and serialization |
| **ASGI Server** | Uvicorn | Local and development server |
| **Quest Engine** | Python (`dataclasses`, `random`, `uuid`) | Procedural template-based narrative generation |
| **Storage** | In-memory Python `list` | Lightweight storage for the latest 5 quests |
| **Frontend** | HTML5, Jinja2Templates, CSS3, Vanilla JS | Responsive dark-fantasy UI connected via `fetch` |
| **Testing** | Pytest, HTTPX (`TestClient`) | Automated endpoint, validation, and history tests |

---

## 6. Application Architecture

StarSprout follows a clean separation of concerns across four backend modules plus templates and static assets:

```text
Browser UI (templates/index.html + static/style.css + static/script.js)
        │
        │  HTTP JSON (fetch: GET /health, POST /generate-quest, GET /quests)
        ▼
FastAPI App & Exception Handlers (app/main.py)
        │
        ├──► API Routes & Dependencies (app/routes.py)
        │         ├──► Input/Output Schemas (app/schemas.py)
        │         ├──► Procedural Quest Engine (app/generator.py)
        │         └──► In-Memory History Store (app/storage.py)
```

- **`app/main.py`**: Initializes FastAPI, mounts `/static`, serves `GET /` via `Jinja2Templates`, configures Swagger UI (`/docs`), and normalizes `RequestValidationError`, `ValueError`, and unhandled exceptions into `ErrorResponse` JSON.
- **`app/routes.py`**: Defines `/generate-quest`, `/quests`, and `/health` using `APIRouter` and FastAPI `Depends` providers for the generator and storage.
- **`app/schemas.py`**: Defines `QuestRequest`, `Quest`, `QuestHistoryResponse`, `HealthResponse`, and `ErrorResponse` along with `SUPPORTED_THEMES`.
- **`app/generator.py`**: Independent of FastAPI; encapsulates `DIFFICULTY_PROFILES`, `THEME_CONTENT`, and `QuestGenerator`.
- **`app/storage.py`**: Implements `QuestStorage` backed by a bounded Python `list` (`DEFAULT_MAX_HISTORY = 5`).

---

## 7. Project Folder Structure

```text
StarSprout/
├── app/
│   ├── __init__.py        # Package version metadata
│   ├── main.py            # FastAPI app factory, template route, exception handlers
│   ├── routes.py          # REST API endpoints (/generate-quest, /quests, /health)
│   ├── generator.py       # Procedural quest generation engine
│   ├── schemas.py         # Pydantic models and input validation rules
│   └── storage.py         # In-memory Python list storage (latest 5 quests)
├── templates/
│   └── index.html         # Main responsive web interface
├── static/
│   ├── style.css          # Dark-fantasy responsive styling
│   └── script.js          # Fetch integration, loading/error states, history UI
├── tests/
│   ├── __init__.py        # Test package marker
│   └── test_quests.py     # 40 Pytest + TestClient automated tests
├── requirements.txt       # Project dependencies
├── README.md              # Project documentation
└── .gitignore             # Ignored caches, virtualenvs, and editor artifacts
```

---

## 8. Installation Instructions

1. **Clone the repository** (or open the project directory):
   ```bash
   git clone <your-repo-url>
   cd StarSprout
   ```
2. **Verify Python 3.10+ is installed**:
   ```bash
   python --version
   ```

---

## 9. Environment Setup

Create and activate a virtual environment, then install dependencies from `requirements.txt`:

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

No `.env` file or external API keys are required.

---

## 10. Application Execution Commands

Start the FastAPI development server with Uvicorn from the project root:

```bash
uvicorn app.main:app --reload
```

Or specify host and port explicitly:

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

---

## 11. Frontend Access Instructions

Once the server is running:

- **Web Application (UI):** Open `http://127.0.0.1:8000/` in your browser.
- **Swagger UI (Interactive API Docs):** Open `http://127.0.0.1:8000/docs`.
- **ReDoc Documentation:** Open `http://127.0.0.1:8000/redoc`.

---

## 12. API Documentation

| Method | Endpoint | Description | Success Code |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | Renders the StarSprout HTML web interface | `200 OK` |
| `POST` | `/generate-quest` | Validates input, generates a quest, and stores it | `200 OK` |
| `GET` | `/quests` | Returns up to the 5 newest generated quests | `200 OK` |
| `GET` | `/health` | Returns service health and current stored quest count | `200 OK` |
| `GET` | `/docs` | Interactive Swagger UI | `200 OK` |

---

## 13. Sample API Requests and Responses

### Generate a Quest — `POST /generate-quest`

**Request:**
```bash
curl -X POST "http://127.0.0.1:8000/generate-quest" \
  -H "Content-Type: application/json" \
  -d '{"theme": "Heist", "difficulty": 5}'
```

**Sample `200 OK` Response:**
```json
{
  "id": "a4c2861d14d8",
  "title": "Velvet Ledger of Goldleaf",
  "theme": "Heist",
  "difficulty": 5,
  "difficulty_label": "Mythic",
  "description": "An undercover city auditor seeks capable adventurers to venture into Highglass Manor during the solstice gala. Recent reports warn of patrolling automaton sentries with heat-seeking lenses, leaving the region on edge. Cataclysmic Twist: One of the hired lookouts is secretly on the magistrate's payroll.",
  "objective": "Liberate the confiscated Starlight Sapphire before a realm-wide catastrophe unfolds.",
  "challenges": [
    "Escape across slick slate rooftops while searchlights sweep below.",
    "Bypass pressure-sensitive marble tiles across the gallery hall.",
    "Forge convincing gala invitations and pass the gatekeeper's scrutiny."
  ],
  "reward": "1185 Gold Coins, Syndicate Safe-House Pass, and Regional Renown",
  "created_at": "2026-12-18T12:55:26.202395Z"
}
```

### Validation Error Example — `POST /generate-quest`

**Request:**
```bash
curl -X POST "http://127.0.0.1:8000/generate-quest" \
  -H "Content-Type: application/json" \
  -d '{"theme": "Pirate", "difficulty": 3}'
```

**Sample `422 Unprocessable Entity` Response:**
```json
{
  "detail": "Unsupported theme 'Pirate'. Please choose one of: Forest, Heist, Dungeon, Mystery, Dragon, Space.",
  "errors": [
    "Unsupported theme 'Pirate'. Please choose one of: Forest, Heist, Dungeon, Mystery, Dragon, Space."
  ]
}
```

### Recent Quest History — `GET /quests`

**Sample `200 OK` Response:**
```json
{
  "count": 1,
  "quests": [
    {
      "id": "a4c2861d14d8",
      "title": "Velvet Ledger of Goldleaf",
      "theme": "Heist",
      "difficulty": 5,
      "difficulty_label": "Mythic",
      "description": "...",
      "objective": "...",
      "challenges": ["..."],
      "reward": "...",
      "created_at": "2026-12-18T12:55:26.202395Z"
    }
  ]
}
```

### Health Check — `GET /health`

**Sample `200 OK` Response:**
```json
{
  "status": "healthy",
  "app": "StarSprout",
  "version": "1.0.0",
  "stored_quests": 1
}
```

---

## 14. Input Validation Details

Input validation is enforced in `QuestRequest` ([app/schemas.py](app/schemas.py)) and formatted by `validation_exception_handler` ([app/main.py](app/main.py)):

- **`theme`**:
  - Must be a `str` (rejects numbers, lists, booleans, `null`).
  - Trims leading/trailing whitespace; empty or whitespace-only strings are rejected.
  - Matched case-insensitively against `Forest`, `Heist`, `Dungeon`, `Mystery`, `Dragon`, `Space`, and normalized to canonical Title Case.
- **`difficulty`**:
  - Must strictly be an `int` (rejects `bool` such as `True`/`False`, floats, strings like `"3"`, and `null`).
  - Must satisfy `1 <= difficulty <= 5`.
- **Payload structure**:
  - `extra="forbid"` rejects unexpected extra keys.
  - Missing fields, non-object JSON (e.g., arrays), empty request bodies, and malformed JSON return clear `422` `ErrorResponse` payloads without crashing.

---

## 15. Quest Generation Approach

StarSprout uses **deterministic-structure procedural narrative generation** (template composition with randomized selection—not an external LLM or neural model).

Each theme in `THEME_CONTENT` provides curated tuples for:
- Title components (`title_adjectives`, `title_nouns`, `title_epithets`)
- World locations, quest givers, threats, objectives, challenges, narrative twists, and bonus items

`QuestGenerator` samples from these pools using `random.Random` and tracks the last generated title per `(theme, difficulty)` key to avoid repeating identical consecutive titles.

---

## 16. Difficulty-Level Explanation

Difficulty (`1`–`5`) directly controls encounter complexity, narrative stakes, and rewards via `DIFFICULTY_PROFILES`:

| Level | Label | Challenges | Narrative Twist | Objective Stakes | Reward Tier |
| :---: | :--- | :---: | :---: | :--- | :--- |
| **1** | Novice | 1 | No | Standard objective | 40–90 Gold + Local Provisions |
| **2** | Apprentice | 2 | No | Time pressure (`before nightfall`) | 110–200 Gold + Bonus Item |
| **3** | Veteran | 2 | Yes (`Complication`) | Minimal casualties constraint | 240–400 Gold + Bonus Item |
| **4** | Heroic | 3 | Yes (`Escalation`) | Seal threat at its source | 480–750 Gold + Bonus Item + Renown |
| **5** | Mythic | 3 | Yes (`Cataclysmic Twist`) | Prevent realm-wide catastrophe | 900–1500 Gold + Bonus Item + Renown |

---

## 17. In-Memory Storage Explanation

`QuestStorage` ([app/storage.py](app/storage.py)) stores generated `Quest` objects in an in-memory Python `list` (`self._quests`). When a new quest is added:
1. The quest is appended to `self._quests`.
2. If the list exceeds `max_history` (`5`), only the newest 5 items are retained.
3. `get_recent_quests()` returns `list(reversed(self._quests))` so the newest quest always appears first.

---

## 18. Automated Testing Instructions

Run the complete Pytest suite (40 tests covering generation, all themes, difficulties 1–5, validation boundaries/types, history cap/ordering, health, Swagger UI, and frontend serving):

```bash
pytest -v
```

Optional linter check (if `flake8` is installed):

```bash
flake8 --max-line-length=110 app tests
```

---

## 19. Design Decisions and Trade-Offs

- **Procedural Template Engine vs. External LLM API**: Chosen to guarantee fast, offline, deterministic-schema execution with zero API key setup or paid usage costs, trading open-ended LLM prose for reliable structure and explainability.
- **In-Memory List vs. Database**: Matches the assignment's lightweight scope (`latest 5 quests`) with zero external setup, trading cross-restart persistence for simplicity.
- **Strict Type Validation (`mode="before"`)**: Rejects `"3"` or `True` for `difficulty` instead of silently coercing them, ensuring API clients adhere strictly to JSON types.
- **Server-Rendered Entry Template + Vanilla JS**: Keeps the frontend bundled inside FastAPI with no Node build pipeline required.

---

## 20. Known Limitations

- **No Persistence Across Restarts**: Stored quest history lives in RAM and resets when Uvicorn restarts.
- **Finite Template Combinatorics**: While thousands of title/element combinations exist per theme, repeated generation over long sessions will eventually reuse individual phrases.
- **No Export / Editing Flow**: Generated quests are displayed and browsable in history, but exporting to Markdown/JSON files or editing quest text in-place is not included in this version.

---

## 21. AI Usage Disclosure

In accordance with transparent engineering practices:

- **AI Tools Used**: **Google Antigravity** (and **ChatGPT** if used during initial assignment brainstorming) assisted with phased project planning, boilerplate scaffolding, procedural content drafting, CSS/UI layout refinement, debugging, and documentation drafting.
- **What Was Reviewed, Tested, and Verified**:
  - Every Python module (`app/main.py`, `app/routes.py`, `app/schemas.py`, `app/generator.py`, `app/storage.py`), frontend asset (`templates/index.html`, `static/style.css`, `static/script.js`), and test (`tests/test_quests.py`) was inspected and validated.
  - Caught and fixed issues during verification—including a JavaScript comment syntax bug in `static/script.js`, edge-case 422 error formatting for missing/non-object JSON bodies in `app/main.py`, `AbortController` request timeouts in `static/script.js`, and `flake8` style issues in `app/generator.py` and `app/storage.py`.
  - Executed `pytest -v` (40/40 passing), `flake8`, `node --check`, and live Uvicorn HTTP/DOM verification scripts.
- **Note on AI Integration**: StarSprout itself does **not** call an external LLM or machine learning inference model at runtime; quest generation is purely Python procedural composition.
