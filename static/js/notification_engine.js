const app = document.querySelector("#notification-app");

const state = {
    loading: true,
    snapshot: null,
    page: "dashboard",
    sending: false,
    error: "",
    form: {
        eventType: "order_shipped",
        channel: "auto",
        recipient: "customer@example.com",
        priority: 8,
        payload: JSON.stringify(
            {
                first_name: "Stephen",
                order_id: "AT-92822",
                tracking_id: "TRX-92822",
                country: "NG",
            },
            null,
            2
        ),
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
    return (
        document.cookie
            .split("; ")
            .find((row) => row.startsWith("csrftoken="))
            ?.split("=")[1] || ""
    );
}

async function api(path, data) {
    const response = await fetch(path, {
        method: data ? "POST" : "GET",
        credentials: "same-origin",
        headers: {
            "Content-Type": "application/json",
            "X-CSRFToken": csrfToken(),
        },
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

function statusTone(status) {
    if (status === "sent") return "good";
    if (status === "retrying" || status === "queued") return "warn";
    if (status === "dead_letter" || status === "failed") return "bad";
    return "idle";
}

function shell(content) {
    return `
        <div class="ops-shell">
            <aside class="sidebar">
                <a class="back-home" href="/">CV</a>
                <div class="brand-block">
                    <span class="brand-chip">NQ</span>
                    <div>
                        <strong>NotifyQ</strong>
                        <span>Event-driven operations</span>
                    </div>
                </div>
                <nav class="side-nav" aria-label="Notification sections">
                    ${[
                        ["dashboard", "Mission Control"],
                        ["composer", "Composer"],
                        ["stream", "Event Stream"],
                        ["analytics", "Analytics"],
                        ["access", "Access"],
                    ]
                        .map(
                            ([key, label]) =>
                                `<button type="button" class="${state.page === key ? "active" : ""}" data-page="${key}">${label}</button>`
                        )
                        .join("")}
                </nav>
            </aside>
            <main class="main-panel">
                ${content}
            </main>
        </div>
    `;
}

function header(title, copy, actions = "none") {
    const tenant = state.snapshot?.tenant;
    const actionHtml =
        actions === "ops"
            ? `<div class="head-actions">
                <button type="button" class="ghost-btn" data-refresh>Sync metrics</button>
                <button type="button" class="primary-btn" data-worker-tick>Process queue</button>
            </div>`
            : actions === "composer"
                ? `<div class="head-actions"><button type="button" class="ghost-btn" data-page="stream">View stream</button></div>`
                : "";
    return `
        <header class="page-head">
            <div>
                <p class="eyebrow">Tenant: ${esc(tenant?.name || "loading")}</p>
                <h1>${esc(title)}</h1>
                <p>${esc(copy)}</p>
            </div>
            ${actionHtml}
        </header>
    `;
}

function metricCards() {
    const metrics = state.snapshot.metrics;
    return `
        <section class="metric-grid" aria-label="Notification metrics">
            ${[
                ["Total sent", metrics.sent, "Delivered messages"],
                ["Queue throughput", `${fmt.format(metrics.throughput)}/s`, "Kafka-style ingress"],
                ["Retry queue", metrics.retrying, "Backoff pipeline"],
                ["Dead letters", metrics.deadLetter, "Needs inspection"],
                ["Delivery rate", `${metrics.deliveryRate}%`, "Successful dispatch"],
                ["Avg latency", `${metrics.avgLatencyMs}ms`, "Provider round-trip"],
            ]
                .map(
                    ([label, value, detail]) => `
                    <article class="metric-card">
                        <span>${esc(label)}</span>
                        <strong>${esc(value)}</strong>
                        <small>${esc(detail)}</small>
                    </article>`
                )
                .join("")}
        </section>
    `;
}

function channelBars() {
    const channels = state.snapshot.channels;
    const max = Math.max(1, channels.email, channels.sms, channels.push);
    return `
        <section class="panel">
            <div class="panel-head">
                <h2>Channel distribution</h2>
                <span>Live aggregation</span>
            </div>
            ${Object.entries(channels)
                .map(
                    ([channel, count]) => `
                    <div class="bar-row">
                        <span>${esc(channel)}</span>
                        <div class="bar-track"><i style="width:${(count / max) * 100}%"></i></div>
                        <strong>${fmt.format(count)}</strong>
                    </div>`
                )
                .join("")}
        </section>
    `;
}

function topicMonitor() {
    return `
        <section class="panel">
            <div class="panel-head">
                <h2>Kafka topic monitor</h2>
                <span>Lag, depth, and throughput</span>
            </div>
            <div class="topic-table">
                ${state.snapshot.topics
                    .map(
                        (topic) => `
                        <article>
                            <span>${esc(topic.name)}</span>
                            <strong>${fmt.format(topic.throughput)}/s</strong>
                            <small>depth ${topic.depth} | lag ${topic.lag}</small>
                        </article>`
                    )
                    .join("")}
            </div>
        </section>
    `;
}

function workerHealth() {
    return `
        <section class="panel">
            <div class="panel-head">
                <h2>Worker health</h2>
                <span>Consumers</span>
            </div>
            <div class="worker-list">
                ${state.snapshot.workers
                    .map(
                        (worker) => `
                        <article>
                            <span class="pulse ${worker.status}"></span>
                            <div>
                                <strong>${esc(worker.name)}</strong>
                                <small>${esc(worker.status)} | processed ${fmt.format(worker.processed)} | lag ${worker.lag}</small>
                            </div>
                        </article>`
                    )
                    .join("")}
            </div>
        </section>
    `;
}

function eventList(limit = 12) {
    return `
        <section class="panel event-panel">
            <div class="panel-head">
                <h2>Live event stream</h2>
                <span>${state.snapshot.events.length} recent events</span>
            </div>
            <div class="event-list">
                ${state.snapshot.events
                    .slice(0, limit)
                    .map(
                        (event) => `
                        <article class="event-tile ${statusTone(event.status)}">
                            <div>
                                <strong>${esc(event.eventType)}</strong>
                                <span>${esc(event.topic)} p${event.partition} #${event.offset}</span>
                            </div>
                            <div>
                                <small>${esc(event.channel)} -> ${esc(event.recipient)}</small>
                                <span class="status">${esc(event.status)}</span>
                            </div>
                            <div class="tile-actions">
                                <button type="button" data-replay="${event.id}">Replay</button>
                                ${
                                    event.status === "dead_letter" || event.status === "retrying" || event.status === "failed"
                                        ? `<button type="button" data-retry="${event.id}">Retry</button>`
                                        : ""
                                }
                            </div>
                        </article>`
                    )
                    .join("")}
            </div>
        </section>
    `;
}

function dashboard() {
    return shell(`
        ${header("Notification mission control", "A compact operations tower for async delivery, worker health, retry pressure, and Kafka-style topic flow.", "ops")}
        ${metricCards()}
        <div class="two-column">
            ${channelBars()}
            ${workerHealth()}
        </div>
        ${topicMonitor()}
        ${eventList(8)}
    `);
}

function composer() {
    const templates = state.snapshot.templates || [];
    return shell(`
        ${header("Campaign composer", "Render templates, choose priority, route through the rules engine, and publish into the notification pipeline.", "composer")}
        <section class="composer-grid">
            <form class="panel composer-panel" data-compose-form>
                <label>
                    <span>Event type</span>
                    <input name="eventType" value="${esc(state.form.eventType)}" autocomplete="off">
                </label>
                <label>
                    <span>Channel</span>
                    <select name="channel">
                        ${["auto", "email", "sms", "push"].map((channel) => `<option value="${channel}" ${state.form.channel === channel ? "selected" : ""}>${channel}</option>`).join("")}
                    </select>
                </label>
                <label>
                    <span>Recipient</span>
                    <input name="recipient" value="${esc(state.form.recipient)}" autocomplete="off">
                </label>
                <label>
                    <span>Priority</span>
                    <input name="priority" type="range" min="1" max="10" value="${esc(state.form.priority)}">
                </label>
                <label>
                    <span>Payload JSON</span>
                    <textarea name="payload" spellcheck="false">${esc(state.form.payload)}</textarea>
                </label>
                ${state.error ? `<p class="error-box">${esc(state.error)}</p>` : ""}
                <button class="primary-btn wide" type="submit">${state.sending ? "Publishing..." : "Publish notification"}</button>
            </form>
            <section class="panel preview-panel">
                <div class="panel-head">
                    <h2>Template preview</h2>
                    <span>${templates.length} active templates</span>
                </div>
                ${templates
                    .map(
                        (template) => `
                        <article class="template-card">
                            <span>${esc(template.channel)} v${template.version}</span>
                            <strong>${esc(template.name)}</strong>
                            <p>${esc(template.body)}</p>
                        </article>`
                    )
                    .join("")}
            </section>
        </section>
    `);
}

function stream() {
    return shell(`
        ${header("Event stream monitor", "Inspect partitions, offsets, delivery state, retry movement, and replay controls from one live feed.", "ops")}
        ${topicMonitor()}
        ${eventList(25)}
    `);
}

function analytics() {
    const metrics = state.snapshot.metrics;
    return shell(`
        ${header("Analytics", "Operational metrics for delivery quality, traffic shape, and provider health.")}
        ${metricCards()}
        <section class="panel heat-panel">
            <div class="panel-head">
                <h2>Regional delivery heatmap</h2>
                <span>Demo aggregation</span>
            </div>
            <div class="heat-grid">
                ${[
                    ["Lagos", 86],
                    ["London", 62],
                    ["New York", 74],
                    ["Toronto", 48],
                    ["Berlin", 53],
                    ["Singapore", 79],
                ]
                    .map(([city, score]) => `<article style="--heat:${(score / 100).toFixed(2)}"><strong>${city}</strong><span>${score}%</span></article>`)
                    .join("")}
            </div>
        </section>
        <section class="panel">
            <div class="panel-head">
                <h2>Quality summary</h2>
                <span>Error rate ${metrics.errorRate}%</span>
            </div>
            <p class="panel-copy">The backend stores delivery logs, latency, provider responses, correlation IDs, retry attempts, and dead-letter state so the dashboard can be rebuilt from durable events instead of browser-only state.</p>
        </section>
    `);
}

function access() {
    return shell(`
        ${header("Identity, RBAC, and webhooks", "The app includes tenant-scoped API keys, hashed webhook signing secrets, and role-oriented operational screens.")}
        <section class="access-grid">
            ${[
                ["Super Admin", "Tenant controls, API key rotation, replay permissions"],
                ["Notification Manager", "Campaign authoring, throttling, retry policy visibility"],
                ["Analyst", "Read-only analytics, delivery health, regional reports"],
                ["Developer", "Webhook configuration, topic diagnostics, event replay"],
            ]
                .map(
                    ([role, detail]) => `
                    <article class="panel role-card">
                        <strong>${esc(role)}</strong>
                        <p>${esc(detail)}</p>
                    </article>`
                )
                .join("")}
        </section>
        <section class="panel">
            <div class="panel-head">
                <h2>Security posture</h2>
                <span>Backend-backed</span>
            </div>
            <p class="panel-copy">Request signatures, tenant isolation, idempotency keys, audit logs, and encrypted-secret placeholders are represented in the Django data model so the system reads like production infrastructure, not a static dashboard.</p>
        </section>
    `);
}

function render() {
    if (state.loading) {
        app.innerHTML = `<main class="loading"><strong>Booting notification control plane...</strong></main>`;
        return;
    }
    if (!state.snapshot) {
        app.innerHTML = `<main class="loading"><strong>${esc(state.error || "Could not load notification engine.")}</strong></main>`;
        return;
    }
    if (state.page === "composer") app.innerHTML = composer();
    else if (state.page === "stream") app.innerHTML = stream();
    else if (state.page === "analytics") app.innerHTML = analytics();
    else if (state.page === "access") app.innerHTML = access();
    else app.innerHTML = dashboard();
}

async function submitComposer(form) {
    const data = Object.fromEntries(new FormData(form).entries());
    try {
        data.priority = Number(data.priority || 5);
        data.payload = JSON.parse(data.payload || "{}");
    } catch (error) {
        state.error = "Payload must be valid JSON.";
        render();
        return;
    }
    state.form = {
        eventType: data.eventType,
        channel: data.channel,
        recipient: data.recipient,
        priority: data.priority,
        payload: JSON.stringify(data.payload, null, 2),
    };
    state.sending = true;
    state.error = "";
    render();
    try {
        setSnapshot(await api("api/notifications/send/", data));
        state.page = "stream";
    } catch (error) {
        state.error = error.message;
    }
    state.sending = false;
    render();
}

document.addEventListener("click", async (event) => {
    const pageButton = event.target.closest("[data-page]");
    if (pageButton) {
        state.page = pageButton.dataset.page;
        render();
        return;
    }

    if (event.target.closest("[data-refresh]")) {
        await loadState();
        return;
    }

    if (event.target.closest("[data-worker-tick]")) {
        setSnapshot(await api("api/workers/tick/", { limit: 6 }));
        render();
        return;
    }

    const retryButton = event.target.closest("[data-retry]");
    if (retryButton) {
        setSnapshot(await api(`api/events/${retryButton.dataset.retry}/retry/`, {}));
        render();
        return;
    }

    const replayButton = event.target.closest("[data-replay]");
    if (replayButton) {
        setSnapshot(await api(`api/events/${replayButton.dataset.replay}/replay/`, {}));
        render();
    }
});

document.addEventListener("submit", (event) => {
    const form = event.target.closest("[data-compose-form]");
    if (!form) return;
    event.preventDefault();
    submitComposer(form);
});

setInterval(async () => {
    if (document.hidden || !state.snapshot) return;
    try {
        if (state.page === "dashboard" || state.page === "stream") {
            setSnapshot(await api("api/workers/tick/", { limit: 2 }));
        } else {
            state.snapshot = await api("api/state/");
        }
        render();
    } catch (error) {
        state.error = error.message;
    }
}, 9000);

loadState();
