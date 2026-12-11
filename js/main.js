// Theme toggle — remembers the visitor's choice; falls back to OS preference.
(function theme() {
  const root = document.documentElement;
  try {
    const saved = localStorage.getItem("theme");
    if (saved) root.dataset.theme = saved;
  } catch (_) {}

  const btn = document.querySelector("[data-theme-toggle]");
  if (!btn) return;
  btn.addEventListener("click", () => {
    const current =
      root.dataset.theme ||
      (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
    const next = current === "dark" ? "light" : "dark";
    root.dataset.theme = next;
    try { localStorage.setItem("theme", next); } catch (_) {}
  });
})();

// Header border once the page scrolls.
(function header() {
  const el = document.querySelector(".site-header");
  if (!el) return;
  const onScroll = () => el.classList.toggle("is-scrolled", window.scrollY > 8);
  onScroll();
  window.addEventListener("scroll", onScroll, { passive: true });
})();

// Fade-in on scroll for elements marked .reveal
(function reveal() {
  const items = document.querySelectorAll(".reveal");
  if (!("IntersectionObserver" in window)) {
    items.forEach((el) => el.classList.add("is-visible"));
    return;
  }
  const io = new IntersectionObserver(
    (entries) => entries.forEach((e) => {
      if (e.isIntersecting) { e.target.classList.add("is-visible"); io.unobserve(e.target); }
    }),
    { rootMargin: "0px 0px -10% 0px" }
  );
  items.forEach((el) => io.observe(el));
})();

// "Copy email" buttons: copy, then confirm with a toast
(function copyEmail() {
  const buttons = document.querySelectorAll("[data-copy]");
  if (!buttons.length) return;

  const toast = document.createElement("div");
  toast.className = "toast";
  toast.setAttribute("role", "status");
  toast.setAttribute("aria-live", "polite");
  toast.innerHTML =
    '<svg class="toast__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg><span class="toast__text"></span>';
  document.body.appendChild(toast);
  let timer;

  buttons.forEach((btn) => {
    btn.addEventListener("click", async () => {
      const email = btn.dataset.copy;
      try {
        await navigator.clipboard.writeText(email);
      } catch (_) {
        window.location.href = "mailto:" + email;
        return;
      }
      toast.querySelector(".toast__text").textContent = "Email copied to clipboard";
      toast.classList.add("is-visible");
      clearTimeout(timer);
      timer = setTimeout(() => toast.classList.remove("is-visible"), 2800);
    });
  });
})();

// Highlight the current chapter in case study navigation
(function chapters() {
  const links = [...document.querySelectorAll(".chapters ol a, .toc-menu ol a")];
  if (!links.length || !("IntersectionObserver" in window)) return;
  const io = new IntersectionObserver(
    (entries) => entries.forEach((e) => {
      if (!e.isIntersecting) return;
      links.forEach((a) => {
        const on = a.hash.slice(1) === e.target.id;
        a.classList.toggle("is-active", on);
      });
    }),
    { rootMargin: "-30% 0px -60% 0px" }
  );
  document.querySelectorAll(".chapter").forEach((s) => io.observe(s));
})();

// Mobile header menu (hamburger)
(function mobileNav() {
  const header = document.querySelector(".site-header");
  const btn = document.querySelector(".nav-toggle");
  if (!header || !btn) return;
  const set = (open) => {
    header.classList.toggle("nav-open", open);
    btn.setAttribute("aria-expanded", String(open));
    btn.setAttribute("aria-label", open ? "Close menu" : "Menu");
  };
  btn.addEventListener("click", () => set(!header.classList.contains("nav-open")));
  header.querySelectorAll(".nav-mobile a").forEach((a) => a.addEventListener("click", () => set(false)));
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") set(false); });
  // Close when tapping or clicking anywhere outside the header (menu + toggle)
  document.addEventListener("pointerdown", (e) => {
    if (header.classList.contains("nav-open") && !header.contains(e.target)) set(false);
  });
})();

// Mobile chapter menu: "Show ↓" / "Hide ↑"
(function tocMenu() {
  const btn = document.querySelector(".toc-bar__toggle");
  const menu = document.getElementById("toc-menu");
  if (!btn || !menu) return;
  const set = (open) => {
    menu.classList.toggle("is-open", open);
    btn.setAttribute("aria-expanded", String(open));
    btn.textContent = open ? "Hide ↑" : "Show ↓";
  };
  btn.addEventListener("click", () => set(!menu.classList.contains("is-open")));
  menu.querySelectorAll("a").forEach((a) => a.addEventListener("click", () => set(false)));
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") set(false); });
  // Close when tapping or clicking anywhere outside the dropdown and its toggle
  document.addEventListener("pointerdown", (e) => {
    if (menu.classList.contains("is-open") && !menu.contains(e.target) && !btn.contains(e.target)) set(false);
  });
})();

// Current year in footer
document.querySelectorAll("[data-year]").forEach((el) => (el.textContent = new Date().getFullYear()));
