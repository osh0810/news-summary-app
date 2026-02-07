const newsList = document.getElementById("news-list");
const loading = document.getElementById("loading");
const errorEl = document.getElementById("error");
const fallbackNotice = document.getElementById("fallback-notice");
const categorySelect = document.getElementById("category");
const refreshBtn = document.getElementById("refresh");

function showLoading(show) {
  loading.classList.toggle("hidden", !show);
}

function showError(message) {
  errorEl.textContent = message || "";
  errorEl.classList.toggle("hidden", !message);
}

function renderNews(items) {
  const list = Array.isArray(items) ? items : [];
  if (list.length === 0) {
    newsList.innerHTML = `
      <li class="empty-state">
        <p>표시할 뉴스가 없습니다.</p>
        <p class="empty-hint">카테고리를 바꾸거나 새로고침을 눌러 보세요. News API 무료 플랜은 개발용 제한이 있을 수 있습니다.</p>
      </li>`;
    return;
  }
  newsList.innerHTML = list
    .map(
      (item) => `
    <li class="news-card">
      <a href="${escapeHtml(item.url)}" target="_blank" rel="noopener">
        ${item.image_url ? `<img class="thumb" src="${escapeHtml(item.image_url)}" alt="" loading="lazy" />` : ""}
        <h2>${escapeHtml(item.title)}</h2>
        <p class="summary">${escapeHtml(item.summary)}</p>
        <div class="meta">
          <span class="source">${escapeHtml(item.source)}</span>
          <span>${escapeHtml(item.published_at)}</span>
        </div>
      </a>
    </li>
  `
    )
    .join("");
}

function escapeHtml(s) {
  const div = document.createElement("div");
  div.textContent = s;
  return div.innerHTML;
}

async function fetchNews() {
  showError("");
  fallbackNotice.classList.add("hidden");
  showLoading(true);
  refreshBtn.disabled = true;

  const category = categorySelect.value || undefined;
  const params = new URLSearchParams({ country: "kr" });
  if (category) params.set("category", category);

  try {
    const res = await fetch(`/api/news?${params}`);
    const data = await res.json().catch(() => null);

    if (!res.ok) {
      const msg = data?.detail || (Array.isArray(data?.detail) ? data.detail[0]?.msg : "뉴스를 불러오지 못했습니다.");
      showError(typeof msg === "string" ? msg : JSON.stringify(msg));
      fallbackNotice.classList.add("hidden");
      newsList.innerHTML = "";
      return;
    }

    const countryUsed = res.headers.get("X-News-Country");
    if (countryUsed === "us") {
      fallbackNotice.textContent = "한국 뉴스가 없어 미국 헤드라인을 표시합니다. (News API 무료 플랜 제한)";
      fallbackNotice.classList.remove("hidden");
    } else {
      fallbackNotice.classList.add("hidden");
    }

    renderNews(Array.isArray(data) ? data : []);
  } catch (e) {
    showError("네트워크 오류: " + (e.message || "잠시 후 다시 시도해주세요."));
    newsList.innerHTML = "";
  } finally {
    showLoading(false);
    refreshBtn.disabled = false;
  }
}

categorySelect.addEventListener("change", fetchNews);
refreshBtn.addEventListener("click", fetchNews);

fetchNews();
