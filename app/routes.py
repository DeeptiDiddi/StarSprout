"""API route definitions for StarSprout."""

from fastapi import APIRouter, Depends, status

from app import __version__
from app.generator import QuestGenerator, default_generator
from app.schemas import (
    ErrorResponse,
    HealthResponse,
    Quest,
    QuestHistoryResponse,
    QuestRequest,
)
from app.storage import QuestStorage, quest_storage

router = APIRouter()


def get_quest_generator() -> QuestGenerator:
    """Provide the quest generator instance as a FastAPI dependency."""
    return default_generator


def get_quest_storage() -> QuestStorage:
    """Provide the in-memory quest storage instance as a FastAPI dependency."""
    return quest_storage


@router.post(
    "/generate-quest",
    response_model=Quest,
    status_code=status.HTTP_200_OK,
    tags=["Quests"],
    summary="Generate a new RPG quest",
    description=(
        "Generate a procedural RPG quest based on one of the supported themes "
        "and a difficulty rating between 1 and 5. Saves the quest to recent history."
    ),
    responses={
        422: {
            "model": ErrorResponse,
            "description": "Validation error for invalid theme, difficulty, or payload.",
        }
    },
)
def generate_quest_endpoint(
    payload: QuestRequest,
    generator: QuestGenerator = Depends(get_quest_generator),
    storage: QuestStorage = Depends(get_quest_storage),
) -> Quest:
    """Validate input, generate a new quest, store it, and return the quest JSON."""
    quest = generator.generate(theme=payload.theme, difficulty=payload.difficulty)
    storage.add_quest(quest)
    return quest


@router.get(
    "/quests",
    response_model=QuestHistoryResponse,
    status_code=status.HTTP_200_OK,
    tags=["Quests"],
    summary="Get recent quest history",
    description="Return up to the five most recently generated quests, newest first.",
)
def get_recent_quests_endpoint(
    storage: QuestStorage = Depends(get_quest_storage),
) -> QuestHistoryResponse:
    """Retrieve the latest generated quests from in-memory storage."""
    recent_quests = storage.get_recent_quests()
    return QuestHistoryResponse(count=len(recent_quests), quests=recent_quests)


@router.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    tags=["System"],
    summary="Health check",
    description="Return application health status and current stored quest count.",
)
def health_check_endpoint(
    storage: QuestStorage = Depends(get_quest_storage),
) -> HealthResponse:
    """Report service health metadata."""
    return HealthResponse(
        status="healthy",
        app="StarSprout",
        version=__version__,
        stored_quests=storage.count(),
    )
