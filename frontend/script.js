// API Base URL
const API_BASE = "http://127.0.0.1:9090";

// Состояние приложения
let currentArticle = null;
let currentKeyword = null;
let categories = [];
let currentFavoriteId = null;

// Инициализация при загрузке страницы
document.addEventListener("DOMContentLoaded", () => {
  initTheme();
  initTabs();
  initSearch();
  initFavorites();
  initHistory();
  initAnalytics();
  loadCategories();
  loadFavorites();
  loadHistory();
});

// === ТЕМА ===
function initTheme() {
  const savedTheme = localStorage.getItem("theme");
  const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
  const theme = savedTheme || (prefersDark ? "dark" : "light");

  setTheme(theme);

  window
    .matchMedia("(prefers-color-scheme: dark)")
    .addEventListener("change", (e) => {
      if (!localStorage.getItem("theme")) {
        setTheme(e.matches ? "dark" : "light");
      }
    });

  document.getElementById("themeToggle").addEventListener("click", () => {
    const currentTheme = document.documentElement.getAttribute("data-theme");
    const newTheme = currentTheme === "dark" ? "light" : "dark";
    setTheme(newTheme);
    localStorage.setItem("theme", newTheme);
  });
}

function setTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  document.getElementById("themeToggle").textContent =
    theme === "dark" ? "🌞" : "🌙";
}

// === ВКЛАДКИ ===
function initTabs() {
  const tabs = document.querySelectorAll(".tab");
  const tabContents = document.querySelectorAll(".tab-content");

  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      const tabName = tab.getAttribute("data-tab");

      tabs.forEach((t) => t.classList.remove("active"));
      tabContents.forEach((tc) => tc.classList.remove("active"));

      tab.classList.add("active");
      document.getElementById(`${tabName}Tab`).classList.add("active");

      if (tabName === "favorites") {
        loadFavorites();
      } else if (tabName === "history") {
        loadHistory();
      }
    });
  });
}

// === ПОИСК ===
function initSearch() {
  document.getElementById("btnSearch").addEventListener("click", handleSearch);
  document
    .getElementById("addFavoriteBtn")
    .addEventListener("click", showCategoryModal);
  document
    .getElementById("openInBrowserBtn")
    .addEventListener("click", openInBrowser);
}

async function handleSearch() {
  const keyword = document.getElementById("keyword").value.trim();
  const mode = document.getElementById("mode").value;

  if (!keyword) {
    alert("Введите ключевое слово!");
    return;
  }

  const output = document.getElementById("output");
  const titleElement = document.getElementById("title");
  const textElement = document.getElementById("text");
  const sourceLink = document.getElementById("sourceLink");

  titleElement.innerText = "Проверка соединения...";
  textElement.innerText = "Проверяем доступность сервера...";
  sourceLink.classList.add("hidden");
  output.classList.remove("hidden");

  const serverAvailable = await checkServerHealth();
  if (!serverAvailable) {
    titleElement.innerText = "Ошибка соединения";
    textElement.innerText =
      "Не удалось подключиться к серверу.\n\n" +
      "Убедитесь, что сервер запущен:\n" +
      "1. Откройте терминал\n" +
      "2. Перейдите в папку проекта\n" +
      "3. Запустите: python server.py\n\n" +
      "Сервер должен быть доступен на http://127.0.0.1:9090";
    return;
  }

  titleElement.innerText = "Поиск...";
  textElement.innerText = "Ожидайте, выполняется поиск...";

  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 60000);

    const response = await fetch(`${API_BASE}/search`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ keyword, mode }),
      signal: controller.signal,
    });

    clearTimeout(timeoutId);

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(
        errorData.result ||
          `Ошибка сервера: ${response.status} ${response.statusText}`
      );
    }

    const data = await response.json();

    if (data.title && data.result !== undefined) {
      currentArticle = data;
      currentKeyword = keyword;

      titleElement.innerText = data.title;
      textElement.innerHTML = highlightKeywords(data.result, keyword);

      if (data.source) {
        sourceLink.classList.remove("hidden");
        sourceLink.innerHTML = `<strong>Источник:</strong> <a href="${data.source}" target="_blank">${data.source}</a>`;
      }
    } else {
      throw new Error("Сервер вернул некорректные данные");
    }
  } catch (error) {
    console.error("Ошибка при поиске:", error);

    if (error.name === "AbortError") {
      titleElement.innerText = "Таймаут";
      textElement.innerText =
        "Превышено время ожидания ответа от сервера (60 секунд).\n\n" +
        "Попробуйте еще раз или проверьте подключение к интернету.";
    } else if (
      error.message.includes("Failed to fetch") ||
      error.message.includes("NetworkError")
    ) {
      titleElement.innerText = "Ошибка сети";
      textElement.innerText =
        "Не удалось подключиться к серверу.\n\n" +
        "Возможные причины:\n" +
        "• Сервер не запущен - выполните: python server.py\n" +
        "• Сервер недоступен на порту 9090\n" +
        "• Проблемы с сетью\n\n" +
        "Убедитесь, что сервер запущен и доступен на http://127.0.0.1:9090";
    } else {
      titleElement.innerText = "Ошибка";
      textElement.innerText = `Ошибка при выполнении поиска:\n\n${error.message}`;
    }
  }
}

function highlightKeywords(text, keyword) {
  if (!keyword) return text;
  const words = keyword.split(/\s+/).filter((w) => w.length > 2);
  let highlighted = text;
  words.forEach((word) => {
    const regex = new RegExp(`(${word})`, "gi");
    highlighted = highlighted.replace(
      regex,
      '<span class="highlight">$1</span>'
    );
  });
  return highlighted;
}

function openInBrowser() {
  if (currentArticle && currentArticle.source) {
    window.open(currentArticle.source, "_blank");
  }
}

// === ИЗБРАННОЕ ===
function initFavorites() {
  document.getElementById("categoryFilter").addEventListener("change", () => {
    loadFavorites();
  });
}

async function loadCategories() {
  try {
    const response = await fetch(`${API_BASE}/api/categories`);
    const data = await response.json();

    if (data.success) {
      categories = data.data;
      updateCategoryFilter();
      updateCategoryModal();
    }
  } catch (error) {
    console.error("Ошибка при загрузке категорий:", error);
  }
}

function updateCategoryFilter() {
  const filter = document.getElementById("categoryFilter");
  filter.innerHTML = '<option value="Все">Все категории</option>';

  categories.forEach((cat) => {
    const option = document.createElement("option");
    option.value = cat.name;
    option.textContent = cat.name;
    filter.appendChild(option);
  });
}

function updateCategoryModal() {
  const options = document.getElementById("categoryOptions");
  options.innerHTML = "";

  categories.forEach((cat) => {
    const option = document.createElement("div");
    option.className = "category-option";
    option.innerHTML = `
      <span>${cat.name}</span>
      <span class="category-badge" style="background-color: ${cat.color};">●</span>
    `;
    option.addEventListener("click", () => {
      document
        .querySelectorAll(".category-option")
        .forEach((o) => o.classList.remove("selected"));
      option.classList.add("selected");
    });
    options.appendChild(option);
  });

  if (options.firstElementChild) {
    options.firstElementChild.classList.add("selected");
  }
}

async function loadFavorites() {
  const category = document.getElementById("categoryFilter").value;
  const list = document.getElementById("favoritesList");

  try {
    const url =
      category === "Все"
        ? `${API_BASE}/api/favorites`
        : `${API_BASE}/api/favorites?category=${encodeURIComponent(category)}`;

    const response = await fetch(url);
    const data = await response.json();

    if (data.success) {
      displayFavorites(data.data);
    }
  } catch (error) {
    console.error("Ошибка при загрузке избранного:", error);
    list.innerHTML =
      '<div class="empty-state"><p>Ошибка при загрузке избранного</p></div>';
  }
}

function displayFavorites(favorites) {
  const list = document.getElementById("favoritesList");

  if (favorites.length === 0) {
    list.innerHTML = `
      <div class="empty-state">
        <div class="empty-state-icon">🔖</div>
        <h3>Нет избранных статей</h3>
        <p>Добавьте статьи в избранное из результатов поиска</p>
      </div>
    `;
    return;
  }

  list.innerHTML = favorites
    .map((fav) => {
      const date = new Date(fav.created_at).toLocaleDateString("ru-RU");
      return `
      <div class="favorite-item">
        <div class="favorite-item-header">
          <h3>${fav.title}</h3>
          <div class="item-actions">
            <button class="btn-icon" onclick="editFavoriteCategory(${
              fav.id
            })" title="Изменить категорию">🏷️</button>
            <button class="btn-icon" onclick="deleteFavorite(${
              fav.id
            })" title="Удалить">🗑️</button>
          </div>
        </div>
        <div class="item-meta">
          <span>📅 ${date}</span>
          <span class="category-badge" style="background-color: ${getCategoryColor(
            fav.category
          )};">${fav.category}</span>
          ${fav.keyword ? `<span>🔍 ${fav.keyword}</span>` : ""}
        </div>
        <div class="item-text">${fav.text.substring(0, 300)}${
        fav.text.length > 300 ? "..." : ""
      }</div>
        ${
          fav.source
            ? `<div class="item-source"><a href="${fav.source}" target="_blank">Открыть источник →</a></div>`
            : ""
        }
      </div>
    `;
    })
    .join("");
}

function getCategoryColor(categoryName) {
  const category = categories.find((c) => c.name === categoryName);
  return category ? category.color : "#6B7280";
}

function showCategoryModal() {
  if (!currentArticle) return;

  currentFavoriteId = null;
  updateCategoryModal();
  document.getElementById("categoryModal").classList.remove("hidden");
}

async function saveFavorite() {
  if (!currentArticle) return;

  const selected = document.querySelector(".category-option.selected");
  if (!selected) {
    alert("Выберите категорию");
    return;
  }

  const categoryName = selected.querySelector("span").textContent.trim();

  try {
    const response = await fetch(`${API_BASE}/api/favorites`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        title: currentArticle.title,
        text: currentArticle.result,
        source: currentArticle.source || "",
        category: categoryName,
        keyword: currentKeyword || "",
      }),
    });

    const data = await response.json();

    if (data.success) {
      alert("Статья добавлена в избранное!");
      document.getElementById("categoryModal").classList.add("hidden");
      loadFavorites();
    } else {
      alert("Ошибка при добавлении в избранное: " + data.error);
    }
  } catch (error) {
    console.error("Ошибка при добавлении в избранное:", error);
    alert("Ошибка при добавлении в избранное");
  }
}

async function deleteFavorite(id) {
  if (!confirm("Удалить статью из избранного?")) return;

  try {
    const response = await fetch(`${API_BASE}/api/favorites/${id}`, {
      method: "DELETE",
    });

    const data = await response.json();

    if (data.success) {
      loadFavorites();
    } else {
      alert("Ошибка при удалении: " + data.error);
    }
  } catch (error) {
    console.error("Ошибка при удалении:", error);
    alert("Ошибка при удалении");
  }
}

async function editFavoriteCategory(id) {
  currentFavoriteId = id;
  updateCategoryModal();
  document.getElementById("categoryModal").classList.remove("hidden");
}

document
  .getElementById("saveCategoryBtn")
  .addEventListener("click", async () => {
    if (currentFavoriteId) {
      const selected = document.querySelector(".category-option.selected");
      if (!selected) {
        alert("Выберите категорию");
        return;
      }

      const categoryName = selected.querySelector("span").textContent.trim();

      try {
        const response = await fetch(
          `${API_BASE}/api/favorites/${currentFavoriteId}/category`,
          {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ category: categoryName }),
          }
        );

        const data = await response.json();

        if (data.success) {
          document.getElementById("categoryModal").classList.add("hidden");
          loadFavorites();
        } else {
          alert("Ошибка при обновлении категории: " + data.error);
        }
      } catch (error) {
        console.error("Ошибка при обновлении категории:", error);
        alert("Ошибка при обновлении категории");
      }
    } else {
      await saveFavorite();
    }
  });

document.getElementById("cancelCategoryBtn").addEventListener("click", () => {
  document.getElementById("categoryModal").classList.add("hidden");
});

// === ИСТОРИЯ ===
function initHistory() {
  document
    .getElementById("clearHistoryBtn")
    .addEventListener("click", clearHistory);
}

async function loadHistory() {
  const list = document.getElementById("historyList");

  try {
    const response = await fetch(`${API_BASE}/api/history?limit=50`);
    const data = await response.json();

    if (data.success) {
      displayHistory(data.data);
    }
  } catch (error) {
    console.error("Ошибка при загрузке истории:", error);
    list.innerHTML =
      '<div class="empty-state"><p>Ошибка при загрузке истории</p></div>';
  }
}

function displayHistory(history) {
  const list = document.getElementById("historyList");

  if (history.length === 0) {
    list.innerHTML = `
      <div class="empty-state">
        <div class="empty-state-icon">📜</div>
        <h3>История пуста</h3>
        <p>Здесь будут отображаться ваши поисковые запросы</p>
      </div>
    `;
    return;
  }

  list.innerHTML = history
    .map((item) => {
      const date = new Date(item.created_at).toLocaleString("ru-RU");
      return `
      <div class="history-item" onclick="repeatSearch('${item.keyword}', '${
        item.mode
      }')">
        <div class="history-item-header">
          <h3>${item.keyword}</h3>
          <div class="item-meta">
            <span>📅 ${date}</span>
            <span>${item.mode === "short" ? "📝 Кратко" : "📄 Подробно"}</span>
          </div>
        </div>
        ${
          item.result_title
            ? `<div class="item-text">${item.result_title}</div>`
            : ""
        }
        ${
          item.result_source
            ? `<div class="item-source"><a href="${item.result_source}" target="_blank">${item.result_source}</a></div>`
            : ""
        }
      </div>
    `;
    })
    .join("");
}

function repeatSearch(keyword, mode) {
  document
    .querySelectorAll(".tab")
    .forEach((t) => t.classList.remove("active"));
  document
    .querySelectorAll(".tab-content")
    .forEach((tc) => tc.classList.remove("active"));

  document.querySelector('[data-tab="search"]').classList.add("active");
  document.getElementById("searchTab").classList.add("active");

  document.getElementById("keyword").value = keyword;
  document.getElementById("mode").value = mode;

  handleSearch();
}

async function clearHistory() {
  if (!confirm("Очистить всю историю поиска?")) return;

  try {
    const response = await fetch(`${API_BASE}/api/history`, {
      method: "DELETE",
    });

    const data = await response.json();

    if (data.success) {
      loadHistory();
    } else {
      alert("Ошибка при очистке истории: " + data.error);
    }
  } catch (error) {
    console.error("Ошибка при очистке истории:", error);
    alert("Ошибка при очистке истории");
  }
}

// === АНАЛИТИКА ===
function initAnalytics() {
  document
    .getElementById("analyticsBtn")
    .addEventListener("click", showAnalytics);
  document.getElementById("closeAnalyticsBtn").addEventListener("click", () => {
    document.getElementById("analyticsModal").classList.add("hidden");
  });
}

async function showAnalytics() {
  try {
    const response = await fetch(`${API_BASE}/api/analytics`);
    const data = await response.json();

    if (data.success) {
      displayAnalytics(data.data);
      document.getElementById("analyticsModal").classList.remove("hidden");
    }
  } catch (error) {
    console.error("Ошибка при загрузке аналитики:", error);
    alert("Ошибка при загрузке аналитики");
  }
}

function displayAnalytics(analytics) {
  const content = document.getElementById("analyticsContent");
  content.innerHTML = `
    <div class="analytics-item">
      <h4>Всего запросов</h4>
      <div class="value">${analytics.total_searches || 0}</div>
    </div>
    <div class="analytics-item">
      <h4>Статей в избранном</h4>
      <div class="value">${analytics.total_articles || 0}</div>
    </div>
    <div class="analytics-item">
      <h4>Общая длина текстов</h4>
      <div class="value">${formatNumber(analytics.total_text_length || 0)}</div>
    </div>
    <div class="analytics-item">
      <h4>Средняя длина текста</h4>
      <div class="value">${formatNumber(
        analytics.average_text_length || 0
      )}</div>
    </div>
  `;
}

function formatNumber(num) {
  return new Intl.NumberFormat("ru-RU").format(num);
}

// === ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ===
async function checkServerHealth() {
  try {
    const response = await fetch(`${API_BASE}/health`, {
      method: "GET",
      timeout: 3000,
    });
    return response.ok;
  } catch (error) {
    return false;
  }
}
