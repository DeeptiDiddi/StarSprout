"""Pydantic schemas and input validation for StarSprout."""

from datetime import datetime
from typing import Final, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

SUPPORTED_THEMES: Final[tuple[str, ...]] = (
    "Forest",
    "Heist",
    "Dungeon",
    "Mystery",
    "Dragon",
    "Space",
)

THEME_LOOKUP: Final[dict[str, str]] = {
    theme.lower(): theme for theme in SUPPORTED_THEMES
}

QuestTheme = Literal["Forest", "Heist", "Dungeon", "Mystery", "Dragon", "Space"]


class QuestRequest(BaseModel):
    """Request payload for generating a new RPG quest."""

    model_config = ConfigDict(extra="forbid")

    theme: str = Field(
        ...,
        description="Quest theme. Must be one of: Forest, Heist, Dungeon, Mystery, Dragon, Space.",
        examples=["Forest"],
    )
    difficulty: int = Field(
        ...,
        description="Quest difficulty rating from 1 (Novice) to 5 (Mythic).",
        examples=[3],
    )

    @field_validator("theme", mode="before")
    @classmethod
    def validate_theme(cls, value: object) -> str:
        """Validate that theme is a non-empty string matching a supported theme."""
        if not isinstance(value, str):
            raise ValueError(
                "Theme must be a text string (e.g., 'Forest', 'Heist', 'Dungeon')."
            )

        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Theme cannot be empty or whitespace only.")

        canonical = THEME_LOOKUP.get(cleaned.lower())
        if canonical is None:
            allowed = ", ".join(SUPPORTED_THEMES)
            raise ValueError(
                f"Unsupported theme '{cleaned}'. Please choose one of: {allowed}."
            )

        return canonical

    @field_validator("difficulty", mode="before")
    @classmethod
    def validate_difficulty(cls, value: object) -> int:
        """Validate that difficulty is strictly an integer between 1 and 5."""
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("Difficulty must be an integer between 1 and 5.")

        if value < 1 or value > 5:
            raise ValueError("Difficulty must be between 1 and 5.")

        return value


class Quest(BaseModel):
    """Structured representation of a generated RPG quest."""

    id: str = Field(..., description="Unique quest identifier.")
    title: str = Field(..., description="Evocative quest title.")
    theme: QuestTheme = Field(..., description="Normalized quest theme.")
    difficulty: int = Field(..., ge=1, le=5, description="Quest difficulty (1-5).")
    difficulty_label: str = Field(..., description="Human-readable difficulty tier.")
    description: str = Field(..., description="Narrative quest hook and lore.")
    objective: str = Field(..., description="Primary goal the player must complete.")
    challenges: list[str] = Field(
        ...,
        min_length=1,
        description="Difficulty-scaled obstacles or encounters.",
    )
    reward: str = Field(..., description="Quest completion reward.")
    created_at: datetime = Field(..., description="UTC timestamp of generation.")


class QuestHistoryResponse(BaseModel):
    """Response payload containing recent generated quests."""

    count: int = Field(..., ge=0, description="Number of quests returned.")
    quests: list[Quest] = Field(
        default_factory=list,
        description="Up to five most recent quests, newest first.",
    )


class HealthResponse(BaseModel):
    """Response payload for the application health check."""

    status: str = Field(..., description="Service health status.")
    app: str = Field(..., description="Application name.")
    version: str = Field(..., description="Application version.")
    stored_quests: int = Field(..., ge=0, description="Count of quests in memory.")


class ErrorResponse(BaseModel):
    """Standardized error response payload."""

    detail: str = Field(..., description="Human-readable error summary.")
    errors: list[str] = Field(
        default_factory=list,
        description="Specific validation or request error messages.",
    )
