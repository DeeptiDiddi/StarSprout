"""Automated Pytest suite for the StarSprout API and web interface."""

import pytest
from fastapi.testclient import TestClient

from app import __version__
from app.main import app
from app.schemas import SUPPORTED_THEMES
from app.storage import quest_storage


@pytest.fixture(autouse=True)
def reset_storage() -> None:
    """Ensure in-memory quest storage is empty before and after every test."""
    quest_storage.clear()
    yield
    quest_storage.clear()


@pytest.fixture()
def client() -> TestClient:
    """Provide a FastAPI TestClient instance for endpoint testing."""
    return TestClient(app)


# ---------------------------------------------------------------------------
# Quest Generation Tests
# ---------------------------------------------------------------------------


def test_generate_quest_success(client: TestClient) -> None:
    """POST /generate-quest returns a complete, structured quest payload."""
    response = client.post(
        "/generate-quest",
        json={"theme": "Forest", "difficulty": 3},
    )

    assert response.status_code == 200
    data = response.json()

    expected_fields = {
        "id",
        "title",
        "theme",
        "difficulty",
        "difficulty_label",
        "description",
        "objective",
        "challenges",
        "reward",
        "created_at",
    }
    assert expected_fields.issubset(data.keys())
    assert isinstance(data["id"], str) and len(data["id"]) > 0
    assert isinstance(data["title"], str) and len(data["title"]) > 0
    assert data["theme"] == "Forest"
    assert data["difficulty"] == 3
    assert data["difficulty_label"] == "Veteran"
    assert isinstance(data["description"], str) and len(data["description"]) > 0
    assert isinstance(data["objective"], str) and len(data["objective"]) > 0
    assert isinstance(data["challenges"], list) and len(data["challenges"]) >= 1
    assert isinstance(data["reward"], str) and len(data["reward"]) > 0


@pytest.mark.parametrize("theme", SUPPORTED_THEMES)
def test_generate_quest_all_supported_themes(client: TestClient, theme: str) -> None:
    """All six predefined themes are accepted and reflected in the quest output."""
    response = client.post(
        "/generate-quest",
        json={"theme": theme, "difficulty": 2},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["theme"] == theme
    assert data["difficulty"] == 2
    assert data["title"]


def test_generate_quest_normalizes_theme_whitespace_and_case(client: TestClient) -> None:
    """Leading/trailing whitespace and lowercase theme names normalize cleanly."""
    response = client.post(
        "/generate-quest",
        json={"theme": "  forest  ", "difficulty": 1},
    )

    assert response.status_code == 200
    assert response.json()["theme"] == "Forest"


@pytest.mark.parametrize("difficulty", [1, 2, 3, 4, 5])
def test_generate_quest_all_difficulty_levels(
    client: TestClient, difficulty: int
) -> None:
    """Difficulty levels 1 through 5 succeed and scale quest complexity."""
    response = client.post(
        "/generate-quest",
        json={"theme": "Dragon", "difficulty": difficulty},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["difficulty"] == difficulty
    assert data["difficulty_label"]

    if difficulty == 1:
        assert len(data["challenges"]) == 1
    elif difficulty in (2, 3):
        assert len(data["challenges"]) == 2
    else:
        assert len(data["challenges"]) == 3


def test_consecutive_generations_produce_varied_quests(client: TestClient) -> None:
    """Back-to-back requests with identical inputs produce distinct quests."""
    quests = []
    for _ in range(4):
        resp = client.post(
            "/generate-quest",
            json={"theme": "Heist", "difficulty": 4},
        )
        assert resp.status_code == 200
        quests.append(resp.json())

    ids = [q["id"] for q in quests]
    assert len(set(ids)) == len(quests)

    for prev, curr in zip(quests, quests[1:]):
        assert prev["title"] != curr["title"]


# ---------------------------------------------------------------------------
# Input Validation & Error Handling Tests
# ---------------------------------------------------------------------------


def test_invalid_theme_rejected(client: TestClient) -> None:
    """Unsupported theme names return HTTP 422 with a clear error message."""
    response = client.post(
        "/generate-quest",
        json={"theme": "Steampunk", "difficulty": 3},
    )

    assert response.status_code == 422
    body = response.json()
    assert "Unsupported theme" in body["detail"]
    assert len(body["errors"]) >= 1
    assert client.get("/quests").json()["count"] == 0


@pytest.mark.parametrize("bad_theme", ["", "   ", "\t\n"])
def test_empty_and_whitespace_theme_rejected(
    client: TestClient, bad_theme: str
) -> None:
    """Empty and whitespace-only themes are rejected with HTTP 422."""
    response = client.post(
        "/generate-quest",
        json={"theme": bad_theme, "difficulty": 2},
    )

    assert response.status_code == 422
    body = response.json()
    assert "empty" in body["detail"].lower()
    assert client.get("/quests").json()["count"] == 0


@pytest.mark.parametrize(
    "payload",
    [
        {"difficulty": 3},
        {"theme": "Forest"},
        {},
    ],
)
def test_missing_fields_rejected(client: TestClient, payload: dict[str, object]) -> None:
    """Payloads missing theme or difficulty are rejected with HTTP 422."""
    response = client.post("/generate-quest", json=payload)

    assert response.status_code == 422
    body = response.json()
    assert body["detail"]
    assert len(body["errors"]) >= 1


@pytest.mark.parametrize("bad_difficulty", [0, -2, 6, 99])
def test_difficulty_out_of_range_rejected(
    client: TestClient, bad_difficulty: int
) -> None:
    """Difficulty values outside 1..5 are rejected with HTTP 422."""
    response = client.post(
        "/generate-quest",
        json={"theme": "Mystery", "difficulty": bad_difficulty},
    )

    assert response.status_code == 422
    assert "1 and 5" in response.json()["detail"]


@pytest.mark.parametrize(
    "payload",
    [
        {"theme": "Forest", "difficulty": "3"},
        {"theme": "Forest", "difficulty": "hard"},
        {"theme": "Forest", "difficulty": True},
        {"theme": "Forest", "difficulty": 2.5},
        {"theme": "Forest", "difficulty": None},
        {"theme": None, "difficulty": 3},
        {"theme": 123, "difficulty": 3},
        {"theme": ["Forest"], "difficulty": 3},
    ],
)
def test_invalid_data_types_and_null_values_rejected(
    client: TestClient, payload: dict[str, object]
) -> None:
    """Incorrect field types and null values return HTTP 422 without crashing."""
    response = client.post("/generate-quest", json=payload)

    assert response.status_code == 422
    body = response.json()
    assert body["detail"]
    assert len(body["errors"]) >= 1


def test_incorrect_json_structure_and_malformed_body(client: TestClient) -> None:
    """Malformed JSON, non-object JSON, empty body, and extra fields return HTTP 422."""
    resp_list = client.post("/generate-quest", json=["Forest", 3])
    assert resp_list.status_code == 422
    assert "JSON object" in resp_list.json()["detail"]

    resp_empty = client.post("/generate-quest")
    assert resp_empty.status_code == 422
    assert resp_empty.json()["detail"]

    resp_malformed = client.post(
        "/generate-quest",
        content="{invalid json",
        headers={"Content-Type": "application/json"},
    )
    assert resp_malformed.status_code == 422
    assert "Malformed JSON" in resp_malformed.json()["detail"]

    resp_extra = client.post(
        "/generate-quest",
        json={"theme": "Space", "difficulty": 3, "extra_field": "nope"},
    )
    assert resp_extra.status_code == 422
    assert "extra_field" in resp_extra.json()["detail"]


# ---------------------------------------------------------------------------
# Quest History Tests
# ---------------------------------------------------------------------------


def test_history_initially_empty(client: TestClient) -> None:
    """GET /quests returns count 0 and an empty list when no quests exist."""
    response = client.get("/quests")

    assert response.status_code == 200
    assert response.json() == {"count": 0, "quests": []}


def test_generated_quests_appear_newest_first(client: TestClient) -> None:
    """Generated quests appear in GET /quests ordered from newest to oldest."""
    created_ids = []
    for theme in ("Forest", "Heist", "Dungeon"):
        resp = client.post(
            "/generate-quest",
            json={"theme": theme, "difficulty": 2},
        )
        assert resp.status_code == 200
        created_ids.append(resp.json()["id"])

    history_resp = client.get("/quests")
    assert history_resp.status_code == 200
    data = history_resp.json()

    assert data["count"] == 3
    returned_ids = [q["id"] for q in data["quests"]]
    assert returned_ids == list(reversed(created_ids))


def test_history_retains_only_latest_five_quests(client: TestClient) -> None:
    """After generating more than five quests, only the newest five are retained."""
    created_ids = []
    themes = ["Forest", "Heist", "Dungeon", "Mystery", "Dragon", "Space", "Forest"]

    for idx, theme in enumerate(themes):
        diff = (idx % 5) + 1
        resp = client.post(
            "/generate-quest",
            json={"theme": theme, "difficulty": diff},
        )
        assert resp.status_code == 200
        created_ids.append(resp.json()["id"])

    history_resp = client.get("/quests")
    assert history_resp.status_code == 200
    data = history_resp.json()

    assert data["count"] == 5
    returned_ids = [q["id"] for q in data["quests"]]
    assert returned_ids == list(reversed(created_ids[-5:]))
    assert created_ids[0] not in returned_ids
    assert created_ids[1] not in returned_ids


# ---------------------------------------------------------------------------
# Health, Docs & Frontend Route Tests
# ---------------------------------------------------------------------------


def test_health_endpoint(client: TestClient) -> None:
    """GET /health reports healthy status and accurate stored quest count."""
    resp_initial = client.get("/health")
    assert resp_initial.status_code == 200
    assert resp_initial.json() == {
        "status": "healthy",
        "app": "StarSprout",
        "version": __version__,
        "stored_quests": 0,
    }

    client.post("/generate-quest", json={"theme": "Space", "difficulty": 5})

    resp_after = client.get("/health")
    assert resp_after.status_code == 200
    assert resp_after.json()["stored_quests"] == 1


def test_swagger_docs_and_openapi_accessible(client: TestClient) -> None:
    """Swagger UI (/docs) and OpenAPI schema (/openapi.json) are accessible."""
    docs_resp = client.get("/docs")
    assert docs_resp.status_code == 200
    assert "SwaggerUIBundle" in docs_resp.text

    openapi_resp = client.get("/openapi.json")
    assert openapi_resp.status_code == 200
    paths = openapi_resp.json()["paths"]
    assert "/generate-quest" in paths
    assert "/quests" in paths
    assert "/health" in paths


def test_frontend_and_static_assets_accessible(client: TestClient) -> None:
    """GET / serves the HTML interface and static CSS/JS assets load cleanly."""
    home_resp = client.get("/")
    assert home_resp.status_code == 200
    assert "text/html" in home_resp.headers["content-type"]
    assert "StarSprout" in home_resp.text
    for theme in SUPPORTED_THEMES:
        assert theme in home_resp.text

    css_resp = client.get("/static/style.css")
    assert css_resp.status_code == 200

    js_resp = client.get("/static/script.js")
    assert js_resp.status_code == 200
