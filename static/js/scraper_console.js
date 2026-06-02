const app = document.querySelector("#scraper-console");

const state = {
    loading: true,
    page: "dashboard",
    snapshot: null,
    error: "",
    form: {
        targetUrl: "https://shop.example.com/products",
        maxPages: 500,
        crawlDepth: 2,
        requestDelay: 0.8,
        useProxies: true,
        selectors: "title, price, availability, rating",
    },
};

const fmt = new Intl.NumberFormat("en-US");
const esc = (value) =>
    String(value ?? "")
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");

function csrfToken() {
    return document.cookie.split("; ").find((row) => row.startsWith("csrftoken="))?.split("=")[1] || "";
}

async function api(path, data) {
    const response = await fetch(path, {
        method: data ? "POST" : "GET",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken() },
        body: data ? JSON.stringify(data) : undefined,
    });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.error || "Request failed.");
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
        <div class="scraper-shell">
            <aside class="sidebar">
                <a class="back-home" href="/">CV</a>
                <div class="brand-block">
                    <span class="brand-chip">SC</span>
                    <div>
                        <strong>ScrapeCore</strong>
                        <span>Distributed extraction console</span>
                    </div>
                </div>
                <nav class="side-nav" aria-label="Scraper sections">
                    ${[
                        ["dashboard", "Dashboard"],
                        ["create", "Create Job"],
                        ["workers", "Workers"],
                        ["results", "Results"],
                        ["settings", "Settings"],
                    ]
                        .map(([key, label]) => `<button type="button" class="${state.page === key ? "active" : ""}" data-page="${key}">${label}</button>`)
                        .join("")}
                </nav>
            </aside>
            <main class="main-panel">${content}</main>
        </div>
    `;
}

function header(title, copy, action = "") {
    return `
        <header class="page-head">
            <div>
                <p class="eyebrow">Scraping control plane</p>
                <h1>${esc(title)}</h1>
                <p>${esc(copy)}</p>
            </div>
            ${action ? `<div class="head-actions">${action}</div>` : ""}
        </header>
    `;
}

function metrics() {
    const stats = state.snapshot.stats;
    return `
        <section class="metric-grid">
            ${[
                ["Running jobs", stats.runningJobs, "Active crawls"],
                ["Completed jobs", stats.completedJobs, "Finished exports"],
                ["Pages scraped", fmt.format(stats.pagesScraped), "Indexed pages"],
                ["Failed pages", stats.failedPages, "Retry candidates"],
                ["Active workers", stats.activeWorkers, "Healthy consumers"],
            ]
                .map(([label, value, detail]) => `
                    <article class="metric-card">
                        <span>${esc(label)}</span>
                        <strong>${esc(value)}</strong>
                        <small>${esc(detail)}</small>
                    </article>`)
                .join("")}
        </section>
    `;
}

function jobRows() {
    return `
        <div class="job-list">
            ${state.snapshot.jobs
                .map((job) => `
                    <article class="job-card ${job.status}">
                        <div>
                            <strong>${esc(job.targetUrl)}</strong>
                            <span>${esc(job.status)} | depth ${job.crawlDepth} | delay ${job.requestDelay}s</span>
                        </div>
                        <div class="progress"><i style="width:${job.progress}%"></i></div>
                        <small>${job.pagesScraped}/${job.maxPages} pages | ${job.failedPages} retries</small>
                    </article>`)
                .join("")}
        </div>
    `;
}

function logsPanel() {
    return `
        <section class="panel">
            <div class="panel-head">
                <h2>Live extraction log</h2>
                <span>${state.snapshot.logs.length} events</span>
            </div>
            <div class="log-list">
                ${state.snapshot.logs
                    .map((log) => `
                        <article class="${log.level}">
                            <span>${esc(log.createdAt)}</span>
                            <strong>${esc(log.worker || "system")}</strong>
                            <p>${esc(log.message)}</p>
                        </article>`)
                    .join("")}
            </div>
        </section>
    `;
}

function dashboard() {
    return shell(`
        ${header("Distributed scraper dashboard", "A Django-served control center for queue health, worker state, extraction progress, logs, and export-ready results.", `<button class="primary-btn" type="button" data-advance>Advance jobs</button>`)}
        ${metrics()}
        <section class="dashboard-grid">
            <section class="panel">
                <div class="panel-head">
                    <h2>Queue status</h2>
                    <span>${state.snapshot.queue.paused ? "Paused" : "Accepting work"}</span>
                </div>
                <div class="queue-grid">
                    ${[
                        ["Queue length", state.snapshot.queue.queueLength],
                        ["Pending tasks", state.snapshot.queue.pendingTasks],
                        ["Retries", state.snapshot.queue.retries],
                    ].map(([label, value]) => `<article><span>${esc(label)}</span><strong>${fmt.format(value)}</strong></article>`).join("")}
                </div>
            </section>
            ${logsPanel()}
        </section>
        <section class="panel">
            <div class="panel-head">
                <h2>Recent jobs</h2>
                <button class="ghost-btn" type="button" data-page="create">New job</button>
            </div>
            ${jobRows()}
        </section>
    `);
}

function createPage() {
    return shell(`
        ${header("Create scraping job", "Configure crawl scope, selectors, politeness delay, and proxy behavior from a backend-backed job form.")}
        <form class="panel create-form" data-create-form>
            <label><span>Target URL</span><input name="targetUrl" value="${esc(state.form.targetUrl)}"></label>
            <div class="form-grid">
                <label><span>Max pages</span><input name="maxPages" type="number" min="10" value="${state.form.maxPages}"></label>
                <label><span>Crawl depth</span><input name="crawlDepth" type="number" min="1" max="5" value="${state.form.crawlDepth}"></label>
                <label><span>Request delay</span><input name="requestDelay" type="number" step="0.1" min="0.2" value="${state.form.requestDelay}"></label>
            </div>
            <label><span>Extraction selectors</span><textarea name="selectors">${esc(state.form.selectors)}</textarea></label>
            <label class="check-row"><input name="useProxies" type="checkbox" ${state.form.useProxies ? "checked" : ""}><span>Enable proxy rotation</span></label>
            ${state.error ? `<p class="error-box">${esc(state.error)}</p>` : ""}
            <button class="primary-btn wide" type="submit">Queue scraping job</button>
        </form>
    `);
}

function workersPage() {
    return shell(`
        ${header("Worker fleet", "Monitor distributed consumers, heartbeats, worker throughput, and degraded proxy infrastructure.")}
        <section class="worker-grid">
            ${state.snapshot.workers
                .map((worker) => `
                    <article class="panel worker-card ${worker.status}">
                        <span class="pulse ${worker.status}"></span>
                        <strong>${esc(worker.name)}</strong>
                        <p>${esc(worker.status)} | ${worker.pagesPerMinute} pages/min</p>
                        <small>Heartbeat ${esc(worker.lastHeartbeat)}</small>
                    </article>`)
                .join("")}
        </section>
    `);
}

function resultsPage() {
    return shell(`
        ${header("Results explorer", "Review extracted records in a recruiter-friendly table with CSV-ready fields and searchable metadata.")}
        <section class="panel">
            <div class="panel-head">
                <h2>Extracted data</h2>
                <span>${state.snapshot.results.length} records</span>
            </div>
            <div class="result-table">
                ${state.snapshot.results
                    .map((row) => `
                    <article>
                        <strong>${esc(row.title)}</strong>
                        <span>${esc(row.url)}</span>
                        <em>${esc(row.price || "metadata")}</em>
                    </article>`)
                    .join("")}
            </div>
        </section>
    `);
}

function settingsPage() {
    return shell(`
        ${header("Crawler settings", "Production controls that keep scraping respectful, observable, and failure-tolerant.")}
        <section class="settings-grid">
            ${[
                ["Rate limiting", "Per-domain request delays protect target infrastructure and reduce ban risk."],
                ["Proxy rotation", "Worker traffic can be routed through healthy proxy pools with degradation alerts."],
                ["Retry policy", "Failed URLs move into a retry queue and remain visible for inspection."],
                ["Export pipeline", "Results are normalized for CSV export and downstream analytics."],
            ].map(([title, copy]) => `<article class="panel"><strong>${esc(title)}</strong><p>${esc(copy)}</p></article>`).join("")}
        </section>
    `);
}

function render() {
    if (state.loading) {
        app.innerHTML = `<main class="loading"><strong>Loading scraper command center...</strong></main>`;
        return;
    }
    if (!state.snapshot) {
        app.innerHTML = `<main class="loading"><strong>${esc(state.error || "Could not load scraper console.")}</strong></main>`;
        return;
    }
    if (state.page === "create") app.innerHTML = createPage();
    else if (state.page === "workers") app.innerHTML = workersPage();
    else if (state.page === "results") app.innerHTML = resultsPage();
    else if (state.page === "settings") app.innerHTML = settingsPage();
    else app.innerHTML = dashboard();
}

async function createJob(form) {
    const data = Object.fromEntries(new FormData(form).entries());
    const payload = {
        targetUrl: data.targetUrl,
        maxPages: Number(data.maxPages),
        crawlDepth: Number(data.crawlDepth),
        requestDelay: Number(data.requestDelay),
        useProxies: data.useProxies === "on",
        selectors: String(data.selectors || "").split(",").map((item) => item.trim()).filter(Boolean),
    };
    state.form = { ...payload, selectors: String(data.selectors || "") };
    try {
        setSnapshot(await api("api/jobs/create/", payload));
        state.page = "dashboard";
        state.error = "";
    } catch (error) {
        state.error = error.message;
    }
    render();
}

document.addEventListener("click", async (event) => {
    const pageButton = event.target.closest("[data-page]");
    if (pageButton) {
        state.page = pageButton.dataset.page;
        render();
        return;
    }
    if (event.target.closest("[data-advance]")) {
        setSnapshot(await api("api/jobs/advance/", {}));
        render();
    }
});

document.addEventListener("submit", (event) => {
    const form = event.target.closest("[data-create-form]");
    if (!form) return;
    event.preventDefault();
    createJob(form);
});

setInterval(async () => {
    if (document.hidden || !state.snapshot) return;
    try {
        setSnapshot(await api("api/jobs/advance/", {}));
        render();
    } catch (error) {
        state.error = error.message;
    }
}, 12000);

loadState();
