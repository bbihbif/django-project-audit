const root = document.documentElement;
const header = document.querySelector("[data-header]");
const nav = document.querySelector("[data-nav]");
const progress = document.querySelector(".progress-bar");
const bookingList = document.querySelector("[data-booking-list]");
const statusBox = document.querySelector("[data-form-status]");
const modal = document.querySelector("[data-modal]");

const money = (value) => `NGN ${Number(value).toLocaleString("en-NG")}`;

setTimeout(() => document.querySelector("[data-preloader]")?.classList.add("hidden"), 550);

document.querySelector("[data-menu-toggle]")?.addEventListener("click", () => nav.classList.toggle("open"));
document.querySelector("[data-theme-toggle]")?.addEventListener("click", () => {
    const next = root.dataset.theme === "dark" ? "light" : "dark";
    root.dataset.theme = next;
    localStorage.setItem("velocity-theme", next);
});
root.dataset.theme = localStorage.getItem("velocity-theme") || "light";

window.addEventListener("scroll", () => {
    const scrollable = document.documentElement.scrollHeight - innerHeight;
    progress.style.width = `${scrollable > 0 ? (scrollY / scrollable) * 100 : 0}%`;
    header.classList.toggle("solid", scrollY > 60);
    document.querySelector("[data-back-top]").classList.toggle("show", scrollY > 500);
}, { passive: true });

document.querySelector("[data-back-top]")?.addEventListener("click", () => scrollTo({ top: 0, behavior: "smooth" }));

const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("visible");
        entry.target.querySelectorAll("[data-count]").forEach((counter) => animateCounter(counter));
        observer.unobserve(entry.target);
    });
}, { threshold: 0.18 });
document.querySelectorAll(".reveal").forEach((section) => observer.observe(section));

function animateCounter(node) {
    if (node.dataset.done) return;
    node.dataset.done = "true";
    const target = Number(node.dataset.count);
    let current = 0;
    const step = Math.max(1, Math.ceil(target / 45));
    const timer = setInterval(() => {
        current = Math.min(target, current + step);
        node.textContent = current.toLocaleString("en-US");
        if (current >= target) clearInterval(timer);
    }, 24);
}

document.querySelector("[data-package-filter]")?.addEventListener("click", (event) => {
    const button = event.target.closest("[data-filter]");
    if (!button) return;
    document.querySelectorAll("[data-filter]").forEach((item) => item.classList.toggle("active", item === button));
    document.querySelectorAll("[data-type]").forEach((card) => {
        card.hidden = button.dataset.filter !== "all" && card.dataset.type !== button.dataset.filter;
    });
});

document.addEventListener("click", (event) => {
    const book = event.target.closest("[data-book]");
    if (book) {
        document.querySelector('[name="package"]').value = book.dataset.book;
        document.querySelector("#contact").scrollIntoView({ behavior: "smooth" });
    }
    const gallery = event.target.closest("[data-gallery]");
    if (gallery) {
        modal.querySelector("[data-modal-title]").textContent = gallery.dataset.gallery;
        modal.classList.add("open");
    }
    if (event.target.closest("[data-modal-close]")) modal.classList.remove("open");
    const faq = event.target.closest("[data-faq]");
    if (faq) faq.classList.toggle("open");
});

function updateCalculator() {
    const base = Number(document.querySelector("[data-calc-package]").value);
    const extra = Number(document.querySelector("[data-calc-lessons]").value || 0) * 12000;
    document.querySelector("[data-calc-total]").textContent = money(base + extra);
}
document.querySelector("[data-calc-package]")?.addEventListener("input", updateCalculator);
document.querySelector("[data-calc-lessons]")?.addEventListener("input", updateCalculator);

function bookings() {
    return JSON.parse(localStorage.getItem("velocity-bookings") || "[]");
}

function renderBookings() {
    const rows = bookings();
    bookingList.innerHTML = rows.length
        ? rows.map((item) => `<article><strong>${item.name}</strong><span>${item.package} | ${item.phone}</span></article>`).join("")
        : "<p>No bookings saved yet.</p>";
}

document.querySelector("[data-booking-form]")?.addEventListener("submit", (event) => {
    event.preventDefault();
    const data = Object.fromEntries(new FormData(event.target).entries());
    const errors = [];
    if (!data.name.trim()) errors.push("Name is required.");
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(data.email)) errors.push("Enter a valid email.");
    if (String(data.phone).replace(/\D/g, "").length < 10) errors.push("Enter a valid phone number.");
    if (errors.length) {
        statusBox.textContent = errors.join(" ");
        statusBox.className = "form-status error";
        return;
    }
    localStorage.setItem("velocity-bookings", JSON.stringify([{ ...data, id: Date.now() }, ...bookings()].slice(0, 6)));
    statusBox.textContent = "Booking saved. The team can contact this lead immediately.";
    statusBox.className = "form-status success";
    event.target.reset();
    renderBookings();
});

let slide = 0;
setInterval(() => {
    const items = document.querySelectorAll("[data-carousel] article");
    if (!items.length) return;
    slide = (slide + 1) % items.length;
    items.forEach((item, index) => item.style.transform = `translateX(${(index - slide) * 104}%)`);
}, 3200);

renderBookings();
