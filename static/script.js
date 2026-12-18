/* StarSprout frontend controller connecting UI to FastAPI endpoints. */

const DIFFICULTY_INFO = {
  1: {
    label: "Novice",
    summary: "Entry-level mission with 1 focused challenge and modest local provisions.",
  },
  2: {
    label: "Apprentice",
    summary: "Time-sensitive adventure with 2 challenges and an uncommon item reward.",
  },
  3: {
    label: "Veteran",
    summary: "Balanced adventure with 2 challenges, a narrative complication, and rare gear rewards.",
  },
  4: {
    label: "Heroic",
    summary: "High-stakes quest with 3 challenges, an escalating threat, and regional renown.",
  },
  5: {
    label: "Mythic",
    summary: "Endgame scenario with 3 intense challenges, a cataclysmic twist, and legendary loot.",
  },
};

const state = {
  selectedDifficulty: 3,
  isGenerating: false,
  activeQuestId: null,
  historyQuests: [],
};

const elements = {
  form: document.getElementById("quest-form"),
  themeSelect: document.getElementById("theme-select"),
  difficultyButtons: document.querySelectorAll(".diff-btn"),
  difficultyInput: document.getElementById("difficulty-input"),
  difficultyDescription: document.getElementById("difficulty-description"),
  generateBtn: document.getElementById("generate-btn"),
  btnSpinner: document.getElementById("btn-spinner"),
  btnLabel: document.getElementById("btn-label"),
  errorBanner: document.getElementById("error-banner"),
  errorMessage: document.getElementById("error-message"),
  apiStatus: document.getElementById("api-status"),
  apiStatusText: document.getElementById("api-status-text"),
  questEmptyState: document.getElementById("quest-empty-state"),
  questLoadingState: document.getElementById("quest-loading-state"),
  questCard: document.getElementById("quest-card"),
  questModeBadge: document.getElementById("quest-mode-badge"),
  questThemeBadge: document.getElementById("quest-theme-badge"),
  questDifficultyBadge: document.getElementById("quest-difficulty-badge"),
  questId: document.getElementById("quest-id"),
  questTitle: document.getElementById("quest-title"),
  questDescription: document.getElementById("quest-description"),
  questObjective: document.getElementById("quest-objective"),
  questReward: document.getElementById("quest-reward"),
  challengesHeading: document.getElementById("challenges-heading"),
  questChallenges: document.getElementById("quest-challenges"),
  questTimestamp: document.getElementById("quest-timestamp"),
  historyCount: document.getElementById("history-count"),
  historyEmpty: document.getElementById("history-empty"),
  historyList: document.getElementById("history-list"),
};

function setApiStatus(status, text) {
  elements.apiStatus.classList.remove("status-checking", "status-connected", "status-disconnected");
  elements.apiStatus.classList.add(`status-${status}`);
  elements.apiStatusText.textContent = text;
}

function showError(message) {
  elements.errorMessage.textContent = message;
  elements.errorBanner.classList.remove("hidden");
}

function clearError() {
  elements.errorMessage.textContent = "";
  elements.errorBanner.classList.add("hidden");
}

function restoreQuestPanel() {
  if (!state.activeQuestId) {
    elements.questEmptyState.classList.remove("hidden");
  } else {
    elements.questCard.classList.remove("hidden");
  }
}

async function fetchWithTimeout(url, options = {}, timeoutMs = 8000) {
  const controller = new AbortController();
  const timerId = window.setTimeout(() => controller.abort(), timeoutMs);
  try {
    return await fetch(url, { ...options, signal: controller.signal });
  } finally {
    window.clearTimeout(timerId);
  }
}

function setLoading(loading) {
  state.isGenerating = loading;
  elements.generateBtn.disabled = loading;
  elements.btnSpinner.classList.toggle("hidden", !loading);
  elements.btnLabel.textContent = loading ? "Generating Quest..." : "Generate Quest";

  if (loading) {
    elements.questEmptyState.classList.add("hidden");
    elements.questCard.classList.add("hidden");
    elements.questLoadingState.classList.remove("hidden");
  } else {
    elements.questLoadingState.classList.add("hidden");
  }
}

function updateDifficultySelection(level) {
  const numericLevel = Number(level);
  if (!DIFFICULTY_INFO[numericLevel]) {
    return;
  }

  state.selectedDifficulty = numericLevel;
  elements.difficultyInput.value = String(numericLevel);

  elements.difficultyButtons.forEach((btn) => {
    const isSelected = Number(btn.dataset.difficulty) === numericLevel;
    btn.classList.toggle("active", isSelected);
    btn.setAttribute("aria-pressed", String(isSelected));
  });

  const info = DIFFICULTY_INFO[numericLevel];
  elements.difficultyDescription.innerHTML = "";
  const strong = document.createElement("strong");
  strong.textContent = `${info.label} (${numericLevel}/5): `;
  elements.difficultyDescription.appendChild(strong);
  elements.difficultyDescription.appendChild(document.createTextNode(info.summary));
}

function formatTimestamp(isoString) {
  if (!isoString) return "";
  const date = new Date(isoString);
  if (Number.isNaN(date.getTime())) return "";
  return `Composed ${date.toLocaleString()}`;
}

function renderQuest(quest, { fromHistory = false } = {}) {
  state.activeQuestId = quest.id;

  elements.questThemeBadge.textContent = quest.theme;
  elements.questDifficultyBadge.textContent = `Difficulty ${quest.difficulty}/5 • ${quest.difficulty_label}`;
  elements.questId.textContent = `ID: ${quest.id}`;
  elements.questTitle.textContent = quest.title;
  elements.questDescription.textContent = quest.description;
  elements.questObjective.textContent = quest.objective;
  elements.questReward.textContent = quest.reward;
  elements.questTimestamp.textContent = formatTimestamp(quest.created_at);

  const challenges = Array.isArray(quest.challenges) ? quest.challenges : [];
  elements.challengesHeading.textContent = challenges.length === 1 ? "Challenge" : "Challenges";
  elements.questChallenges.innerHTML = "";
  challenges.forEach((item) => {
    const li = document.createElement("li");
    li.textContent = item;
    elements.questChallenges.appendChild(li);
  });

  elements.questModeBadge.classList.toggle("hidden", !fromHistory);
  elements.questEmptyState.classList.add("hidden");
  elements.questLoadingState.classList.add("hidden");
  elements.questCard.classList.remove("hidden");

  highlightActiveHistoryCard();
}

function highlightActiveHistoryCard() {
  const cards = elements.historyList.querySelectorAll(".history-item");
  cards.forEach((card) => {
    card.classList.toggle("active", card.dataset.questId === state.activeQuestId);
  });
}

function renderHistory(quests) {
  state.historyQuests = Array.isArray(quests) ? quests : [];
  elements.historyCount.textContent = `${state.historyQuests.length} / 5`;
  elements.historyList.innerHTML = "";

  if (state.historyQuests.length === 0) {
    elements.historyEmpty.classList.remove("hidden");
    elements.historyList.classList.add("hidden");
    return;
  }

  elements.historyEmpty.classList.add("hidden");
  elements.historyList.classList.remove("hidden");

  state.historyQuests.forEach((quest) => {
    const card = document.createElement("button");
    card.type = "button";
    card.className = "history-item";
    card.dataset.questId = quest.id;
    card.setAttribute("role", "listitem");

    const topRow = document.createElement("div");
    topRow.className = "history-item-top";

    const themeBadge = document.createElement("span");
    themeBadge.className = "badge badge-theme";
    themeBadge.textContent = quest.theme;

    const diffBadge = document.createElement("span");
    diffBadge.className = "badge badge-difficulty";
    diffBadge.textContent = `Lv.${quest.difficulty}`;

    topRow.appendChild(themeBadge);
    topRow.appendChild(diffBadge);

    const title = document.createElement("h3");
    title.className = "history-item-title";
    title.textContent = quest.title;

    const metaRow = document.createElement("div");
    metaRow.className = "history-item-meta";

    const labelSpan = document.createElement("span");
    labelSpan.textContent = quest.difficulty_label;

    const idSpan = document.createElement("span");
    idSpan.textContent = `#${quest.id}`;

    metaRow.appendChild(labelSpan);
    metaRow.appendChild(idSpan);

    card.appendChild(topRow);
    card.appendChild(title);
    card.appendChild(metaRow);

    card.addEventListener("click", () => {
      clearError();
      renderQuest(quest, { fromHistory: true });
    });

    elements.historyList.appendChild(card);
  });

  highlightActiveHistoryCard();
}

async function checkHealth() {
  try {
    const response = await fetchWithTimeout("/health");
    if (!response.ok) {
      setApiStatus("disconnected", "API Error");
      return false;
    }
    const data = await response.json();
    if (data.status === "healthy") {
      setApiStatus("connected", "API Connected");
      return true;
    }
    setApiStatus("disconnected", "API Degraded");
    return false;
  } catch {
    setApiStatus("disconnected", "API Offline");
    return false;
  }
}

async function fetchRecentQuests() {
  try {
    const response = await fetchWithTimeout("/quests");
    if (!response.ok) {
      setApiStatus("disconnected", "API Error");
      throw new Error("Unable to load recent quest history.");
    }
    const data = await response.json();
    renderHistory(data.quests || []);
  } catch (err) {
    if (err.name === "AbortError") {
      setApiStatus("disconnected", "API Timeout");
      showError("Request timed out while loading quest history.");
      return;
    }
    showError(err.message || "Could not load quest history from the backend.");
  }
}

function extractApiError(data, fallbackMessage) {
  if (!data) return fallbackMessage;
  if (Array.isArray(data.errors) && data.errors.length > 0) {
    return data.errors.join(" ");
  }
  if (typeof data.detail === "string" && data.detail.trim()) {
    return data.detail;
  }
  return fallbackMessage;
}

async function handleGenerateSubmit(event) {
  event.preventDefault();
  if (state.isGenerating) {
    return;
  }

  clearError();
  const theme = elements.themeSelect.value.trim();
  const difficulty = Number(elements.difficultyInput.value);

  if (!theme) {
    showError("Please select a quest theme before generating.");
    elements.themeSelect.focus();
    return;
  }

  if (!Number.isInteger(difficulty) || difficulty < 1 || difficulty > 5) {
    showError("Please select a valid difficulty between 1 and 5.");
    return;
  }

  setLoading(true);

  try {
    const response = await fetchWithTimeout("/generate-quest", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ theme, difficulty }),
    });

    const data = await response.json().catch(() => null);

    if (!response.ok) {
      const message = extractApiError(
        data,
        `Quest generation failed (HTTP ${response.status}).`
      );
      showError(message);
      restoreQuestPanel();
      return;
    }

    setApiStatus("connected", "API Connected");
    renderQuest(data, { fromHistory: false });
    if (window.innerWidth <= 940) {
      elements.questCard.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
    await fetchRecentQuests();
  } catch (err) {
    setApiStatus("disconnected", err.name === "AbortError" ? "API Timeout" : "API Offline");
    showError(
      err.name === "AbortError"
        ? "The server took too long to respond. Please try again."
        : "Unable to reach the StarSprout server. Please verify the backend is running."
    );
    restoreQuestPanel();
  } finally {
    setLoading(false);
  }
}

function initEventListeners() {
  elements.difficultyButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      updateDifficultySelection(btn.dataset.difficulty);
    });
    btn.addEventListener("keydown", (event) => {
      if (event.key === "ArrowRight" || event.key === "ArrowUp") {
        event.preventDefault();
        const next = Math.min(5, state.selectedDifficulty + 1);
        updateDifficultySelection(next);
        elements.difficultyButtons[next - 1]?.focus();
      } else if (event.key === "ArrowLeft" || event.key === "ArrowDown") {
        event.preventDefault();
        const prev = Math.max(1, state.selectedDifficulty - 1);
        updateDifficultySelection(prev);
        elements.difficultyButtons[prev - 1]?.focus();
      }
    });
  });

  elements.themeSelect.addEventListener("change", () => {
    if (elements.themeSelect.value.trim()) {
      clearError();
    }
  });

  elements.form.addEventListener("submit", handleGenerateSubmit);
}

async function initApp() {
  updateDifficultySelection(state.selectedDifficulty);
  initEventListeners();

  const healthy = await checkHealth();
  if (healthy) {
    await fetchRecentQuests();
    if (state.historyQuests.length > 0 && !state.activeQuestId) {
      renderQuest(state.historyQuests[0], { fromHistory: true });
    }
  } else {
    showError("Backend service is currently unreachable. Start FastAPI and refresh the page.");
  }
}

document.addEventListener("DOMContentLoaded", initApp);
