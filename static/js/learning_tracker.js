const app = document.querySelector("#learning-tracker");

const state = {
    loading: true,
    page: "dashboard",
    snapshot: null,
    error: "",
    draft: JSON.parse(localStorage.getItem("tracker-draft") || "{}"),
};

const esc = (value) => String(value ?? "").replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
const csrfToken = () => document.cookie.split("; ").find((row) => row.startsWith("csrftoken="))?.split("=")[1] || "";

async function api(path, data) {
    const response = await fetch(path, {
        method: data ? "POST" : "GET",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken() },
        body: data ? JSON.stringify(data) : undefined,
    });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.error || payload.detail || "Request failed.");
    return payload;
}

async function loadState() {
    try {
        state.snapshot = await api("api/state/");
        state.error = "";
    } catch (error) {
        state.error = error.message;
    }
    state.loading = false;
    render();
}

function setSnapshot(payload) {
    if (payload.snapshot) state.snapshot = payload.snapshot;
}

function shell(content) {
    return `
        <div class="tracker-shell">
            <aside class="sidebar">
                <a class="back-home" href="/">CV</a>
                <div class="brand-block"><span>LT</span><div><strong>Learning Tracker</strong><small>${esc(state.snapshot.user.rank)}</small></div></div>
                <nav>
                    ${[["dashboard", "Dashboard"], ["log", "Learning Log"], ["goals", "Goals"], ["analytics", "Analytics"], ["resources", "Resources"]]
                        .map(([key, label]) => `<button class="${state.page === key ? "active" : ""}" data-page="${key}">${label}</button>`).join("")}
                </nav>
            </aside>
            <main>${content}</main>
        </div>
    `;
}

function header(title, copy) {
    return `<header class="page-head"><p class="eyebrow">Developer learning OS</p><h1>${esc(title)}</h1><p>${esc(copy)}</p></header>`;
}

function metrics() {
    const m = state.snapshot.metrics;
    return `<section class="metric-grid">
        ${[
            ["Streak", `${m.streak} days`],
            ["Weekly hours", m.weeklyHours],
            ["Completed lessons", m.completedLessons],
            ["Goals done", m.completedGoals],
            ["Progress", `${m.progress}%`],
            ["XP", state.snapshot.user.xp],
        ].map(([label, value]) => `<article><span>${esc(label)}</span><strong>${esc(value)}</strong></article>`).join("")}
    </section>`;
}

function dashboard() {
    return shell(`${header("Dashboard", "Track streaks, weekly goals, completed lessons, coding hours, and backend-calculated progress.")}
        ${metrics()}
        <section class="two-col">
            <div class="panel"><h2>Recent sessions</h2>${sessionList(5)}</div>
            <div class="panel"><h2>Weekly goals</h2>${goalList()}</div>
        </section>
        <section class="panel pomodoro"><h2>Pomodoro timer</h2><strong data-timer>25:00</strong><button data-pomodoro>Start focus</button></section>`);
}

function sessionList(limit = 20) {
    return `<div class="session-list">${state.snapshot.sessions.slice(0, limit).map((s) => `<article><strong>${esc(s.title)}</strong><span>${esc(s.topic)} | ${s.durationMinutes} min | ${esc(s.difficulty)}</span></article>`).join("")}</div>`;
}

function goalList() {
    return `<div class="goal-list">${state.snapshot.goals.map((g) => `<article><label><input type="checkbox" ${g.completed ? "checked" : ""} data-goal="${g.id}"><span>${esc(g.title)}</span></label><small>${g.targetHours}h by ${g.deadline}</small></article>`).join("")}</div>`;
}

function logPage() {
    const d = state.draft;
    return shell(`${header("Learning Log", "Record completed study sessions with validation, draft autosave, notes, and backend persistence.")}
        <form class="panel log-form" data-session-form>
            <label>Title<input name="title" value="${esc(d.title || "")}"></label>
            <label>Topic<input name="topic" value="${esc(d.topic || "Django")}"></label>
            <label>Duration minutes<input name="durationMinutes" type="number" min="1" value="${esc(d.durationMinutes || 60)}"></label>
            <label>Difficulty<select name="difficulty"><option>easy</option><option selected>medium</option><option>hard</option></select></label>
            <label>Resource link<input name="resourceLink" value="${esc(d.resourceLink || "https://docs.djangoproject.com/")}"></label>
            <label>Notes<textarea name="notes" maxlength="500">${esc(d.notes || "")}</textarea><small data-count>${(d.notes || "").length}/500</small></label>
            ${state.error ? `<p class="error-box">${esc(state.error)}</p>` : ""}
            <button type="submit">Save session</button>
        </form>
        <section class="panel"><h2>History</h2>${sessionList()}</section>`);
}

function goalsPage() {
    return shell(`${header("Goal tracking", "Weekly goals are stored in Django and can be marked complete from the dashboard.")}
        <section class="panel">${goalList()}</section>`);
}

function analyticsPage() {
    const max = Math.max(1, ...state.snapshot.topics.map((t) => t.minutes));
    return shell(`${header("Analytics", "Backend aggregation powers study distribution, heatmap activity, streaks, and progress summaries.")}
        ${metrics()}
        <section class="panel"><h2>Topic distribution</h2>${state.snapshot.topics.map((t) => `<div class="bar"><span>${esc(t.topic)}</span><i style="width:${(t.minutes / max) * 100}%"></i><strong>${t.minutes}m</strong></div>`).join("")}</section>
        <section class="panel heatmap"><h2>Coding heatmap</h2>${state.snapshot.heatmap.map((d) => `<span style="opacity:${0.25 + d.count / 6}" title="${d.day}"></span>`).join("")}</section>`);
}

function resourcesPage() {
    return shell(`${header("Resource library", "Saved tutorials, docs, articles, and references grouped by category.")}
        <section class="resource-grid">${state.snapshot.resources.map((r) => `<article class="panel"><span>${esc(r.category)}</span><strong>${esc(r.title)}</strong><a href="${esc(r.url)}">${esc(r.url)}</a></article>`).join("")}</section>`);
}

function render() {
    if (state.loading) {
        app.innerHTML = `<main class="loading">Loading learning tracker...</main>`;
        return;
    }
    if (!state.snapshot) {
        app.innerHTML = `<main class="loading"><strong>${esc(state.error || "Could not load learning tracker.")}</strong></main>`;
        return;
    }
    if (state.page === "log") app.innerHTML = logPage();
    else if (state.page === "goals") app.innerHTML = goalsPage();
    else if (state.page === "analytics") app.innerHTML = analyticsPage();
    else if (state.page === "resources") app.innerHTML = resourcesPage();
    else app.innerHTML = dashboard();
}

document.addEventListener("click", async (event) => {
    const page = event.target.closest("[data-page]");
    if (page) {
        state.page = page.dataset.page;
        render();
        return;
    }
    const goal = event.target.closest("[data-goal]");
    if (goal) {
        setSnapshot(await api(`api/goals/${goal.dataset.goal}/toggle/`, {}));
        render();
        return;
    }
    if (event.target.closest("[data-pomodoro]")) {
        let seconds = 25 * 60;
        const node = document.querySelector("[data-timer]");
        const timer = setInterval(() => {
            seconds -= 1;
            node.textContent = `${String(Math.floor(seconds / 60)).padStart(2, "0")}:${String(seconds % 60).padStart(2, "0")}`;
            if (seconds <= 0) clearInterval(timer);
        }, 1000);
    }
});

document.addEventListener("input", (event) => {
    const form = event.target.closest("[data-session-form]");
    if (!form) return;
    state.draft = Object.fromEntries(new FormData(form).entries());
    localStorage.setItem("tracker-draft", JSON.stringify(state.draft));
    const count = form.querySelector("[data-count]");
    if (count) count.textContent = `${(state.draft.notes || "").length}/500`;
});

document.addEventListener("submit", async (event) => {
    const form = event.target.closest("[data-session-form]");
    if (!form) return;
    event.preventDefault();
    try {
        setSnapshot(await api("api/sessions/", Object.fromEntries(new FormData(form).entries())));
        state.error = "";
        state.draft = {};
        localStorage.removeItem("tracker-draft");
        state.page = "dashboard";
    } catch (error) {
        state.error = error.message;
    }
    render();
});

loadState();
