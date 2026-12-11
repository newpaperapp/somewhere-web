/* ============================================================
   Somewhere — page behaviour: theme, language, store links, reveal
   ============================================================ */
(function () {
  const THEME_KEY = "somewhere-theme";

  function localized(key, fallback) {
    if (window.SomewhereI18N && typeof window.SomewhereI18N.get === "function") {
      return window.SomewhereI18N.get(key) || fallback;
    }
    return fallback;
  }

  /* ---- Theme (light / dark) ---------------------------------------------- */
  function currentTheme() {
    try {
      const saved = localStorage.getItem(THEME_KEY);
      if (saved === "dark" || saved === "light") return saved;
    } catch (_) { /* Storage can be unavailable in private browsing. */ }
    return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    try {
      localStorage.setItem(THEME_KEY, theme);
      localStorage.setItem("somewhere-color-scheme", theme);
    } catch (_) { /* Optional preference. */ }
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", theme === "dark" ? "#111113" : "#ffffff");
    document.querySelectorAll("[data-theme-icon]").forEach((el) => {
      el.querySelector(".ico-sun").classList.toggle("hidden", theme === "light");
      el.querySelector(".ico-moon").classList.toggle("hidden", theme === "dark");
    });
  }

  /* ---- Store links ------------------------------------------------------- */
  async function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      return;
    }

    const textarea = document.createElement("textarea");
    textarea.value = text;
    textarea.setAttribute("readonly", "");
    textarea.className = "copy-helper-textarea";
    textarea.tabIndex = -1;
    textarea.setAttribute("aria-hidden", "true");
    document.body.appendChild(textarea);
    textarea.select();
    document.execCommand("copy");
    textarea.remove();
  }

  function copyButtonIcon(copied) {
    return copied
      ? '<svg class="copy-btn__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12 4 4L19 6" /></svg>'
      : '<svg class="copy-btn__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="8" y="8" width="13" height="13" rx="2" /><path d="M16 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h3" /></svg>';
  }

  function wireStoreLinks() {
    const cfg = window.SOMEWHERE || {};
    document.querySelectorAll("[data-store='ios']").forEach((a) => {
      if (a.classList.contains("store-badge--disabled") || a.getAttribute("aria-disabled") === "true") {
        a.removeAttribute("href");
        return;
      }
      if (cfg.APP_STORE_URL) a.href = cfg.APP_STORE_URL;
    });
    document.querySelectorAll("[data-store='android']").forEach((a) => {
      if (a.classList.contains("store-badge--disabled") || a.getAttribute("aria-disabled") === "true") {
        a.removeAttribute("href");
        return;
      }
      if (cfg.PLAY_STORE_URL) a.href = cfg.PLAY_STORE_URL;
    });
    document.querySelectorAll("[data-contact-email]").forEach((el) => {
      if (!el.textContent.trim() && cfg.CONTACT_EMAIL) el.textContent = cfg.CONTACT_EMAIL;
      el.removeAttribute("role");
      el.removeAttribute("tabindex");
      const copyButton = el.nextElementSibling;
      const copyLabel =
        el.getAttribute("data-copy-email-label") ||
        localized("footer.copyEmail", "Copy email address");

      // Keep an existing copy button localized after a language change.
      if (copyButton && copyButton.classList.contains("copy-btn")) {
        copyButton.setAttribute("aria-label", copyLabel);
        return;
      }

      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "copy-btn";
      btn.setAttribute("aria-label", copyLabel);
      btn.innerHTML = copyButtonIcon(false);
      el.insertAdjacentElement("afterend", btn);

      btn.addEventListener("click", async function () {
        const email = el.textContent.trim() || cfg.CONTACT_EMAIL || "contact@npsomewhere.com";
        try {
          await copyText(email);
          btn.innerHTML = copyButtonIcon(true);
          btn.classList.add("is-copied");
          window.setTimeout(function () {
            btn.innerHTML = copyButtonIcon(false);
            btn.classList.remove("is-copied");
          }, 1200);
        } catch (_) {
          window.prompt(btn.getAttribute("aria-label"), email);
        }
      });
    });
    document.querySelectorAll("[data-developer]").forEach((el) => {
      if (cfg.DEVELOPER) el.textContent = cfg.DEVELOPER;
    });
  }

  /* ---- QR codes ---------------------------------------------------------- */
  // Renders a QR for any [data-qr] element. The value is resolved against the
  // current location, so the code always points at this deployment (works on
  // localhost, github.io, or a custom domain) and the linked page branches by OS.
  function wireQRCodes() {
    if (typeof qrcode !== "function") return;
    document.querySelectorAll("[data-qr]").forEach((el) => {
      if (el.dataset.qrDone) return;
      const target = el.getAttribute("data-qr");
      if (!target) return;
      let url;
      try {
        url = new URL(target, window.location.href).href;
      } catch (_) {
        url = target;
      }
      const qr = qrcode(0, "M");
      qr.addData(url);
      qr.make();
      el.innerHTML = qr.createSvgTag({ cellSize: 4, scalable: true });
      el.dataset.qrDone = "1";
    });
  }

  /* ---- Nav reveal (home page only: hidden at top, shows after scroll) ----- */
  function wireNavReveal() {
    // Other pages keep the nav always visible (sticky); only the home page hides it.
    if (!document.body.classList.contains("is-home")) return;
    const nav = document.querySelector(".nav");
    if (!nav) return;
    const THRESHOLD = 80;
    function update() {
      nav.classList.toggle("nav--visible", window.scrollY > THRESHOLD);
    }
    update();
    window.addEventListener("scroll", update, { passive: true });
  }

  /* ---- Scroll reveal ----------------------------------------------------- */
  function wireReveal() {
    const els = document.querySelectorAll(".reveal");
    if (!("IntersectionObserver" in window) || !els.length) {
      els.forEach((el) => el.classList.add("in"));
      return;
    }
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (e.isIntersecting) {
            e.target.classList.add("in");
            io.unobserve(e.target);
          }
        });
      },
      { threshold: 0.12 }
    );
    els.forEach((el) => {
      io.observe(el);
      el.classList.add("reveal--animated");
    });
  }

  /* ---- Legal regional routing (preserves saved choice / EU-EN / ZH-EN) --- */
  function wireLegalLinks() {
    const euEeaCountries = new Set([
      "AT", "BE", "BG", "CY", "CZ", "DE", "DK", "EE", "ES", "FI", "FR", "GR", "HR",
      "HU", "IE", "IS", "IT", "LI", "LT", "LU", "LV", "MT", "NL", "NO", "PL", "PT",
      "RO", "SE", "SI", "SK",
    ]);

    document.querySelectorAll("a[data-legal-route]").forEach((link) => {
      if (link.dataset.legalBound) return;
      link.dataset.legalBound = "1";
      link.addEventListener("click", function (e) {
        if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) {
          return;
        }
        const doc = link.getAttribute("data-legal-route");
        if (doc !== "privacy" && doc !== "terms") return;
        let savedRegion = null;
        try { savedRegion = localStorage.getItem("somewhere-legal-region"); } catch (_) {}
        const pageLang = (document.documentElement.getAttribute("lang") || "").toLowerCase();
        if (savedRegion && ["kr", "jp", "us", "eu"].includes(savedRegion)) {
          e.preventDefault();
          window.location.assign(`/${doc}/`);
          return;
        }
        if (pageLang.startsWith("zh")) {
          e.preventDefault();
          window.location.assign(`/${doc}.html?lang=en`);
          return;
        }
        if (pageLang === "en") {
          let region = null;
          try { region = new Intl.Locale(navigator.language || "en").region; } catch (_) {}
          if (region && euEeaCountries.has(region)) {
            e.preventDefault();
            window.location.assign(`/eu/${doc}.html`);
          }
        }
      });
    });
  }

  /* ---- QR scroll --------------------------------------------------------- */
  function wireQRScroll() {
    document.querySelectorAll("[data-action='scroll-to-qr']").forEach((btn) => {
      btn.addEventListener("click", function (e) {
        const qrEl =
          document.getElementById("qr") ||
          document.querySelector(".cta__qr") ||
          document.getElementById("download");
        if (!qrEl) return;
        e.preventDefault();
        const prefersReducedMotion =
          window.matchMedia &&
          window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        qrEl.scrollIntoView({
          behavior: prefersReducedMotion ? "auto" : "smooth",
          block: "center",
        });

        const qrContainer = document.querySelector(".cta__qr");
        if (qrContainer && !prefersReducedMotion) {
          qrContainer.classList.remove("is-highlighted");
          void qrContainer.offsetWidth;
          qrContainer.classList.add("is-highlighted");
          window.setTimeout(function () {
            qrContainer.classList.remove("is-highlighted");
          }, 1200);
        }

        if (window.history && window.history.pushState) {
          window.history.pushState(null, "", "#qr");
        }
      });
    });
  }

  window.SomewhereUI = Object.assign(window.SomewhereUI || {}, {
    refreshDynamicContent: function () {
      wireStoreLinks();
      wireQRCodes();
      wireQRScroll();
    },
  });

  window.addEventListener("somewhere:contentloaded", function () {
    window.SomewhereUI.refreshDynamicContent();
  });

  window.addEventListener("somewhere:langchange", function () {
    wireStoreLinks();
  });

  /* ---- Init -------------------------------------------------------------- */
  document.addEventListener("DOMContentLoaded", function () {
    applyTheme(currentTheme());

    if (window.SomewhereI18N) {
      window.SomewhereI18N.applyLang(window.SomewhereI18N.detectLang());
    }

    wireStoreLinks();
    wireLegalLinks();
    wireQRCodes();
    wireQRScroll();
    wireNavReveal();
    wireReveal();

    document.querySelectorAll("[data-action='change-lang']").forEach((select) => {
      select.addEventListener("change", function () {
        if (window.SomewhereI18N) window.SomewhereI18N.selectLang(select.value);
      });
    });

    document.querySelectorAll("[data-feature-language], [data-route-language]").forEach((select) => {
      if (select.dataset.routeLangBound) return;
      select.dataset.routeLangBound = "1";
      select.addEventListener("change", function () {
        try {
          localStorage.setItem("somewhere-lang-explicit", select.value);
          localStorage.setItem("somewhere-lang", select.value);
        } catch (_) {}
        const option = select.selectedOptions && select.selectedOptions[0];
        if (option && option.dataset.href) {
          window.location.assign(option.dataset.href);
        }
      });
    });

    document.querySelectorAll("[data-action='toggle-theme']").forEach((btn) => {
      btn.addEventListener("click", function () {
        applyTheme(
          document.documentElement.getAttribute("data-theme") === "dark"
            ? "light"
            : "dark"
        );
      });
    });
  });
})();
