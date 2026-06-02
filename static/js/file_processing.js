const app = document.querySelector("#file-processing-app");

const state = {
    loading: true,
    snapshot: null,
    page: "upload",
    error: "",
    latestUpload: null,
    share: null,
    uploadForm: {
        name: "launch-demo.mp4",
        mimeType: "video/mp4",
        size: 96 * 1024 * 1024,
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
    if (!response.ok) throw new Error(payload.error || payload.detail || "Request failed.");
    return payload;
}

function prettyBytes(bytes) {
    const value = Number(bytes || 0);
    if (value >= 1024 ** 3) return `${(value / 1024 ** 3).toFixed(2)} GB`;
    if (value >= 1024 ** 2) return `${(value / 1024 ** 2).toFixed(1)} MB`;
    if (value >= 1024) return `${(value / 1024).toFixed(1)} KB`;
    return `${value} B`;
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
        <div class="cloud-shell">
            <aside class="sidebar">
                <a class="back-home" href="/">CV</a>
                <div class="brand-block">
                    <span class="brand-chip">FP</span>
                    <div>
                        <strong>FilePulse</strong>
                        <span>Secure media pipeline</span>
                    </div>
                </div>
                <nav class="side-nav" aria-label="File processing sections">
                    ${[
                        ["upload", "Upload"],
                        ["library", "Library"],
                        ["queue", "Queue"],
                        ["share", "Secure Share"],
                        ["analytics", "Analytics"],
                    ]
                        .map(
                            ([key, label]) =>
                                `<button type="button" class="${state.page === key ? "active" : ""}" data-page="${key}">${label}</button>`
                        )
                        .join("")}
                </nav>
            </aside>
            <main class="main-panel">${content}</main>
        </div>
    `;
}

function header(title, copy, actions = "none") {
    const actionHtml =
        actions === "process"
            ? `<div class="head-actions">
                <button type="button" class="ghost-btn" data-refresh>Sync status</button>
                <button type="button" class="primary-btn" data-process>Process queue</button>
            </div>`
            : actions === "upload"
                ? `<div class="head-actions"><button type="button" class="ghost-btn" data-page="queue">View queue</button></div>`
                : "";
    return `
        <header class="page-head">
            <div>
                <p class="eyebrow">Cloud upload pipeline</p>
                <h1>${esc(title)}</h1>
                <p>${esc(copy)}</p>
            </div>
            ${actionHtml}
        </header>
    `;
}

function metrics() {
    const metrics = state.snapshot.metrics;
    return `
        <section class="metric-grid" aria-label="Storage metrics">
            ${[
                ["Total files", metrics.totalFiles, "Objects tracked"],
                ["Ready files", metrics.readyFiles, "Available to share"],
                ["Queued jobs", metrics.queuedJobs, "Worker backlog"],
                ["Storage", prettyBytes(metrics.storageBytes), "Raw object size"],
                ["Savings", prettyBytes(metrics.compressionSavingsBytes), "Compression estimate"],
                ["Share links", metrics.activeShareLinks, "Active secure URLs"],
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

function chunkMap(file) {
    if (!file) {
        return `<div class="chunk-grid empty"><span>Create an upload session to visualize chunk flow.</span></div>`;
    }
    const chunks = Array.from({ length: file.chunkCount }, (_, index) => index < file.completedChunks);
    return `
        <div class="chunk-grid">
            ${chunks.map((done, index) => `<span class="${done ? "done" : ""}" title="Chunk ${index + 1}"></span>`).join("")}
        </div>
    `;
}

function uploadPage() {
    const latest = state.latestUpload?.file || state.latestUpload || state.snapshot.files[0];
    return shell(`
        ${header("Upload dashboard", "Create presigned upload sessions, stream files as chunks, validate content, and enqueue processing without routing large files through Django.", "upload")}
        ${metrics()}
        <section class="upload-grid">
            <form class="panel upload-panel" data-upload-form>
                <label>
                    <span>File name</span>
                    <input name="name" value="${esc(state.uploadForm.name)}" autocomplete="off">
                </label>
                <label>
                    <span>MIME type</span>
                    <select name="mimeType">
                        ${["video/mp4", "image/webp", "image/png", "image/jpeg", "application/pdf"]
                            .map((mime) => `<option value="${mime}" ${state.uploadForm.mimeType === mime ? "selected" : ""}>${mime}</option>`)
                            .join("")}
                    </select>
                </label>
                <label>
                    <span>Size in MB</span>
                    <input name="sizeMb" type="number" min="1" max="2048" value="${Math.round(state.uploadForm.size / 1024 / 1024)}">
                </label>
                ${state.error ? `<p class="error-box">${esc(state.error)}</p>` : ""}
                <button class="primary-btn wide" type="submit">Create presigned session</button>
                ${
                    state.latestUpload
                        ? `<button class="ghost-btn wide" type="button" data-send-chunks="${state.latestUpload.uploadId}">Send all chunks</button>`
                        : ""
                }
            </form>
            <section class="panel">
                <div class="panel-head">
                    <h2>Chunk upload visualization</h2>
                    <span>${latest ? `${latest.completedChunks}/${latest.chunkCount}` : "0/0"}</span>
                </div>
                ${chunkMap(latest)}
                ${
                    state.latestUpload
                        ? `<div class="presign-box">
                            <span>Upload URL</span>
                            <code>${esc(state.latestUpload.uploadUrl)}</code>
                            <span>Object key</span>
                            <code>${esc(state.latestUpload.fileKey)}</code>
                        </div>`
                        : ""
                }
            </section>
        </section>
    `);
}

function fileCard(file) {
    const meta = file.metadata;
    return `
        <article class="file-card">
            <div class="file-preview ${file.mimeType.startsWith("video") ? "video" : file.mimeType.startsWith("image") ? "image" : "doc"}">
                <span>${file.mimeType.startsWith("video") ? "VID" : file.mimeType.startsWith("image") ? "IMG" : "DOC"}</span>
            </div>
            <div class="file-body">
                <div>
                    <strong>${esc(file.name)}</strong>
                    <span class="status ${file.status}">${esc(file.status)}</span>
                </div>
                <p>${esc(file.storageKey)}</p>
                <dl>
                    <div><dt>Size</dt><dd>${prettyBytes(file.size)}</dd></div>
                    <div><dt>Codec</dt><dd>${esc(meta?.codec || "pending")}</dd></div>
                    <div><dt>Dimensions</dt><dd>${meta?.width ? `${meta.width}x${meta.height}` : "pending"}</dd></div>
                    <div><dt>Compression</dt><dd>${meta?.compressionRatio ?? "pending"}</dd></div>
                </dl>
                ${file.status === "ready" ? `<button type="button" class="ghost-btn" data-share-file="${file.id}">Create secure link</button>` : ""}
            </div>
        </article>
    `;
}

function libraryPage() {
    return shell(`
        ${header("File library", "Searchable media inventory with metadata, status, preview surfaces, and secure sharing controls.")}
        ${metrics()}
        <section class="file-grid">
            ${state.snapshot.files.map(fileCard).join("")}
        </section>
    `);
}

function queuePage() {
    return shell(`
        ${header("Processing queue monitor", "Watch FFmpeg-style compression, thumbnail, virus scan, and metadata jobs move through the worker pool.", "process")}
        <section class="panel">
            <div class="panel-head">
                <h2>Worker queue</h2>
                <span>${state.snapshot.jobs.length} tracked jobs</span>
            </div>
            <div class="job-list">
                ${state.snapshot.jobs
                    .map(
                        (job) => `
                        <article class="job-card ${job.status}">
                            <div>
                                <strong>${esc(job.jobType)}</strong>
                                <span>${esc(job.fileName)} | ${esc(job.workerName || "waiting")}</span>
                            </div>
                            <div class="progress"><i style="width:${job.progress}%"></i></div>
                            <small>${esc(job.status)} | position ${job.queuePosition} | attempts ${job.attempts}</small>
                        </article>`
                    )
                    .join("")}
            </div>
        </section>
    `);
}

function sharePage() {
    const readyFiles = state.snapshot.files.filter((file) => file.status === "ready");
    return shell(`
        ${header("Secure share", "Create temporary signed links with expiration, password protection hooks, and audit-friendly access logs.")}
        <section class="share-grid">
            <section class="panel">
                <div class="panel-head">
                    <h2>Ready files</h2>
                    <span>${readyFiles.length} shareable</span>
                </div>
                <div class="share-list">
                    ${readyFiles
                        .map(
                            (file) => `
                            <article>
                                <div>
                                    <strong>${esc(file.name)}</strong>
                                    <span>${prettyBytes(file.size)} | ${esc(file.mimeType)}</span>
                                </div>
                                <button type="button" class="primary-btn" data-share-file="${file.id}">Sign URL</button>
                            </article>`
                        )
                        .join("")}
                </div>
            </section>
            <section class="panel">
                <div class="panel-head">
                    <h2>Latest signed link</h2>
                    <span>Temporary access</span>
                </div>
                ${
                    state.share
                        ? `<div class="signed-link">
                            <span>URL</span>
                            <code>${esc(state.share.url)}</code>
                            <span>Expires</span>
                            <strong>${esc(state.share.expiresAt)}</strong>
                            <span>Limit</span>
                            <strong>${state.share.downloads}/${state.share.maxDownloads} downloads</strong>
                        </div>`
                        : `<p class="panel-copy">Create a signed link from any ready file.</p>`
                }
            </section>
        </section>
    `);
}

function analyticsPage() {
    const mimeEntries = Object.entries(state.snapshot.mimeTypes);
    const max = Math.max(1, ...mimeEntries.map(([, count]) => count));
    return shell(`
        ${header("Admin analytics", "Storage, bandwidth, compression savings, file type distribution, and active-user style operational metrics.")}
        ${metrics()}
        <section class="panel">
            <div class="panel-head">
                <h2>File type distribution</h2>
                <span>Library composition</span>
            </div>
            ${mimeEntries
                .map(
                    ([mime, count]) => `
                    <div class="bar-row">
                        <span>${esc(mime)}</span>
                        <div class="bar-track"><i style="width:${(count / max) * 100}%"></i></div>
                        <strong>${count}</strong>
                    </div>`
                )
                .join("")}
        </section>
        <section class="panel">
            <div class="panel-head">
                <h2>Architecture note</h2>
                <span>Backend-first</span>
            </div>
            <p class="panel-copy">The Django backend models S3-style object keys, presigned session generation, upload chunks, security validation, FFmpeg/Pillow-style processing jobs, metadata extraction, signed URLs, and immutable audit trails.</p>
        </section>
    `);
}

function render() {
    if (state.loading) {
        app.innerHTML = `<main class="loading"><strong>Starting secure file pipeline...</strong></main>`;
        return;
    }
    if (!state.snapshot) {
        app.innerHTML = `<main class="loading"><strong>${esc(state.error || "Could not load file pipeline.")}</strong></main>`;
        return;
    }
    if (state.page === "library") app.innerHTML = libraryPage();
    else if (state.page === "queue") app.innerHTML = queuePage();
    else if (state.page === "share") app.innerHTML = sharePage();
    else if (state.page === "analytics") app.innerHTML = analyticsPage();
    else app.innerHTML = uploadPage();
}

async function createUpload(form) {
    const data = Object.fromEntries(new FormData(form).entries());
    const sizeMb = Math.max(1, Number(data.sizeMb || 1));
    state.uploadForm = {
        name: data.name,
        mimeType: data.mimeType,
        size: sizeMb * 1024 * 1024,
    };
    try {
        const payload = await api("api/uploads/session/", {
            name: state.uploadForm.name,
            mimeType: state.uploadForm.mimeType,
            size: state.uploadForm.size,
        });
        state.latestUpload = payload.upload;
        setSnapshot(payload);
        state.error = "";
    } catch (error) {
        state.error = error.message;
    }
    render();
}

async function sendAllChunks(uploadId) {
    const upload = state.latestUpload;
    if (!upload) return;
    for (let index = 0; index < upload.chunkCount; index += 1) {
        const payload = await api(`api/uploads/${uploadId}/chunks/`, {
            index,
            size: upload.chunkSize,
        });
        state.latestUpload.file = payload.file;
        setSnapshot(payload);
        render();
    }
}

async function processQueue() {
    setSnapshot(await api("api/process/", { limit: 2 }));
    render();
}

async function createShare(fileId) {
    const payload = await api(`api/files/${fileId}/share/`, {
        expiresMinutes: 120,
        maxDownloads: 12,
    });
    state.share = payload.share;
    setSnapshot(payload);
    state.page = "share";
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

    if (event.target.closest("[data-process]")) {
        await processQueue();
        return;
    }

    const chunkButton = event.target.closest("[data-send-chunks]");
    if (chunkButton) {
        await sendAllChunks(chunkButton.dataset.sendChunks);
        return;
    }

    const shareButton = event.target.closest("[data-share-file]");
    if (shareButton) {
        await createShare(shareButton.dataset.shareFile);
    }
});

document.addEventListener("submit", (event) => {
    const form = event.target.closest("[data-upload-form]");
    if (!form) return;
    event.preventDefault();
    createUpload(form);
});

setInterval(async () => {
    if (document.hidden || !state.snapshot) return;
    try {
        if (["upload", "library", "queue"].includes(state.page)) {
            await processQueue();
        } else {
            state.snapshot = await api("api/state/");
            render();
        }
    } catch (error) {
        state.error = error.message;
    }
}, 10000);

loadState();
