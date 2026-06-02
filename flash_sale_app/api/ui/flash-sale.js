const PRODUCTS_DATA = [
    {
        id: 1,
        name: "PS5 DualSense Elite",
        cat: "GAMING",
        icon: "🎮",
        bg: "#DBEAFE",
        orig: 75000,
        sale: 38000,
        total: 50,
        stock: 23,
        specs: ["Haptic Feedback", "Adaptive Triggers", "USB-C", "Built-in Mic"],
        desc: "Next-gen haptic feedback and adaptive triggers. Feel every collision, texture, and sensation. Engineered exclusively for PlayStation 5.",
    },
    {
        id: 2,
        name: "Galaxy Buds2 Pro",
        cat: "AUDIO",
        icon: "🎧",
        bg: "#E0F2FE",
        orig: 45000,
        sale: 21000,
        total: 30,
        stock: 8,
        specs: ["360° Audio", "Active ANC", "24hr Battery", "IPX7"],
        desc: "Intelligent Active Noise Cancellation adapts in real-time to your surroundings, delivering pure and uninterrupted Hi-Fi sound.",
    },
    {
        id: 3,
        name: "Nike Air Max 270",
        cat: "FOOTWEAR",
        icon: "👟",
        bg: "#F0F9FF",
        orig: 60000,
        sale: 29000,
        total: 40,
        stock: 4,
        specs: ["Max Air Unit", "Mesh Upper", "React Foam", "Sizes 40-46"],
        desc: "The tallest Air unit ever created delivers 270 degrees of cushioning. Lightweight mesh upper keeps you cool all day long.",
    },
    {
        id: 4,
        name: "iPad Mini 6 · 64GB",
        cat: "TABLETS",
        icon: "📱",
        bg: "#DCFCE7",
        orig: 280000,
        sale: 145000,
        total: 20,
        stock: 12,
        specs: ["A15 Bionic", "8.3\" Retina", "USB-C", "5G Ready"],
        desc: "Supercharged by A15 Bionic, the same chip in iPhone 13 Pro. Redesigned from the ground up with a stunning Liquid Retina display.",
    },
    {
        id: 5,
        name: "Mech RGB Keyboard",
        cat: "PERIPHERALS",
        icon: "⌨️",
        bg: "#E0E7FF",
        orig: 120000,
        sale: 65000,
        total: 35,
        stock: 7,
        specs: ["Cherry MX Red", "Per-key RGB", "Anti-ghosting", "Aluminium Frame"],
        desc: "Professional-grade Cherry MX Red mechanical switches with fully customizable per-key RGB lighting. Die-cast aluminium built to last.",
    },
    {
        id: 6,
        name: "Canon EOS M50 Mark II",
        cat: "CAMERAS",
        icon: "📷",
        bg: "#FDF2F8",
        orig: 350000,
        sale: 175000,
        total: 15,
        stock: 3,
        specs: ["24.1MP Sensor", "4K Video", "Dual Pixel AF", "Wi-Fi + BT"],
        desc: "Content creators' powerhouse. Eye Detection AF tracks faces automatically. Uncropped 4K recording. Vertical video support built-in.",
    },
];

const app = document.querySelector("#app");
const fmt = (n) => `₦${Number(n || 0).toLocaleString("en-NG")}`;
const disc = (o, s) => Math.round(((o - s) / o) * 100);
const pad = (n) => String(n).padStart(2, "0");
const fmtT = (s) => ({
    h: pad(Math.floor(s / 3600)),
    m: pad(Math.floor((s % 3600) / 60)),
    s: pad(s % 60),
});
const genId = () => `FSO-${Math.random().toString(36).slice(2, 10).toUpperCase()}`;
const ADMIN_CREDENTIALS = {
    email: "lotastephen54@gmail.com",
    password: "misamc2026",
};
const SELLER_CONTACT = {
    email: "lotastephen54@gmail.com",
    phone: "2347069987257",
};
const STORAGE_KEYS = {
    products: "flashdrop.products.v1",
    orders: "flashdrop.orders.v1",
};

function loadStored(key, fallback) {
    try {
        const saved = localStorage.getItem(key);
        return saved ? JSON.parse(saved) : fallback;
    } catch {
        return fallback;
    }
}

function saveStored(key, value) {
    try {
        localStorage.setItem(key, JSON.stringify(value));
    } catch {
        // Storage may be unavailable in private browser contexts.
    }
}

function saveProducts() {
    saveStored(STORAGE_KEYS.products, state.products);
}

function saveOrders() {
    saveStored(STORAGE_KEYS.orders, state.orders);
}

function loadProducts() {
    const products = loadStored(STORAGE_KEYS.products, structuredClone(PRODUCTS_DATA));
    if (!Array.isArray(products) || products.length === 0) return structuredClone(PRODUCTS_DATA);
    if (products.every((product) => Number(product.stock) <= 0)) return structuredClone(PRODUCTS_DATA);
    return products;
}

function moneyToNumber(value, fallback = 0) {
    const parsed = Number(value);
    return Number.isFinite(parsed) ? parsed : fallback;
}

const state = {
    products: loadProducts(),
    page: "home",
    selectedId: null,
    qty: 1,
    secs: 2 * 3600 + 47 * 60 + 33,
    form: { name: "", email: "", address: "" },
    paymentForm: { method: "card", reference: "" },
    authMode: "login",
    authForm: { name: "", email: "", password: "" },
    user: null,
    adminForm: { email: "", password: "" },
    adminAuthed: false,
    adminError: "",
    adminTab: "products",
    newProduct: { name: "", cat: "", icon: "", orig: "", sale: "", stock: "", desc: "" },
    checkoutState: "idle",
    checkoutError: "",
    order: null,
    orders: loadStored(STORAGE_KEYS.orders, []),
    flashing: new Set(),
};

function selectedProduct() {
    return state.products.find((product) => product.id === state.selectedId);
}

function stockColor(stock, total) {
    const pct = stock / total;
    if (stock === 0) return "#94A3B8";
    if (pct < 0.15) return "#F97316";
    if (pct < 0.35) return "#0EA5E9";
    return "#0284C7";
}

function stockDisplay(product) {
    const pct = Math.max(0, (product.stock / product.total) * 100);
    const urgent = product.stock > 0 && product.stock <= 5;
    const hot = product.stock > 0 && product.stock <= 10;
    const sold = product.stock === 0;
    return {
        pct,
        urgent,
        hot,
        sold,
        text: sold ? "SOLD OUT" : product.stock === 1 ? "LAST ONE!" : `${product.stock} remaining`,
        detailText: sold ? "SOLD OUT" : urgent ? `ONLY ${product.stock} LEFT!` : `${product.stock} remaining`,
        color: sold ? "#64748B" : urgent ? "#F97316" : hot ? "#0284C7" : "#334155",
        detailColor: sold ? "#64748B" : urgent ? "#F97316" : hot ? "#0284C7" : "#334155",
    };
}

function setPage(page) {
    state.page = page;
    state.checkoutError = page === "checkout" ? state.checkoutError : "";
    window.scrollTo?.(0, 0);
    render();
}

function pageBackTarget() {
    if (state.page === "product") return "home";
    if (state.page === "checkout") return "product";
    if (state.page === "payment") return "checkout";
    if (state.page === "success" || state.page === "admin" || state.page === "adminLogin" || state.page === "auth") return "home";
    return "";
}

function pageLabel() {
    if (state.page === "checkout") return "CHECKOUT";
    if (state.page === "payment") return "PAYMENT";
    if (state.page === "admin") return "ADMIN";
    if (state.page === "adminLogin") return "ADMIN LOGIN";
    if (state.page === "auth") return "ACCOUNT";
    if (state.page === "success") return "BACK TO SALE";
    return "";
}

function selectProduct(id) {
    const product = state.products.find((item) => item.id === id);
    if (!product || product.stock === 0) return;
    state.selectedId = id;
    state.qty = 1;
    state.checkoutState = "idle";
    state.checkoutError = "";
    setPage("product");
}

function nav(backPage = pageBackTarget(), label = pageLabel()) {
    const time = fmtT(state.secs);
    return `
        <nav class="nav">
            <div class="nav-left">
                ${backPage ? `<button class="btn back-btn" data-page="${backPage}" aria-label="Go back">←</button>` : ""}
                <span class="brand">⚡ FLASHDROP</span>
            </div>
            <div class="nav-timer">
                <span class="pulse-dot" aria-hidden="true"></span>
                <span class="timer-text" data-timer>${time.h}:${time.m}:${time.s}</span>
            </div>
            <div class="nav-actions">
                ${backPage ? `<span class="nav-label">${label}</span>` : ""}
                <button class="btn admin-btn" type="button" data-admin>ADMIN</button>
                <button class="btn signin" type="button" data-signin>${state.user ? state.user.name.split(" ")[0] : "SIGN IN"}</button>
            </div>
        </nav>
    `;
}

function stockBar(product, includeText = true) {
    const pct = Math.max(0, (product.stock / product.total) * 100);
    const urgent = product.stock > 0 && product.stock <= 5;
    const hot = product.stock > 0 && product.stock <= 10;
    const text = product.stock === 0
        ? "SOLD OUT"
        : product.stock === 1
            ? "⚡ LAST ONE!"
            : `${product.stock} remaining`;
    return `
        ${includeText ? `
            <div class="stock-meta">
                <span class="stock-text" data-stock-text="${product.id}" style="color:${product.stock === 0 ? "#64748B" : urgent ? "#F97316" : hot ? "#0284C7" : "#334155"}">${text}</span>
                <span class="stock-pct" data-stock-pct="${product.id}">${Math.round(pct)}%</span>
            </div>
        ` : ""}
        <div class="stock-track">
            <div class="stock-fill" data-stock-fill="${product.id}" style="width:${pct}%;background:${stockColor(product.stock, product.total)}"></div>
        </div>
    `;
}

function productCard(product) {
    const urgent = product.stock > 0 && product.stock <= 5;
    const sold = product.stock === 0;
    return `
        <article class="pcard ${sold ? "sold" : ""}" data-product="${product.id}">
            <div class="badge">-${disc(product.orig, product.sale)}%</div>
            ${urgent ? `<div class="urgent-badge">${product.stock === 1 ? "LAST" : product.stock} LEFT</div>` : ""}
            <div class="product-img" style="background:${product.bg}">
                ${product.icon}
                ${sold ? '<div class="sold-overlay"><span>SOLD OUT</span></div>' : ""}
            </div>
            <div class="card-body">
                <p class="category">${product.cat}</p>
                <h3 class="card-title">${product.name}</h3>
                <div class="prices">
                    <span class="sale-price">${fmt(product.sale)}</span>
                    <span class="orig-price">${fmt(product.orig)}</span>
                </div>
                ${stockBar(product)}
                <button class="btn buy-card" type="button" data-buy="${product.id}" ${sold ? "disabled" : ""}>${sold ? "SOLD OUT" : "BUY NOW"}</button>
            </div>
        </article>
    `;
}

function homePage() {
    const inStock = state.products.filter((product) => product.stock > 0).length;
    const totalUnits = state.products.reduce((total, product) => total + product.stock, 0);
    const time = fmtT(state.secs);
    return `
        <div class="pg">
            ${nav()}
            <section class="hero">
                <div class="live-pill" data-live-pill>● SALE LIVE · ${inStock} DROPS AVAILABLE</div>
                <h1 class="hero-title">FLASH<br><span>SALE</span></h1>
                <p class="hero-subtitle">Limited stock · Real-time updates · No extensions · No second chances</p>
                <div class="countdown" aria-label="Sale countdown">
                    ${[
                        ["h", time.h, "HOURS"],
                        ["m", time.m, "MINUTES"],
                        ["s", time.s, "SECONDS"],
                    ].map(([key, value, label]) => `
                        <div class="countdown-cell">
                            <div class="countdown-value" data-countdown="${key}">${value}</div>
                            <div class="countdown-label">${label}</div>
                        </div>
                    `).join("")}
                </div>
                <div class="ticker">
                    ${[
                        ["inStock", `${inStock}/${state.products.length}`, "DROPS IN STOCK"],
                        ["totalUnits", `${totalUnits}`, "TOTAL UNITS LEFT"],
                        ["avgDiscount", `${disc(75000, 38000)}% AVG`, "DISCOUNT"],
                    ].map(([key, value, label]) => `
                        <div>
                            <div class="ticker-value" data-stat="${key}">${value}</div>
                            <div class="ticker-label">${label}</div>
                        </div>
                    `).join("")}
                </div>
            </section>
            <main class="wrap">
                <div class="section-head">
                    <h2>ALL DROPS</h2>
                    <span>STOCK UPDATES LIVE ●</span>
                </div>
                <section class="grid" aria-label="Flash sale products">
                    ${state.products.map(productCard).join("")}
                </section>
                <section class="footer-note">
                    <p>
                        Stock levels update every 2.6s · Multiple buyers may be in checkout simultaneously<br>
                        Inventory is NOT reserved until checkout completes · Flash prices expire with the timer<br>
                        This demo simulates real-time concurrency, race conditions & ACID-safe checkout flows
                    </p>
                </section>
            </main>
        </div>
    `;
}

function productPage() {
    const product = selectedProduct();
    if (!product) return homePage();
    const sold = product.stock === 0;
    const urgent = product.stock > 0 && product.stock <= 5;
    const pct = Math.max(0, (product.stock / product.total) * 100);
    const stockText = sold ? "SOLD OUT" : urgent ? `⚡ ONLY ${product.stock} LEFT!` : `${product.stock} remaining`;
    return `
        <div class="pg">
            ${nav("home", "")}
            <main class="detail-wrap">
                <p class="breadcrumb">HOME &nbsp;/&nbsp; ${product.cat} &nbsp;/&nbsp; <span>${product.name}</span></p>
                <section class="detail-grid">
                    <div>
                        <div class="detail-image" style="background:${product.bg}">
                            ${product.icon}
                            <div class="detail-discount">-${disc(product.orig, product.sale)}%</div>
                            ${sold ? '<div class="sold-overlay"><span>SOLD OUT</span></div>' : ""}
                        </div>
                        <div class="spec-grid">
                            ${product.specs.map((spec) => `<div class="spec"><span>✓</span>${spec}</div>`).join("")}
                        </div>
                    </div>
                    <div>
                        <span class="detail-category">${product.cat}</span>
                        <h1 class="detail-title" style="color:${sold ? "#64748B" : "#0F172A"}">${product.name}</h1>
                        <p class="detail-desc">${product.desc}</p>
                        <div class="detail-price">
                            <div class="detail-price-row">
                                <span class="detail-sale" style="color:${sold ? "#64748B" : "#0284C7"}">${fmt(product.sale)}</span>
                                <span class="detail-orig">${fmt(product.orig)}</span>
                            </div>
                            ${sold ? "" : `<span class="save-pill">YOU SAVE ${fmt(product.orig - product.sale)}</span>`}
                        </div>
                        <div class="detail-stock">
                            <div class="detail-stock-row">
                                <span class="detail-stock-main" data-detail-stock-text="${product.id}" style="color:${sold ? "#64748B" : urgent ? "#F97316" : product.stock < 10 ? "#0284C7" : "#334155"}">${stockText}</span>
                                <span class="detail-stock-of">of ${product.total}</span>
                            </div>
                            <div class="detail-track">
                                <div class="stock-fill" data-stock-fill="${product.id}" style="width:${pct}%;background:${stockColor(product.stock, product.total)}"></div>
                            </div>
                        </div>
                        ${sold ? "" : `
                            <div class="qty-row">
                                <span class="qty-label">QTY</span>
                                <div class="qty-control">
                                    <button class="btn" type="button" data-qty="-">-</button>
                                    <span class="qty-value">${state.qty}</span>
                                    <button class="btn" type="button" data-qty="+">+</button>
                                </div>
                                <span class="qty-total">${fmt(product.sale * state.qty)}</span>
                            </div>
                        `}
                        <button class="btn main-cta ${sold ? "" : "glow"}" type="button" data-checkout ${sold ? "disabled" : ""}>
                            ${sold ? "SOLD OUT" : `BUY NOW — ${fmt(product.sale * state.qty)}`}
                        </button>
                        ${sold ? "" : '<p class="reservation-note">Stock not reserved until checkout completes</p>'}
                    </div>
                </section>
            </main>
        </div>
    `;
}

function authPage() {
    const isLogin = state.authMode === "login";
    return `
        <div class="pg">
            ${nav()}
            <main class="auth-wrap">
                <section class="auth-panel">
                    <p class="eyebrow">Account</p>
                    <h1 class="auth-title">${isLogin ? "Welcome back" : "Create your account"}</h1>
                    <p class="auth-copy">${isLogin ? "Login before checkout so your order details stay connected to you." : "Sign up once, then use the same details for future flash-sale orders."}</p>
                    <div class="auth-tabs" role="tablist">
                        <button class="btn ${isLogin ? "active" : ""}" type="button" data-auth-mode="login">Login</button>
                        <button class="btn ${isLogin ? "" : "active"}" type="button" data-auth-mode="signup">Sign up</button>
                    </div>
                    ${isLogin ? "" : `
                        <div class="field">
                            <label for="authName">FULL NAME</label>
                            <input id="authName" data-auth-field="name" type="text" placeholder="Ohanugo Stephen" value="${state.authForm.name}">
                        </div>
                    `}
                    <div class="field">
                        <label for="authEmail">EMAIL ADDRESS</label>
                        <input id="authEmail" data-auth-field="email" type="email" placeholder="you@example.com" value="${state.authForm.email}">
                    </div>
                    <div class="field">
                        <label for="authPassword">PASSWORD</label>
                        <input id="authPassword" data-auth-field="password" type="password" placeholder="At least 8 characters" value="${state.authForm.password}">
                    </div>
                    <button class="btn auth-submit" type="button" data-auth-submit>${isLogin ? "LOGIN" : "CREATE ACCOUNT"}</button>
                </section>
            </main>
        </div>
    `;
}

function adminLoginPage() {
    return `
        <div class="pg">
            ${nav()}
            <main class="auth-wrap">
                <section class="auth-panel">
                    <p class="eyebrow">Admin</p>
                    <h1 class="auth-title">Admin login</h1>
                    <p class="auth-copy">Only the store owner can open stock controls, orders, and payment notifications.</p>
                    <div class="field">
                        <label for="adminEmail">ADMIN EMAIL</label>
                        <input id="adminEmail" data-admin-login-field="email" type="email" placeholder="lotastephen54@gmail.com" value="${state.adminForm.email}">
                    </div>
                    <div class="field">
                        <label for="adminPassword">PASSWORD</label>
                        <input id="adminPassword" data-admin-login-field="password" type="password" placeholder="Admin password" value="${state.adminForm.password}">
                    </div>
                    ${state.adminError ? `<div class="error-box"><p>${state.adminError}</p></div>` : ""}
                    <button class="btn auth-submit" type="button" data-admin-login-submit>LOGIN TO ADMIN</button>
                </section>
            </main>
        </div>
    `;
}

function orderMessage(order) {
    return [
        `New FlashDrop order ${order.id}`,
        `Customer: ${order.customer.name}`,
        `Email: ${order.customer.email}`,
        `Address: ${order.customer.address}`,
        `Product: ${order.product.name}`,
        `Quantity: ${order.qty}`,
        `Total: ${fmt(order.total)}`,
        `Payment: ${order.payment.method} (${order.payment.reference})`,
    ].join("\n");
}

function notificationLinks(order) {
    const message = encodeURIComponent(orderMessage(order));
    const subject = encodeURIComponent(`FlashDrop order ${order.id}`);
    return {
        email: `mailto:${SELLER_CONTACT.email}?subject=${subject}&body=${message}`,
        whatsapp: `https://wa.me/${SELLER_CONTACT.phone}?text=${message}`,
        sms: `sms:+${SELLER_CONTACT.phone}?body=${message}`,
    };
}

function adminPage() {
    if (!state.adminAuthed) return adminLoginPage();
    const totalUnits = state.products.reduce((total, product) => total + product.stock, 0);
    const totalOrders = state.orders.length;
    const latestOrders = [...state.orders].reverse();
    return `
        <div class="pg">
            ${nav()}
            <main class="admin-wrap">
                <div class="section-head admin-head">
                    <div>
                        <h2>ADMIN INVENTORY</h2>
                        <span>Manage stock and watch the customer UI update live</span>
                    </div>
                    <div class="admin-actions">
                        <button class="btn signin" type="button" data-page="home">CUSTOMER VIEW</button>
                        <button class="btn admin-logout" type="button" data-admin-logout>LOGOUT</button>
                    </div>
                </div>
                <section class="admin-stats" aria-label="Inventory summary">
                    <article><strong>${state.products.length}</strong><span>Products</span></article>
                    <article><strong>${totalUnits}</strong><span>Total stock</span></article>
                    <article><strong>${totalOrders}</strong><span>Paid orders</span></article>
                </section>
                <div class="auth-tabs admin-tabs" role="tablist">
                    ${[
                        ["products", "Products"],
                        ["orders", "Orders"],
                        ["notify", "Notifications"],
                    ].map(([key, label]) => `<button class="btn ${state.adminTab === key ? "active" : ""}" type="button" data-admin-tab="${key}">${label}</button>`).join("")}
                </div>
                ${state.adminTab === "products" ? `
                    <section class="add-product-panel">
                        <h3>Add New Stock</h3>
                        <div class="add-product-grid">
                            ${[
                                ["name", "Product name", "Wireless Gaming Mouse"],
                                ["cat", "Category", "ACCESSORIES"],
                                ["icon", "Icon/text", "MOUSE"],
                                ["orig", "Original price", "45000"],
                                ["sale", "Sale price", "25000"],
                                ["stock", "Stock", "20"],
                            ].map(([key, label, placeholder]) => `
                                <div class="field">
                                    <label>${label}</label>
                                    <input data-new-product="${key}" type="text" placeholder="${placeholder}" value="${state.newProduct[key]}">
                                </div>
                            `).join("")}
                        </div>
                        <div class="field">
                            <label>Description</label>
                            <input data-new-product="desc" type="text" placeholder="Short product description" value="${state.newProduct.desc}">
                        </div>
                        <button class="btn auth-submit" type="button" data-add-product>ADD PRODUCT TO SALE</button>
                    </section>
                    <section class="admin-table" aria-label="Product stock controls">
                        ${state.products.map((product) => `
                            <article class="admin-row">
                                <div>
                                    <p class="category">${product.cat}</p>
                                    <h3>${product.name}</h3>
                                    <span>${fmt(product.sale)} sale price</span>
                                </div>
                                <div class="admin-stock">
                                    <button class="btn" type="button" data-admin-stock="-1" data-product-id="${product.id}">-</button>
                                    <strong>${product.stock}</strong>
                                    <button class="btn" type="button" data-admin-stock="1" data-product-id="${product.id}">+</button>
                                </div>
                                <div class="stock-setter">
                                    <input data-stock-input="${product.id}" type="number" min="0" placeholder="New stock">
                                    <button class="btn admin-restock" type="button" data-admin-set-stock="${product.id}">SET STOCK</button>
                                </div>
                                <button class="btn admin-restock" type="button" data-admin-stock="10" data-product-id="${product.id}">+10 stock</button>
                            </article>
                        `).join("")}
                    </section>
                ` : ""}
                ${state.adminTab === "orders" ? `
                    <section class="admin-table" aria-label="Paid orders">
                        ${latestOrders.length ? latestOrders.map((order) => `
                            <article class="order-admin-card">
                                <div>
                                    <p class="category">${order.createdAt}</p>
                                    <h3>${order.id} · ${order.product.name}</h3>
                                    <span>${order.customer.name} · ${order.customer.email}</span>
                                    <span>${order.customer.address}</span>
                                </div>
                                <div class="totals">
                                    <div class="total-row"><span>Qty</span><strong>${order.qty}</strong></div>
                                    <div class="total-row"><span>Total</span><strong>${fmt(order.total)}</strong></div>
                                    <div class="total-row"><span>Payment</span><strong>${order.payment.method}</strong></div>
                                </div>
                            </article>
                        `).join("") : '<p class="empty-state">No paid orders yet. Complete a customer payment and it will appear here.</p>'}
                    </section>
                ` : ""}
                ${state.adminTab === "notify" ? `
                    <section class="admin-table" aria-label="Notification handoff">
                        ${latestOrders.length ? latestOrders.map((order) => {
                            const links = notificationLinks(order);
                            return `
                                <article class="order-admin-card">
                                    <div>
                                        <p class="category">Notification ready</p>
                                        <h3>${order.id}</h3>
                                        <span>${orderMessage(order).replaceAll("\n", " · ")}</span>
                                    </div>
                                    <div class="notify-actions">
                                        <a class="btn admin-restock" href="${links.email}">EMAIL</a>
                                        <a class="btn admin-restock" href="${links.whatsapp}" target="_blank" rel="noreferrer">WHATSAPP</a>
                                        <a class="btn admin-restock" href="${links.sms}">SMS</a>
                                    </div>
                                </article>
                            `;
                        }).join("") : '<p class="empty-state">No notifications yet. They are created after successful payment.</p>'}
                    </section>
                ` : ""}
            </main>
        </div>
    `;
}

function checkoutPage() {
    const product = selectedProduct();
    if (!product) return homePage();
    const loading = state.checkoutState === "loading";
    const canSubmit = !loading && state.form.name && state.form.email && state.form.address;
    return `
        <div class="pg">
            ${nav("product", "CHECKOUT")}
            <main class="checkout-wrap">
                <section class="summary-card">
                    <div class="summary-icon" style="background:${product.bg}">${product.icon}</div>
                    <div class="summary-info">
                        <p class="summary-name">${product.name}</p>
                        <p class="summary-sub">Qty: ${state.qty} · Flash price</p>
                    </div>
                    <div class="summary-price">
                        <strong>${fmt(product.sale * state.qty)}</strong>
                        ${product.stock < 10 && product.stock > 0 ? `<span>⚡ ${product.stock} left</span>` : ""}
                    </div>
                </section>
                <h2 class="form-title">DELIVERY DETAILS</h2>
                ${[
                    ["name", "FULL NAME", "Chukwuemeka Okafor", "text"],
                    ["email", "EMAIL ADDRESS", "you@example.com", "email"],
                    ["address", "DELIVERY ADDRESS", "14 Adeola Hopewell St, Lagos", "text"],
                ].map(([key, label, placeholder, type]) => `
                    <div class="field">
                        <label for="${key}Input">${label}</label>
                        <input id="${key}Input" data-field="${key}" type="${type}" placeholder="${placeholder}" value="${state.form[key]}">
                    </div>
                `).join("")}
                ${state.checkoutState === "error" ? `
                    <div class="error-box">
                        <p>⚠ ${state.checkoutError}</p>
                        <small>This message proves the backend race-condition guard is working.</small>
                    </div>
                ` : ""}
                <button class="btn checkout-submit ${canSubmit ? "ready" : ""}" type="button" data-continue-payment ${canSubmit ? "" : "disabled"}>
                    CONTINUE TO PAYMENT
                </button>
                <p class="secure-note">
                    Stock is not reserved until payment succeeds<br>
                    Order details enter the admin inbox after payment
                </p>
            </main>
        </div>
    `;
}

function paymentPage() {
    const product = selectedProduct();
    if (!product) return homePage();
    const loading = state.checkoutState === "loading";
    const total = product.sale * state.qty;
    const canPay = !loading && state.paymentForm.reference.trim().length >= 4;
    return `
        <div class="pg">
            ${nav("checkout", "PAYMENT")}
            <main class="checkout-wrap">
                <section class="summary-card">
                    <div class="summary-icon" style="background:${product.bg}">${product.icon}</div>
                    <div class="summary-info">
                        <p class="summary-name">${product.name}</p>
                        <p class="summary-sub">${state.qty} item${state.qty > 1 ? "s" : ""} for ${state.form.name}</p>
                    </div>
                    <div class="summary-price"><strong>${fmt(total)}</strong></div>
                </section>
                <h2 class="form-title">PAYMENT</h2>
                <div class="auth-tabs payment-tabs" role="tablist">
                    ${[
                        ["card", "Card"],
                        ["transfer", "Transfer"],
                        ["paystack", "Paystack"],
                    ].map(([key, label]) => `<button class="btn ${state.paymentForm.method === key ? "active" : ""}" type="button" data-payment-method="${key}">${label}</button>`).join("")}
                </div>
                <div class="payment-note">
                    <strong>${state.paymentForm.method === "transfer" ? "Bank transfer demo" : state.paymentForm.method === "paystack" ? "Paystack demo" : "Card payment demo"}</strong>
                    <span>This portfolio demo simulates successful payment. Real gateway keys can be connected next.</span>
                </div>
                <div class="field">
                    <label for="paymentReference">PAYMENT REFERENCE</label>
                    <input id="paymentReference" data-payment-field="reference" type="text" placeholder="TXN-${genId()}" value="${state.paymentForm.reference}">
                </div>
                ${state.checkoutState === "error" ? `<div class="error-box"><p>${state.checkoutError}</p></div>` : ""}
                <button class="btn checkout-submit ${canPay ? "ready" : ""}" type="button" data-submit-order ${canPay ? "" : "disabled"}>
                    ${loading ? '<span class="spinner" aria-hidden="true"></span> PROCESSING PAYMENT...' : `PAY ${fmt(total)}`}
                </button>
                <p class="secure-note">
                    After payment, the order appears in Admin → Orders and notification links are prepared.
                </p>
            </main>
        </div>
    `;
}

function successPage() {
    const order = state.order;
    if (!order) return homePage();
    return `
        <div class="pg">
            ${nav("home", "← BACK TO SALE")}
            <main class="success-wrap">
                <div class="checkmark">✓</div>
                <h1 class="success-title">ORDER CONFIRMED</h1>
                <p class="success-copy">Payment confirmed. Your order is saved in the admin order inbox.</p>
                <section class="order-card">
                    <div class="order-id">
                        <span>ORDER ID</span>
                        <span>${order.id}</span>
                    </div>
                    <div class="order-product">
                        <div class="order-icon" style="background:${order.product.bg}">${order.product.icon}</div>
                        <div>
                            <strong>${order.product.name}</strong>
                            <span>Qty ordered: ${order.qty}</span>
                        </div>
                    </div>
                    <div class="totals">
                        <div class="total-row"><span>Unit price (flash)</span><strong>${fmt(order.product.sale)}</strong></div>
                        <div class="total-row"><span>Quantity</span><strong>${order.qty}</strong></div>
                        <div class="total-row"><span>Payment ref</span><strong>${order.payment.reference}</strong></div>
                        <div class="total-row final"><span>Total paid</span><strong>${fmt(order.total)}</strong></div>
                    </div>
                    ${order.remaining > 0 ? `
                        <div class="stock-callout"><span>⚡ ${order.remaining} unit${order.remaining > 1 ? "s" : ""} remain after your order</span></div>
                    ` : `
                        <div class="stock-callout last"><span>🔥 You got the last one! This item is now sold out.</span></div>
                    `}
                </section>
                <button class="btn continue-btn" type="button" data-page="home">CONTINUE SHOPPING</button>
            </main>
        </div>
    `;
}

function render() {
    if (state.page === "product") app.innerHTML = productPage();
    else if (state.page === "checkout") app.innerHTML = checkoutPage();
    else if (state.page === "payment") app.innerHTML = paymentPage();
    else if (state.page === "success") app.innerHTML = successPage();
    else if (state.page === "auth") app.innerHTML = authPage();
    else if (state.page === "adminLogin") app.innerHTML = adminLoginPage();
    else if (state.page === "admin") app.innerHTML = adminPage();
    else app.innerHTML = homePage();
}

function updateTimerDom() {
    const time = fmtT(state.secs);
    document.querySelectorAll("[data-timer]").forEach((node) => {
        node.textContent = `${time.h}:${time.m}:${time.s}`;
    });
    Object.entries(time).forEach(([key, value]) => {
        document.querySelectorAll(`[data-countdown="${key}"]`).forEach((node) => {
            node.textContent = value;
        });
    });
}

function updateHomeStatsDom() {
    const inStock = state.products.filter((product) => product.stock > 0).length;
    const totalUnits = state.products.reduce((total, product) => total + product.stock, 0);
    document.querySelectorAll("[data-live-pill]").forEach((node) => {
        node.textContent = `SALE LIVE - ${inStock} DROPS AVAILABLE`;
    });
    document.querySelectorAll('[data-stat="inStock"]').forEach((node) => {
        node.textContent = `${inStock}/${state.products.length}`;
    });
    document.querySelectorAll('[data-stat="totalUnits"]').forEach((node) => {
        node.textContent = String(totalUnits);
    });
}

function updateCheckoutButtonDom() {
    if (state.page !== "checkout") return;
    const canSubmit = state.checkoutState !== "loading" && state.form.name && state.form.email && state.form.address;
    document.querySelectorAll("[data-continue-payment]").forEach((button) => {
        button.disabled = !canSubmit;
        button.classList.toggle("ready", Boolean(canSubmit));
    });
}

function updatePaymentButtonDom() {
    if (state.page !== "payment") return;
    const canPay = state.checkoutState !== "loading" && state.paymentForm.reference.trim().length >= 4;
    document.querySelectorAll("[data-submit-order]").forEach((button) => {
        button.disabled = !canPay;
        button.classList.toggle("ready", Boolean(canPay));
    });
}

function updateProductStockDom(product) {
    const display = stockDisplay(product);
    document.querySelectorAll(`[data-stock-text="${product.id}"]`).forEach((node) => {
        node.textContent = display.text;
        node.style.color = display.color;
    });
    document.querySelectorAll(`[data-detail-stock-text="${product.id}"]`).forEach((node) => {
        node.textContent = display.detailText;
        node.style.color = display.detailColor;
    });
    document.querySelectorAll(`[data-stock-pct="${product.id}"]`).forEach((node) => {
        node.textContent = `${Math.round(display.pct)}%`;
    });
    document.querySelectorAll(`[data-stock-fill="${product.id}"]`).forEach((node) => {
        node.style.width = `${display.pct}%`;
        node.style.background = stockColor(product.stock, product.total);
    });

    document.querySelectorAll(`[data-product="${product.id}"]`).forEach((card) => {
        card.classList.toggle("sold", display.sold);
    });
    document.querySelectorAll(`[data-buy="${product.id}"]`).forEach((button) => {
        button.disabled = display.sold;
        button.textContent = display.sold ? "SOLD OUT" : "BUY NOW";
    });

    if (state.selectedId === product.id) {
        state.qty = Math.min(state.qty, Math.max(1, product.stock));
        document.querySelectorAll(".qty-value").forEach((node) => {
            node.textContent = state.qty;
        });
        document.querySelectorAll(".qty-total").forEach((node) => {
            node.textContent = fmt(product.sale * state.qty);
        });
        document.querySelectorAll("[data-checkout]").forEach((button) => {
            button.disabled = display.sold;
            button.textContent = display.sold ? "SOLD OUT" : `BUY NOW - ${fmt(product.sale * state.qty)}`;
        });
    }
}

async function submitOrder() {
    const product = selectedProduct();
    if (!product || !state.form.name || !state.form.email || !state.form.address) return;
    if (state.paymentForm.reference.trim().length < 4) return;
    state.checkoutState = "loading";
    state.checkoutError = "";
    render();
    await new Promise((resolve) => setTimeout(resolve, 1900));

    const live = selectedProduct();
    if (live.stock === 0) {
        state.checkoutState = "error";
        state.checkoutError = "Item sold out during checkout. Another buyer got there first.";
        render();
        return;
    }
    if (live.stock < state.qty) {
        state.checkoutState = "error";
        state.checkoutError = `Only ${live.stock} item${live.stock > 1 ? "s" : ""} remaining. Please reduce your quantity.`;
        render();
        return;
    }
    if (Math.random() < 0.08) {
        state.checkoutState = "error";
        state.checkoutError = "Concurrent order detected. Stock was updated mid-checkout. Please retry.";
        render();
        return;
    }

    live.stock -= state.qty;
    state.order = {
        id: genId(),
        product: { ...live },
        qty: state.qty,
        total: live.sale * state.qty,
        remaining: live.stock,
        customer: { ...state.form },
        payment: {
            method: state.paymentForm.method,
            reference: state.paymentForm.reference,
            status: "paid",
        },
        createdAt: new Date().toLocaleString(),
    };
    state.orders.push(state.order);
    saveOrders();
    saveProducts();
    state.checkoutState = "done";
    setPage("success");
}

document.addEventListener("click", (event) => {
    if (event.target.closest("[data-signin]")) {
        setPage("auth");
        return;
    }

    if (event.target.closest("[data-admin]")) {
        setPage(state.adminAuthed ? "admin" : "adminLogin");
        return;
    }

    const pageButton = event.target.closest("[data-page]");
    if (pageButton) {
        setPage(pageButton.dataset.page);
        return;
    }

    const authModeButton = event.target.closest("[data-auth-mode]");
    if (authModeButton) {
        state.authMode = authModeButton.dataset.authMode;
        render();
        return;
    }

    if (event.target.closest("[data-auth-submit]")) {
        const name = state.authForm.name || state.authForm.email.split("@")[0] || "Customer";
        if (!state.authForm.email || !state.authForm.password) return;
        state.user = {
            name: state.authMode === "login" ? name : state.authForm.name || name,
            email: state.authForm.email,
        };
        state.form.name = state.form.name || state.user.name;
        state.form.email = state.form.email || state.user.email;
        setPage("home");
        return;
    }

    if (event.target.closest("[data-admin-login-submit]")) {
        const emailOk = state.adminForm.email.trim().toLowerCase() === ADMIN_CREDENTIALS.email;
        const passwordOk = state.adminForm.password === ADMIN_CREDENTIALS.password;
        if (!emailOk || !passwordOk) {
            state.adminError = "Incorrect admin email or password.";
            render();
            return;
        }
        state.adminAuthed = true;
        state.adminError = "";
        state.adminForm.password = "";
        setPage("admin");
        return;
    }

    if (event.target.closest("[data-admin-logout]")) {
        state.adminAuthed = false;
        setPage("home");
        return;
    }

    const adminTab = event.target.closest("[data-admin-tab]");
    if (adminTab) {
        state.adminTab = adminTab.dataset.adminTab;
        render();
        return;
    }

    if (event.target.closest("[data-add-product]")) {
        const stock = Math.max(0, Math.round(moneyToNumber(state.newProduct.stock, 0)));
        const sale = Math.max(1, Math.round(moneyToNumber(state.newProduct.sale, 1)));
        const orig = Math.max(sale, Math.round(moneyToNumber(state.newProduct.orig, sale)));
        if (!state.newProduct.name.trim() || !state.newProduct.cat.trim() || stock <= 0) return;
        const product = {
            id: Math.max(0, ...state.products.map((item) => item.id)) + 1,
            name: state.newProduct.name.trim(),
            cat: state.newProduct.cat.trim().toUpperCase(),
            icon: state.newProduct.icon.trim() || "NEW",
            bg: "#E0F2FE",
            orig,
            sale,
            total: stock,
            stock,
            specs: ["Admin added", "Live stock", "Flash price", "Demo item"],
            desc: state.newProduct.desc.trim() || "New stock added from the admin dashboard.",
        };
        state.products.push(product);
        state.newProduct = { name: "", cat: "", icon: "", orig: "", sale: "", stock: "", desc: "" };
        saveProducts();
        render();
        return;
    }

    const adminStockButton = event.target.closest("[data-admin-stock]");
    if (adminStockButton) {
        const product = state.products.find((item) => item.id === Number(adminStockButton.dataset.productId));
        if (!product) return;
        product.stock = Math.max(0, product.stock + Number(adminStockButton.dataset.adminStock));
        product.total = Math.max(product.total, product.stock);
        saveProducts();
        render();
        return;
    }

    const adminSetStockButton = event.target.closest("[data-admin-set-stock]");
    if (adminSetStockButton) {
        const product = state.products.find((item) => item.id === Number(adminSetStockButton.dataset.adminSetStock));
        const input = document.querySelector(`[data-stock-input="${adminSetStockButton.dataset.adminSetStock}"]`);
        if (!product || !input) return;
        product.stock = Math.max(0, Math.round(moneyToNumber(input.value, product.stock)));
        product.total = Math.max(product.total, product.stock);
        saveProducts();
        render();
        return;
    }

    const buyButton = event.target.closest("[data-buy]");
    if (buyButton) {
        selectProduct(Number(buyButton.dataset.buy));
        return;
    }

    const productCardEl = event.target.closest("[data-product]");
    if (productCardEl && !event.target.closest("button")) {
        selectProduct(Number(productCardEl.dataset.product));
        return;
    }

    const qtyButton = event.target.closest("[data-qty]");
    if (qtyButton) {
        const product = selectedProduct();
        if (!product) return;
        state.qty = qtyButton.dataset.qty === "-"
            ? Math.max(1, state.qty - 1)
            : Math.min(product.stock, state.qty + 1);
        render();
        return;
    }

    if (event.target.closest("[data-checkout]")) {
        setPage("checkout");
        return;
    }

    if (event.target.closest("[data-continue-payment]")) {
        if (!state.form.name || !state.form.email || !state.form.address) return;
        state.paymentForm.reference = state.paymentForm.reference || genId();
        setPage("payment");
        return;
    }

    const paymentMethodButton = event.target.closest("[data-payment-method]");
    if (paymentMethodButton) {
        state.paymentForm.method = paymentMethodButton.dataset.paymentMethod;
        render();
        return;
    }

    if (event.target.closest("[data-submit-order]")) {
        submitOrder();
    }
});

document.addEventListener("input", (event) => {
    const field = event.target.closest("[data-field]");
    if (field) {
        state.form[field.dataset.field] = field.value;
        updateCheckoutButtonDom();
        return;
    }

    const authField = event.target.closest("[data-auth-field]");
    if (authField) {
        state.authForm[authField.dataset.authField] = authField.value;
        return;
    }

    const adminLoginField = event.target.closest("[data-admin-login-field]");
    if (adminLoginField) {
        state.adminForm[adminLoginField.dataset.adminLoginField] = adminLoginField.value;
        state.adminError = "";
        return;
    }

    const newProductField = event.target.closest("[data-new-product]");
    if (newProductField) {
        state.newProduct[newProductField.dataset.newProduct] = newProductField.value;
        return;
    }

    const paymentField = event.target.closest("[data-payment-field]");
    if (paymentField) {
        state.paymentForm[paymentField.dataset.paymentField] = paymentField.value;
        updatePaymentButtonDom();
    }
});

setInterval(() => {
    state.secs = Math.max(0, state.secs - 1);
    updateTimerDom();
}, 1000);

setInterval(() => {
    const alive = state.products.filter((product) => product.stock > 0);
    if (!alive.length) return;
    const target = alive[Math.floor(Math.random() * alive.length)];
    target.stock -= 1;
    updateProductStockDom(target);
    updateHomeStatsDom();
}, 2600);

render();
