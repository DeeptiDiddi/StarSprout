"""In-memory storage for generated StarSprout quests."""

from typing import Final

from app.schemas import Quest

DEFAULT_MAX_HISTORY: Final[int] = 5


class QuestStorage:
    """Stores the most recent generated quests in an in-memory Python list."""

    def __init__(self, max_history: int = DEFAULT_MAX_HISTORY) -> None:
        """Initialize quest storage with a fixed history limit."""
        if max_history < 1:
            raise ValueError("max_history must be at least 1.")
        self._max_history = max_history
        self._quests: list[Quest] = []

    def add_quest(self, quest: Quest) -> Quest:
        """Append a generated quest and retain only the latest entries."""
        self._quests.append(quest)
        if len(self._quests) > self._max_history:
            start_idx = len(self._quests) - self._max_history
            self._quests = self._quests[start_idx:]
        return quest

    def get_recent_quests(self) -> list[Quest]:
        """Return stored quests in reverse chronological order (newest first)."""
        return list(reversed(self._quests))

    def count(self) -> int:
        """Return the number of currently stored quests."""
        return len(self._quests)

    def clear(self) -> None:
        """Remove all quests from in-memory storage."""
        self._quests.clear()


quest_storage = QuestStorage()
