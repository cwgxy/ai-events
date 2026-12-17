(() => {
  "use strict";

  const $ = (selector) => document.querySelector(selector);

  // 静态导出版：window.__AI_EVENTS__ 由 data.js 注入，此时不调 API、隐藏编辑入口
  const STATIC_DATA = window.__AI_EVENTS__ || null;
  if (STATIC_DATA) document.body.classList.add("static-mode");

  const state = {
    year: "",
    field: "",
    q: "",
    fields: [],
    stats: [],
    events: [],
    editingId: null,
  };

  // 领域固定配色，与 schema.sql 的词表一一对应
  const FIELD_COLORS = {
    "能力": "#2f6f4f",
    "研究范式": "#3d5a99",
    "开源生态": "#7a4f9a",
    "产业格局": "#9a5b2f",
    "算力成本": "#8a6d1f",
    "监管政策": "#35566e",
    "安全事件": "#a33b3b",
    "产品应用": "#2e7d80",
    "社会影响": "#6b5b95",
  };

  const escapeHtml = (value) =>
    String(value ?? "").replace(/[&<>"']/g, (ch) => ({
      "&": "&amp;",
      "<": "&lt;",
      ">": "&gt;",
      '"': "&quot;",
      "'": "&#39;",
    }[ch]));

  const safeUrl = (value) => {
    try {
      const url = new URL(value);
      return url.protocol === "http:" || url.protocol === "https:" ? url.href : "";
    } catch {
      return "";
    }
  };

  const todayIso = () => {
    const now = new Date();
    const month = String(now.getMonth() + 1).padStart(2, "0");
    const day = String(now.getDate()).padStart(2, "0");
    return `${now.getFullYear()}-${month}-${day}`;
  };

  function staticApi(path) {
    const url = new URL(path, window.location.origin);
    if (url.pathname === "/api/fields") return STATIC_DATA.fields;
    if (url.pathname === "/api/stats") return STATIC_DATA.stats;
    if (url.pathname === "/api/events") {
      const year = url.searchParams.get("year") || "";
      const field = url.searchParams.get("field") || "";
      const q = (url.searchParams.get("q") || "").toLowerCase();
      return STATIC_DATA.events.filter((event) => {
        if (year && event.date.slice(0, 4) !== year) return false;
        if (field && !event.fields.some((f) => String(f.id) === field)) return false;
        if (q) {
          const haystack = `${event.title} ${event.actor} ${event.why}`.toLowerCase();
          if (!haystack.includes(q)) return false;
        }
        return true;
      });
    }
    throw new Error("静态版为只读");
  }

  async function api(path, options = {}) {
    if (STATIC_DATA) {
      if (options.method && options.method !== "GET") throw new Error("静态版为只读");
      return staticApi(path);
    }
    const headers = options.body ? { "Content-Type": "application/json" } : undefined;
    const response = await fetch(path, { headers, ...options });
    if (!response.ok) {
      let detail = `请求失败（${response.status}）`;
      try {
        const data = await response.json();
        if (typeof data.detail === "string") detail = data.detail;
        else if (Array.isArray(data.detail)) detail = data.detail.map((item) => item.msg).join("；");
      } catch {
        /* 响应不是 JSON 时保留默认信息 */
      }
      throw new Error(detail);
    }
    return response.status === 204 ? null : response.json();
  }

  /* ---------- 渲染：统计 ---------- */

  function renderStats() {
    const total = state.stats.reduce((sum, row) => sum + row.total, 0);
    const years = state.stats.map((row) => row.year);
    const span = years.length ? `${years[0]}–${years[years.length - 1]}` : "—";
    const fieldCount = state.fields.length || "—";
    const max = Math.max(1, ...state.stats.map((row) => row.total));

    $("#stats").innerHTML = `
      <div class="stat-row">
        <div class="stat"><b>${total}</b><span>条事件</span></div>
        <div class="stat"><b>${fieldCount}</b><span>个领域</span></div>
        <div class="stat"><b>${span}</b><span>覆盖年份</span></div>
      </div>
      <div class="year-bars">
        ${state.stats.map((row, index) => {
          const height = Math.max(3, Math.round((row.total / max) * 30));
          const selected = row.year === state.year;
          const latest = !state.year && index === state.stats.length - 1;
          const cls = selected ? "yb active" : latest ? "yb latest" : "yb";
          return `<button type="button" class="${cls}" data-year="${row.year}" title="${row.year} 年 · ${row.total} 条" aria-label="筛选 ${row.year} 年" aria-pressed="${selected}">
            <i style="height:${height}px"></i><span>${row.year.slice(2)}</span>
          </button>`;
        }).join("")}
      </div>`;
  }

  function setYear(year) {
    state.year = year;
    renderStats();
    renderYearOptions();
    loadEvents();
  }

  function renderYearOptions() {
    const select = $("#year-filter");
    const options = state.stats
      .slice()
      .reverse()
      .map((row) => `<option value="${row.year}">${row.year} · ${row.total} 条</option>`)
      .join("");
    select.innerHTML = `<option value="">全部年份</option>${options}`;
    select.value = state.year;
  }

  function renderFieldFilter() {
    $("#field-filter").innerHTML = state.fields
      .map((field) => {
        const tagColor = FIELD_COLORS[field.name] || "#7a756b";
        return `<button type="button" class="chip" data-field="${field.id}" style="--tag:${tagColor}">${escapeHtml(field.name)}</button>`;
      })
      .join("");
    updateFieldFade();
  }

  // 窄屏下领域标签横向滚动：在还有隐藏内容的一侧显示渐隐提示
  function updateFieldFade() {
    const row = $("#field-filter");
    if (!row) return;
    const overflow = row.scrollWidth > row.clientWidth + 1;
    const atStart = row.scrollLeft <= 2;
    const atEnd = row.scrollLeft + row.clientWidth >= row.scrollWidth - 2;
    row.classList.toggle("fade-left", overflow && !atStart);
    row.classList.toggle("fade-right", overflow && !atEnd);
  }

  function renderFormFields() {
    $("#form-fields").innerHTML = state.fields
      .map(
        (field) =>
          `<label class="check"><input type="checkbox" name="fields" value="${field.id}"><span>${escapeHtml(field.name)}</span></label>`
      )
      .join("");
  }

  /* ---------- 渲染：时间线 ---------- */

  function renderTimeline(events) {
    const root = $("#timeline");
    const empty = $("#empty");
    if (!events.length) {
      root.innerHTML = "";
      empty.hidden = false;
      return;
    }
    empty.hidden = true;

    const groups = new Map();
    for (const event of events) {
      const year = event.date.slice(0, 4);
      if (!groups.has(year)) groups.set(year, []);
      groups.get(year).push(event);
    }

    root.innerHTML = [...groups.entries()]
      .map(
        ([year, list]) => `
      <section class="year">
        <header class="year-head">
          <h2>${year}</h2>
          <span>${list.length} 条</span>
        </header>
        <ol class="events">
          ${list.map(renderEvent).join("")}
        </ol>
      </section>`
      )
      .join("");
  }

  function renderEvent(event) {
    const [, month, day] = event.date.split("-");
    const color = (name) => FIELD_COLORS[name] || "#7a756b";
    const tags = event.fields
      .map((field) => `<span class="tag" style="--tag:${color(field.name)}">${escapeHtml(field.name)}</span>`)
      .join("");
    const source = safeUrl(event.source_url);
    const sourceLink = source
      ? `<a class="source" href="${escapeHtml(source)}" target="_blank" rel="noopener noreferrer">来源 ↗</a>`
      : "";

    return `
      <li class="event" data-id="${event.id}">
        <div class="when">
          <span class="md">${month}-${day}</span>
        </div>
        <div class="what">
          <h3>${escapeHtml(event.title)}</h3>
          <p class="why">${escapeHtml(event.why)}</p>
          <div class="meta">
            <span class="actor">${escapeHtml(event.actor)}</span>
            ${tags}
            ${sourceLink}
          </div>
        </div>
        <div class="actions">
          <button type="button" data-act="edit">编辑</button>
          <button type="button" data-act="del">删除</button>
        </div>
      </li>`;
  }

  /* ---------- 数据加载 ---------- */

  async function loadStats() {
    state.stats = await api("/api/stats");
    renderStats();
    renderYearOptions();
  }

  async function loadEvents() {
    const params = new URLSearchParams();
    if (state.year) params.set("year", state.year);
    if (state.field) params.set("field", state.field);
    if (state.q) params.set("q", state.q);
    const query = params.toString();
    state.events = await api(`/api/events${query ? `?${query}` : ""}`);
    renderTimeline(state.events);
  }

  /* ---------- 编辑器 ---------- */

  function showFormError(message) {
    const box = $("#form-error");
    box.textContent = message;
    box.hidden = !message;
  }

  function openEditor(event) {
    state.editingId = event ? event.id : null;
    const form = $("#editor-form");
    form.reset();
    showFormError("");

    $("#editor-heading").textContent = event ? "编辑事件" : "记录事件";

    if (event) {
      form.elements.date.value = event.date;
      form.elements.actor.value = event.actor;
      form.elements.title.value = event.title;
      form.elements.why.value = event.why;
      form.elements.source_url.value = event.source_url || "";
      const selected = new Set(event.fields.map((field) => field.id));
      form.querySelectorAll('input[name="fields"]').forEach((box) => {
        box.checked = selected.has(Number(box.value));
      });
    } else {
      form.elements.date.value = todayIso();
    }

    $("#editor").showModal();
    form.elements.actor.focus();
  }

  async function submitEditor(event) {
    event.preventDefault();
    const form = $("#editor-form");
    const payload = {
      date: form.elements.date.value,
      actor: form.elements.actor.value.trim(),
      title: form.elements.title.value.trim(),
      why: form.elements.why.value.trim(),
      source_url: form.elements.source_url.value.trim() || null,
      fields: [...form.querySelectorAll('input[name="fields"]:checked')].map((box) => Number(box.value)),
    };

    if (!payload.date || !payload.actor || !payload.title || !payload.why) {
      showFormError("请填写日期、主体、事件和判断理由。");
      return;
    }

    const saveButton = $("#save-btn");
    saveButton.disabled = true;
    try {
      if (state.editingId) {
        await api(`/api/events/${state.editingId}`, { method: "PUT", body: JSON.stringify(payload) });
      } else {
        await api("/api/events", { method: "POST", body: JSON.stringify(payload) });
      }
      $("#editor").close();
      await Promise.all([loadStats(), loadEvents()]);
    } catch (error) {
      showFormError(error.message);
    } finally {
      saveButton.disabled = false;
    }
  }

  async function handleTimelineClick(event) {
    const button = event.target.closest("button[data-act]");
    if (!button) return;
    const item = button.closest(".event");
    const id = Number(item.dataset.id);
    const target = state.events.find((row) => row.id === id);
    if (!target) return;

    if (button.dataset.act === "edit") {
      openEditor(target);
      return;
    }

    if (!confirm(`删除「${target.title}」？此操作不可撤销。`)) return;
    try {
      await api(`/api/events/${id}`, { method: "DELETE" });
      await Promise.all([loadStats(), loadEvents()]);
    } catch (error) {
      alert(error.message);
    }
  }

  /* ---------- 事件绑定 ---------- */

  function bind() {
    $("#field-filter").addEventListener("click", (event) => {
      const button = event.target.closest("button[data-field]");
      if (!button) return;
      state.field = state.field === button.dataset.field ? "" : button.dataset.field;
      [...event.currentTarget.children].forEach((child) => {
        child.classList.toggle("active", child.dataset.field === state.field);
      });
      loadEvents();
    });

    $("#year-filter").addEventListener("change", (event) => {
      setYear(event.target.value);
    });

    $("#stats").addEventListener("click", (event) => {
      const bar = event.target.closest("button.yb");
      if (!bar) return;
      const year = bar.dataset.year;
      setYear(state.year === year ? "" : year);
    });

    let searchTimer;
    $("#search").addEventListener("input", (event) => {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(() => {
        state.q = event.target.value.trim();
        loadEvents();
      }, 250);
    });

    $("#add-btn").addEventListener("click", () => openEditor(null));
    $("#cancel-btn").addEventListener("click", () => $("#editor").close());
    $("#editor-form").addEventListener("submit", submitEditor);
    $("#timeline").addEventListener("click", handleTimelineClick);

    $("#field-filter").addEventListener("scroll", updateFieldFade, { passive: true });
    window.addEventListener("resize", updateFieldFade);

    // 点击 dialog 的遮罩区域关闭
    $("#editor").addEventListener("click", (event) => {
      if (event.target === $("#editor")) $("#editor").close();
    });
  }

  /* ---------- 启动 ---------- */

  async function init() {
    bind();
    try {
      const [fields, stats] = await Promise.all([api("/api/fields"), api("/api/stats")]);
      state.fields = fields;
      state.stats = stats;
      renderStats();
      renderYearOptions();
      renderFieldFilter();
      renderFormFields();
      await loadEvents();
    } catch (error) {
      $("#timeline").innerHTML = `<p class="empty">加载失败：${escapeHtml(error.message)}</p>`;
    }
  }

  init();
})();
