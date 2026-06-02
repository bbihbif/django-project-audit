const app = document.querySelector("#app");

const state = {
    loading: true,
    page: "home",
    products: [],
    cart: [],
    orders: [],
    user: null,
    selectedId: null,
    qty: 1,
    form: { name: "", email: "", address: "" },
    paymentForm: { method: "card", reference: "" },
    authMode: "login",
    authForm: { name: "", email: "", password: "" },
    authError: "",
    checkoutState: "idle",
    checkoutError: "",
    order: null,
    adminMessage: "",
    timerForm: { minutes: 30, resetHours: 3 },
};

const fmt = (n) => `NGN ${Number(n || 0).toLocaleString("en-NG")}`;
const disc = (o, s) => Math.round(((o - s) / o) * 100);
const pad = (n) => String(n).padStart(2, "0");
const genId = () => `FSO-${Math.random().toString(36).slice(2, 10).toUpperCase()}`;

function csrfToken() {
    return document.cookie
        .split("; ")
        .find((row) => row.startsWith("csrftoken="))
        ?.split("=")[1] || "";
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

function applyServerState(payload) {
    if (payload.products) state.products = payload.products;
    if ("user" in payload) state.user = payload.user;
    if (payload.cart) state.cart = payload.cart;
    if (payload.orders) state.orders = payload.orders;
    if (state.user) {
        state.form.name = state.form.name || state.user.name;
        state.form.email = state.form.email || state.user.email;
    }
}

async function loadState() {
    try {
        applyServerState(await api("api/state/"));
    } catch (error) {
        app.innerHTML = `<main class="auth-wrap"><section class="auth-panel"><h1 class="auth-title">Could not load sale</h1><p class="auth-copy">${error.message}</p></section></main>`;
        return;
    }
    state.loading = false;
    render();
}

function selectedProduct() {
    return state.products.find((product) => product.id === state.selectedId);
}

function cartCount() {
    return state.cart.reduce((total, item) => total + item.quantity, 0);
}

function secondsLeft(product) {
    return Math.max(0, Math.floor((new Date(product.saleEndsAt).getTime() - Date.now()) / 1000));
}

function fmtT(secs) {
    return {
        h: pad(Math.floor(secs / 3600)),
        m: pad(Math.floor((secs % 3600) / 60)),
        s: pad(secs % 60),
    };
}

function productTimer(product) {
    const time = fmtT(secondsLeft(product));
    return `<span class="product-timer" data-product-timer="${product.id}">${time.h}:${time.m}:${time.s}</span>`;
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
    const sold = product.stock === 0 || secondsLeft(product) === 0;
    return {
        pct,
        urgent,
        hot,
        sold,
        text: sold ? "SALE CLOSED" : product.stock === 1 ? "LAST ONE!" : `${product.stock} remaining`,
        color: sold ? "#64748B" : urgent ? "#F97316" : hot ? "#0284C7" : "#334155",
    };
}

function setPage(page) {
    state.page = page;
    state.authError = "";
    state.checkoutError = page === "payment" ? state.checkoutError : "";
    window.scrollTo?.(0, 0);
    render();
}

function nav(backPage = "", label = "") {
    const nextEnd = state.products
        .filter((product) => secondsLeft(product) > 0)
        .sort((a, b) => secondsLeft(a) - secondsLeft(b))[0];
    const time = fmtT(nextEnd ? secondsLeft(nextEnd) : 0);
    return `
        <nav class="nav">
            <div class="nav-left">
                ${backPage ? `<button class="btn back-btn" data-page="${backPage}" aria-label="Go back">&larr;</button>` : ""}
                <span class="brand">FLASHDROP</span>
            </div>
            <div class="nav-timer">
                <span class="pulse-dot" aria-hidden="true"></span>
                <span class="timer-text" data-timer>${time.h}:${time.m}:${time.s}</span>
            </div>
            <div class="nav-actions">
                ${label ? `<span class="nav-label">${label}</span>` : ""}
                <button class="btn admin-btn" type="button" data-page="admin">OPS</button>
                <button class="btn admin-btn" type="button" data-page="cart">CART (${cartCount()})</button>
                ${
                    state.user
                        ? `<button class="btn signin" type="button" data-logout>LOG OUT</button>`
                        : `<button class="btn signin" type="button" data-page="auth">SIGN IN</button>`
                }
            </div>
        </nav>
    `;
}

function stockBar(product) {
    const display = stockDisplay(product);
    return `
        <div class="stock-meta">
            <span class="stock-text" data-stock-text="${product.id}" style="color:${display.color}">${display.text}</span>
            <span class="stock-pct" data-stock-pct="${product.id}">${Math.round(display.pct)}%</span>
        </div>
        <div class="stock-track">
            <div class="stock-fill" data-stock-fill="${product.id}" style="width:${display.pct}%;background:${stockColor(product.stock, product.total)}"></div>
        </div>
    `;
}

function productCard(product) {
    const display = stockDisplay(product);
    return `
        <article class="pcard ${display.sold ? "sold" : ""}" data-product="${product.id}">
            <div class="badge">-${disc(product.orig, product.sale)}%</div>
            ${display.urgent ? `<div class="urgent-badge">${product.stock === 1 ? "LAST" : product.stock} LEFT</div>` : ""}
            <div class="product-img" style="background:${product.bg}">
                ${product.icon}
                ${display.sold ? '<div class="sold-overlay"><span>CLOSED</span></div>' : ""}
            </div>
            <div class="card-body">
                <p class="category">${product.cat}</p>
                <h3 class="card-title">${product.name}</h3>
                <div class="prices">
                    <span class="sale-price">${fmt(product.sale)}</span>
                    <span class="orig-price">${fmt(product.orig)}</span>
                </div>
                <div class="stock-meta">
                    <span class="stock-text">ENDS IN</span>
                    ${productTimer(product)}
                </div>
                ${stockBar(product)}
                <div class="card-actions">
                    <button class="btn buy-card" type="button" data-add-cart="${product.id}" ${display.sold ? "disabled" : ""}>ADD TO CART</button>
                    <button class="btn buy-card secondary" type="button" data-buy="${product.id}" ${display.sold ? "disabled" : ""}>BUY NOW</button>
                </div>
            </div>
        </article>
    `;
}

function homePage() {
    const inStock = state.products.filter((product) => !stockDisplay(product).sold).length;
    const totalUnits = state.products.reduce((total, product) => total + product.stock, 0);
    const sale = state.products[0];
    const time = fmtT(sale ? secondsLeft(sale) : 0);
    return `
        <div class="pg">
            ${nav()}
            <section class="hero">
                <div class="live-pill" data-live-pill>SALE LIVE - ${inStock} DROPS AVAILABLE</div>
                <h1 class="hero-title">FLASH<br><span>SALE</span></h1>
                <p class="hero-subtitle">Limited stock - server-backed login - cart and orders survive refresh</p>
                <div class="countdown" aria-label="Sale countdown">
                    ${[["h", time.h, "HOURS"], ["m", time.m, "MINUTES"], ["s", time.s, "SECONDS"]].map(([key, value, label]) => `
                        <div class="countdown-cell">
                            <div class="countdown-value" data-countdown="${key}">${value}</div>
                            <div class="countdown-label">${label}</div>
                        </div>
                    `).join("")}
                </div>
                <div class="ticker">
                    <div><div class="ticker-value">${inStock}/${state.products.length}</div><div class="ticker-label">DROPS IN STOCK</div></div>
                    <div><div class="ticker-value">${totalUnits}</div><div class="ticker-label">TOTAL UNITS LEFT</div></div>
                    <div><div class="ticker-value">${cartCount()}</div><div class="ticker-label">IN YOUR CART</div></div>
                </div>
            </section>
            <main class="wrap">
                <div class="section-head">
                    <h2>ALL DROPS</h2>
                    <span>PRODUCT TIMERS LIVE</span>
                </div>
                <section class="grid" aria-label="Flash sale products">
                    ${state.products.map(productCard).join("")}
                </section>
            </main>
        </div>
    `;
}

function productPage() {
    const product = selectedProduct();
    if (!product) return homePage();
    const display = stockDisplay(product);
    return `
        <div class="pg">
            ${nav("home")}
            <main class="detail-wrap">
                <p class="breadcrumb">HOME / ${product.cat} / <span>${product.name}</span></p>
                <section class="detail-grid">
                    <div>
                        <div class="detail-image" style="background:${product.bg}">
                            ${product.icon}
                            <div class="detail-discount">-${disc(product.orig, product.sale)}%</div>
                            ${display.sold ? '<div class="sold-overlay"><span>CLOSED</span></div>' : ""}
                        </div>
                        <div class="spec-grid">${product.specs.map((spec) => `<div class="spec"><span>&check;</span>${spec}</div>`).join("")}</div>
                    </div>
                    <div>
                        <span class="detail-category">${product.cat}</span>
                        <h1 class="detail-title">${product.name}</h1>
                        <p class="detail-desc">${product.desc}</p>
                        <div class="detail-price">
                            <div class="detail-price-row">
                                <span class="detail-sale">${fmt(product.sale)}</span>
                                <span class="detail-orig">${fmt(product.orig)}</span>
                            </div>
                            <span class="save-pill">ENDS IN ${productTimer(product)}</span>
                        </div>
                        <div class="detail-stock">${stockBar(product)}</div>
                        ${display.sold ? "" : `
                            <div class="qty-row">
                                <span class="qty-label">QTY</span>
                                <div class="qty-control">
                                    <button class="btn" type="button" data-qty="-">-</button>
                                    <span class="qty-value">${state.qty}</span>
                                    <button class="btn" type="button" data-qty="+">+</button>
                                </div>
                                <span class="qty-total">${fmt(product.sale * state.qty)}</span>
                            </div>
                            <button class="btn main-cta glow" type="button" data-checkout>BUY NOW - ${fmt(product.sale * state.qty)}</button>
                            <button class="btn checkout-submit cart-submit" type="button" data-add-cart="${product.id}">ADD TO CART</button>
                        `}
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
            ${nav("home")}
            <main class="auth-wrap">
                <section class="auth-panel">
                    <p class="eyebrow">Account</p>
                    <h1 class="auth-title">${isLogin ? "Welcome back" : "Create your account"}</h1>
                    <p class="auth-copy">${isLogin ? "Login with your email. Your display name comes from the account you created." : "Your account is saved in Django and stays signed in through the session."}</p>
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
                    ${state.authError ? `<div class="error-box"><p>${state.authError}</p></div>` : ""}
                    <button class="btn auth-submit" type="button" data-auth-submit>${isLogin ? "LOGIN" : "CREATE ACCOUNT"}</button>
                </section>
            </main>
        </div>
    `;
}

function cartPage() {
    const total = state.cart.reduce((sum, item) => sum + item.product.sale * item.quantity, 0);
    return `
        <div class="pg">
            ${nav("home", "CART")}
            <main class="checkout-wrap">
                <h1 class="auth-title">Your cart</h1>
                ${!state.user ? `<div class="empty-state">Sign in to keep your cart saved across refreshes.</div>` : ""}
                ${state.cart.length === 0 ? `<div class="empty-state">Your cart is empty.</div>` : state.cart.map((item) => `
                    <section class="summary-card">
                        <div class="summary-icon" style="background:${item.product.bg}">${item.product.icon}</div>
                        <div class="summary-info">
                            <p class="summary-name">${item.product.name}</p>
                            <p class="summary-sub">Qty ${item.quantity} - ${productTimer(item.product)} left</p>
                        </div>
                        <div class="summary-price">
                            <strong>${fmt(item.product.sale * item.quantity)}</strong>
                            <button class="btn admin-logout" type="button" data-remove-cart="${item.productId}">REMOVE</button>
                        </div>
                    </section>
                `).join("")}
                ${state.cart.length ? `<button class="btn checkout-submit ready" type="button" data-cart-checkout>CHECKOUT FIRST ITEM - ${fmt(total)}</button>` : ""}
            </main>
        </div>
    `;
}

function checkoutPage() {
    const product = selectedProduct();
    if (!product) return homePage();
    const canSubmit = state.form.name && state.form.email && state.form.address;
    return `
        <div class="pg">
            ${nav("product", "CHECKOUT")}
            <main class="checkout-wrap">
                <section class="summary-card">
                    <div class="summary-icon" style="background:${product.bg}">${product.icon}</div>
                    <div class="summary-info">
                        <p class="summary-name">${product.name}</p>
                        <p class="summary-sub">${state.qty} item${state.qty > 1 ? "s" : ""} - ${productTimer(product)} left</p>
                    </div>
                    <div class="summary-price"><strong>${fmt(product.sale * state.qty)}</strong></div>
                </section>
                <h2 class="form-title">DELIVERY DETAILS</h2>
                ${[["name", "FULL NAME", "Ohanugo Stephen", "text"], ["email", "EMAIL ADDRESS", "you@example.com", "email"], ["address", "DELIVERY ADDRESS", "14 Adeola Hopewell St, Lagos", "text"]].map(([key, label, placeholder, type]) => `
                    <div class="field">
                        <label for="${key}Input">${label}</label>
                        <input id="${key}Input" data-field="${key}" type="${type}" placeholder="${placeholder}" value="${state.form[key]}">
                    </div>
                `).join("")}
                <button class="btn checkout-submit ${canSubmit ? "ready" : ""}" type="button" data-continue-payment ${canSubmit ? "" : "disabled"}>CONTINUE TO PAYMENT</button>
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
                    ${[["card", "Card"], ["transfer", "Transfer"], ["paystack", "Paystack"]].map(([key, label]) => `<button class="btn ${state.paymentForm.method === key ? "active" : ""}" type="button" data-payment-method="${key}">${label}</button>`).join("")}
                </div>
                <div class="field">
                    <label for="paymentReference">PAYMENT REFERENCE</label>
                    <input id="paymentReference" data-payment-field="reference" type="text" placeholder="TXN-${genId()}" value="${state.paymentForm.reference}">
                </div>
                ${state.checkoutError ? `<div class="error-box"><p>${state.checkoutError}</p></div>` : ""}
                <button class="btn checkout-submit ${canPay ? "ready" : ""}" type="button" data-submit-order ${canPay ? "" : "disabled"}>
                    ${loading ? '<span class="spinner" aria-hidden="true"></span> PROCESSING...' : `PAY ${fmt(total)}`}
                </button>
            </main>
        </div>
    `;
}

function successPage() {
    const order = state.order;
    if (!order) return homePage();
    return `
        <div class="pg">
            ${nav("home", "BACK TO SALE")}
            <main class="success-wrap">
                <div class="checkmark">&check;</div>
                <h1 class="success-title">ORDER CONFIRMED</h1>
                <p class="success-copy">Payment confirmed. The order is saved in Django.</p>
                <section class="order-card">
                    <div class="order-id"><span>ORDER ID</span><span>${order.id}</span></div>
                    <div class="order-product">
                        <div class="order-icon" style="background:${order.product.bg}">${order.product.icon}</div>
                        <div><strong>${order.product.name}</strong><span>Qty ordered: ${order.qty}</span></div>
                    </div>
                    <div class="totals">
                        <div class="total-row"><span>Payment ref</span><strong>${order.payment.reference}</strong></div>
                        <div class="total-row final"><span>Total paid</span><strong>${fmt(order.total)}</strong></div>
                    </div>
                </section>
                <button class="btn continue-btn" type="button" data-page="home">CONTINUE SHOPPING</button>
            </main>
        </div>
    `;
}

function adminPage() {
    const nextEnd = state.products
        .filter((product) => secondsLeft(product) > 0)
        .sort((a, b) => secondsLeft(a) - secondsLeft(b))[0];
    const totalStock = state.products.reduce((total, product) => total + product.stock, 0);
    return `
        <div class="pg">
            ${nav("home", "OPERATIONS")}
            <main class="admin-wrap">
                <header class="admin-head">
                    <p class="eyebrow">Admin controls</p>
                    <h1 class="auth-title">Sale timer and inventory operations</h1>
                    <p class="auth-copy">Admins can reset the full website countdown, extend the campaign window, or adjust timers for individual products while the storefront stays live.</p>
                </header>
                <section class="admin-stats">
                    <article><strong>${state.products.length}</strong><span>Products live</span></article>
                    <article><strong>${totalStock}</strong><span>Units remaining</span></article>
                    <article><strong>${nextEnd ? productTimer(nextEnd) : "00:00:00"}</strong><span>Next timer close</span></article>
                </section>
                <section class="add-product-panel">
                    <h3>Global website timer</h3>
                    <div class="timer-admin-grid">
                        <label class="field">
                            <span>Extend all timers by minutes</span>
                            <input data-timer-field="minutes" type="number" min="1" max="1440" value="${state.timerForm.minutes}">
                        </label>
                        <label class="field">
                            <span>Reset all timers to hours from now</span>
                            <input data-timer-field="resetHours" type="number" min="1" max="24" value="${state.timerForm.resetHours}">
                        </label>
                        <div class="timer-admin-actions">
                            <button class="btn checkout-submit ready" type="button" data-timer-action="extend-all">EXTEND ALL</button>
                            <button class="btn admin-logout" type="button" data-timer-action="reset-all">RESET ALL</button>
                        </div>
                    </div>
                    ${state.adminMessage ? `<div class="payment-note"><strong>${state.adminMessage}</strong><span>Timers are saved in Django and survive refresh.</span></div>` : ""}
                </section>
                <section class="admin-table">
                    ${state.products.map((product) => `
                        <article class="admin-row">
                            <div>
                                <span>${product.cat}</span>
                                <h3>${product.name}</h3>
                                <span>Ends in ${productTimer(product)} | Stock ${product.stock}/${product.total}</span>
                            </div>
                            <button class="btn admin-restock" type="button" data-product-extend="${product.id}">+15 MIN</button>
                            <button class="btn admin-logout" type="button" data-product-reset="${product.id}">RESET 3H</button>
                        </article>
                    `).join("")}
                </section>
            </main>
        </div>
    `;
}

function render() {
    if (state.loading) {
        app.innerHTML = `<main class="auth-wrap"><section class="auth-panel"><h1 class="auth-title">Loading sale...</h1></section></main>`;
        return;
    }
    if (state.page === "product") app.innerHTML = productPage();
    else if (state.page === "auth") app.innerHTML = authPage();
    else if (state.page === "cart") app.innerHTML = cartPage();
    else if (state.page === "checkout") app.innerHTML = checkoutPage();
    else if (state.page === "payment") app.innerHTML = paymentPage();
    else if (state.page === "success") app.innerHTML = successPage();
    else if (state.page === "admin") app.innerHTML = adminPage();
    else app.innerHTML = homePage();
}

async function addToCart(productId) {
    if (!state.user) {
        state.selectedId = productId;
        setPage("auth");
        return;
    }
    try {
        const payload = await api("api/cart/add/", { productId, quantity: state.selectedId === productId ? state.qty : 1 });
        applyServerState(payload);
        setPage("cart");
    } catch (error) {
        state.checkoutError = error.message;
        render();
    }
}

async function submitAuth() {
    const path = state.authMode === "login" ? "api/login/" : "api/signup/";
    try {
        const payload = await api(path, state.authForm);
        applyServerState(payload);
        state.authForm = { name: "", email: "", password: "" };
        setPage("home");
    } catch (error) {
        state.authError = error.message;
        render();
    }
}

async function submitOrder() {
    const product = selectedProduct();
    if (!product || !state.user) {
        setPage("auth");
        return;
    }
    state.checkoutState = "loading";
    state.checkoutError = "";
    render();
    try {
        const payload = await api("api/checkout/", {
            productId: product.id,
            quantity: state.qty,
            customer: { ...state.form },
            payment: { ...state.paymentForm },
        });
        applyServerState(payload);
        state.order = payload.order;
        state.checkoutState = "done";
        setPage("success");
    } catch (error) {
        state.checkoutState = "error";
        state.checkoutError = error.message;
        render();
    }
}

async function updateTimers(payload) {
    try {
        const response = await api("api/timers/", payload);
        applyServerState(response);
        state.adminMessage = response.message || "Sale timer updated.";
        render();
    } catch (error) {
        state.adminMessage = error.message;
        render();
    }
}

document.addEventListener("click", async (event) => {
    const pageButton = event.target.closest("[data-page]");
    if (pageButton) {
        setPage(pageButton.dataset.page);
        return;
    }

    if (event.target.closest("[data-logout]")) {
        await api("api/logout/", {});
        state.user = null;
        state.cart = [];
        state.orders = [];
        setPage("home");
        return;
    }

    const authModeButton = event.target.closest("[data-auth-mode]");
    if (authModeButton) {
        state.authMode = authModeButton.dataset.authMode;
        render();
        return;
    }

    if (event.target.closest("[data-auth-submit]")) {
        submitAuth();
        return;
    }

    const addButton = event.target.closest("[data-add-cart]");
    if (addButton) {
        addToCart(Number(addButton.dataset.addCart));
        return;
    }

    const removeButton = event.target.closest("[data-remove-cart]");
    if (removeButton) {
        const payload = await api("api/cart/remove/", { productId: Number(removeButton.dataset.removeCart) });
        applyServerState(payload);
        render();
        return;
    }

    const buyButton = event.target.closest("[data-buy]");
    if (buyButton) {
        state.selectedId = Number(buyButton.dataset.buy);
        state.qty = 1;
        setPage("product");
        return;
    }

    const productCard = event.target.closest("[data-product]");
    if (productCard && !event.target.closest("button")) {
        state.selectedId = Number(productCard.dataset.product);
        state.qty = 1;
        setPage("product");
        return;
    }

    const qtyButton = event.target.closest("[data-qty]");
    if (qtyButton) {
        const product = selectedProduct();
        if (!product) return;
        state.qty = qtyButton.dataset.qty === "-" ? Math.max(1, state.qty - 1) : Math.min(product.stock, state.qty + 1);
        render();
        return;
    }

    if (event.target.closest("[data-checkout]")) {
        if (!state.user) setPage("auth");
        else setPage("checkout");
        return;
    }

    if (event.target.closest("[data-cart-checkout]")) {
        const item = state.cart[0];
        if (!item) return;
        state.selectedId = item.productId;
        state.qty = item.quantity;
        setPage("checkout");
        return;
    }

    if (event.target.closest("[data-continue-payment]")) {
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

    if (event.target.closest("[data-submit-order]")) submitOrder();

    const timerAction = event.target.closest("[data-timer-action]");
    if (timerAction) {
        if (timerAction.dataset.timerAction === "reset-all") {
            updateTimers({ mode: "reset", minutes: Number(state.timerForm.resetHours) * 60 });
        } else {
            updateTimers({ mode: "extend", minutes: Number(state.timerForm.minutes) });
        }
        return;
    }

    const productExtend = event.target.closest("[data-product-extend]");
    if (productExtend) {
        updateTimers({ mode: "extend", productId: Number(productExtend.dataset.productExtend), minutes: 15 });
        return;
    }

    const productReset = event.target.closest("[data-product-reset]");
    if (productReset) {
        updateTimers({ mode: "reset", productId: Number(productReset.dataset.productReset), minutes: 180 });
    }
});

document.addEventListener("input", (event) => {
    const field = event.target.closest("[data-field]");
    if (field) state.form[field.dataset.field] = field.value;

    const authField = event.target.closest("[data-auth-field]");
    if (authField) state.authForm[authField.dataset.authField] = authField.value;

    const paymentField = event.target.closest("[data-payment-field]");
    if (paymentField) state.paymentForm[paymentField.dataset.paymentField] = paymentField.value;

    const timerField = event.target.closest("[data-timer-field]");
    if (timerField) state.timerForm[timerField.dataset.timerField] = Number(timerField.value || 0);
});

setInterval(() => {
    document.querySelectorAll("[data-product-timer]").forEach((node) => {
        const product = state.products.find((item) => item.id === Number(node.dataset.productTimer));
        if (!product) return;
        const time = fmtT(secondsLeft(product));
        node.textContent = `${time.h}:${time.m}:${time.s}`;
    });
    const sale = state.products[0];
    if (sale) {
        const time = fmtT(secondsLeft(sale));
        document.querySelectorAll("[data-timer]").forEach((node) => {
            node.textContent = `${time.h}:${time.m}:${time.s}`;
        });
        Object.entries(time).forEach(([key, value]) => {
            document.querySelectorAll(`[data-countdown="${key}"]`).forEach((node) => {
                node.textContent = value;
            });
        });
    }
}, 1000);

loadState();
