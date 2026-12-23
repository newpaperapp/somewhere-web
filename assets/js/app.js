/* ============================================================================
   SOMEWHERE — Editorial Interactions, Theme Sync & Production Routing
   ============================================================================ */
(function () {
  const THEME_KEY = "somewhere-theme";
  const SCHEME_KEY = "somewhere-color-scheme";
  const mediaDark = window.matchMedia("(prefers-color-scheme: dark)");

  /* ---- 1. Color Scheme / Theme Sync (Editorial + Legal Pages) ------------ */
  function storedScheme() {
    try {
      const s = localStorage.getItem(THEME_KEY) || localStorage.getItem(SCHEME_KEY);
      return s === "light" || s === "dark" ? s : null;
    } catch (_) {
      return null;
    }
  }

  function effectiveScheme() {
    return storedScheme() || (mediaDark.matches ? "dark" : "light");
  }

  function applyColorScheme(value) {
    const meta = document.querySelector('meta[name="color-scheme"]');
    if (meta) meta.setAttribute("content", value || "light dark");
    const resolved = value || (mediaDark.matches ? "dark" : "light");
    document.documentElement.setAttribute("data-theme", resolved);
    const themeMeta = document.querySelector('meta[name="theme-color"]');
    if (themeMeta) {
      themeMeta.setAttribute("content", resolved === "dark" ? "#111113" : "#ffffff");
    }
  }

  function toggleColorScheme() {
    const next = effectiveScheme() === "dark" ? "light" : "dark";
    const sys = mediaDark.matches ? "dark" : "light";
    try {
      if (next === sys) {
        localStorage.removeItem(THEME_KEY);
        localStorage.removeItem(SCHEME_KEY);
      } else {
        localStorage.setItem(THEME_KEY, next);
        localStorage.setItem(SCHEME_KEY, next);
      }
    } catch (_) {}
    applyColorScheme(next === sys ? null : next);
  }

  mediaDark.addEventListener("change", () => {
    if (!storedScheme()) applyColorScheme(null);
  });

  /* ---- 2. Store Links, QR Codes & Email Copy ----------------------------- */
  function wireStoreLinks() {
    const cfg = window.SOMEWHERE || {};
    document.querySelectorAll("[data-store='ios']").forEach((a) => {
      if (cfg.APP_STORE_URL) a.href = cfg.APP_STORE_URL;
    });
    document.querySelectorAll("[data-store='android']").forEach((a) => {
      if (cfg.PLAY_STORE_URL) a.href = cfg.PLAY_STORE_URL;
    });
  }

  // Keeps the campaign of a campaign landing page (config.js) on the next page.
  function withCampaign(href) {
    const campaign = (window.SOMEWHERE || {}).CAMPAIGN;
    if (!campaign) return href;
    const url = new URL(href, window.location.href);
    url.searchParams.set("c", campaign);
    return url.href;
  }

  function wireCampaignLinks() {
    if (!(window.SOMEWHERE || {}).CAMPAIGN) return;
    // Runs on click, so links added later (such as the language banner) are covered too.
    const keepCampaign = (e) => {
      const link = e.target.closest("a[href]");
      if (!link || link.origin !== window.location.origin || link.getAttribute("href").startsWith("#")) return;
      link.href = withCampaign(link.href);
    };
    document.addEventListener("click", keepCampaign, true);
    document.addEventListener("auxclick", keepCampaign, true);
  }

  function wireQRCodes() {
    if (typeof qrcode !== "function") return;
    document.querySelectorAll("[data-qr]").forEach((el) => {
      if (el.dataset.qrDone) return;
      const target = el.getAttribute("data-qr");
      if (!target) return;
      let url = target;
      try {
        url = withCampaign(new URL(target, window.location.href).href);
      } catch (_) {}
      const qr = qrcode(0, "M");
      qr.addData(url);
      qr.make();
      el.innerHTML = qr.createSvgTag({ cellSize: 4, scalable: true });
      el.dataset.qrDone = "1";
    });
  }

  function wireCopyButtons() {
    document.querySelectorAll("[data-copy-text]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const text = btn.getAttribute("data-copy-text");
        if (!text) return;
        try {
          if (navigator.clipboard && window.isSecureContext) {
            await navigator.clipboard.writeText(text);
          } else {
            const ta = document.createElement("textarea");
            ta.value = text;
            ta.style.position = "fixed";
            ta.style.opacity = "0";
            document.body.appendChild(ta);
            ta.select();
            document.execCommand("copy");
            ta.remove();
          }
          btn.classList.add("is-copied");
          setTimeout(() => btn.classList.remove("is-copied"), 1300);
        } catch (_) {
          window.prompt("Copy email:", text);
        }
      });
    });
  }

  /* ---- 3. Legal Regional Routing (saved choice / EU-EN / ZH-EN) ---------- */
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

  /* ---- 4. Native <dialog> with closedby="any" Fallback ------------------- */
  function wireDialogs() {
    document.querySelectorAll("[data-open-dialog]").forEach((trigger) => {
      trigger.addEventListener("click", () => {
        const dialog = document.getElementById(trigger.getAttribute("data-open-dialog"));
        if (dialog && typeof dialog.showModal === "function") {
          dialog.showModal();
          wireQRCodes();
        }
      });
    });

    document.querySelectorAll("dialog").forEach((dialog) => {
      dialog.querySelectorAll("[data-close-dialog], a[href^='#']").forEach((el) => {
        el.addEventListener("click", () => dialog.close());
      });
      if (!("closedBy" in dialog)) {
        dialog.addEventListener("click", (e) => {
          if (e.target !== dialog) return;
          const r = dialog.getBoundingClientRect();
          if (
            e.clientX < r.left ||
            e.clientX > r.right ||
            e.clientY < r.top ||
            e.clientY > r.bottom
          ) {
            dialog.close();
          }
        });
      }
    });
  }

  /* ---- 5. Hairline Header Scroll & Subtle Reveal ------------------------- */
  function wireHeaderAndReveal() {
    const header = document.querySelector(".site-header");
    if (header && !header.classList.contains("site-header--bordered")) {
      const update = () => header.classList.toggle("is-scrolled", window.scrollY > 12);
      update();
      window.addEventListener("scroll", update, { passive: true });
    }

    const els = document.querySelectorAll("[data-reveal]");
    if (!els.length) return;
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduced || !("IntersectionObserver" in window)) {
      els.forEach((el) => el.classList.add("is-visible"));
      return;
    }

    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            io.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.02, rootMargin: "0px 0px 140px 0px" }
    );
    els.forEach((el) => io.observe(el));
  }

  /* ---- 6. Hero Real-Screen Switcher (ARIA Tabs) -------------------------- */
  function wireHeroSwitcher() {
    const tablist = document.querySelector("[data-hero-switcher]");
    if (!tablist) return;
    const tabs = Array.from(tablist.querySelectorAll('[role="tab"]'));
    const panels = tabs.map((t) => document.getElementById(t.getAttribute("data-screen-panel")));

    function select(idx, focus) {
      tabs.forEach((tab, i) => {
        const active = i === idx;
        tab.setAttribute("aria-selected", String(active));
        tab.tabIndex = active ? 0 : -1;
        const p = panels[i];
        if (p) p.classList.toggle("hidden", !active);
      });
      if (focus && tabs[idx]) tabs[idx].focus();
    }

    tabs.forEach((tab, idx) => {
      tab.addEventListener("click", () => select(idx, false));
      tab.addEventListener("keydown", (e) => {
        let next = null;
        if (e.key === "ArrowRight") next = (idx + 1) % tabs.length;
        else if (e.key === "ArrowLeft") next = (idx - 1 + tabs.length) % tabs.length;
        else if (e.key === "Home") next = 0;
        else if (e.key === "End") next = tabs.length - 1;
        if (next !== null) {
          e.preventDefault();
          select(next, true);
        }
      });
    });
  }

  /* ---- 7. AI Real Prompt Chips ------------------------------------------- */
  function wireAiPrompts() {
    const reply = document.getElementById("ai-prompt-reply");
    const btns = Array.from(document.querySelectorAll("[data-ai-prompt]"));
    if (!reply || !btns.length) return;

    let activeBtn = btns.find((b) => b.getAttribute("aria-pressed") === "true") || btns[0];
    const render = () => {
      const replyKey = activeBtn.getAttribute("data-i18n-reply");
      const text =
        (replyKey && window.SomewhereI18N && window.SomewhereI18N.get(replyKey)) ||
        activeBtn.getAttribute("data-reply") ||
        "";
      if (text) reply.textContent = text;
      btns.forEach((b) => {
        b.setAttribute("aria-pressed", String(b === activeBtn));
      });
    };

    btns.forEach((b) => {
      b.addEventListener("click", () => {
        activeBtn = b;
        render();
      });
    });

    render();
    window.addEventListener("somewhere:langchange", render);
  }

  /* ---- 8. Toggle Groups & LiveActivitiesGateImages.kt Ellipsis Fit ------- */
  function fitLiveImageOverlays() {
    document.querySelectorAll(".live-card__overlay text[data-max-width]").forEach((el) => {
      const maxW = parseFloat(el.getAttribute("data-max-width"));
      if (!maxW || typeof el.getComputedTextLength !== "function") return;
      const key = el.getAttribute("data-i18n");
      const full =
        (key && window.SomewhereI18N && window.SomewhereI18N.get(key)) ||
        el.dataset.fullText ||
        el.textContent ||
        "";
      el.dataset.fullText = full;
      el.textContent = full;
      const measured = el.getComputedTextLength();
      if (!measured || measured <= maxW) return;
      let lo = 0;
      let hi = full.length;
      while (lo < hi) {
        const mid = Math.ceil((lo + hi) / 2);
        el.textContent = full.slice(0, mid).trimEnd() + "…";
        if (el.getComputedTextLength() <= maxW) lo = mid;
        else hi = mid - 1;
      }
      el.textContent = full.slice(0, Math.max(1, lo)).trimEnd() + "…";
    });
  }

  function wireToggleGroups() {
    document.querySelectorAll("[data-toggle-group]").forEach((group) => {
      const btns = Array.from(group.querySelectorAll("[data-toggle-target]"));
      btns.forEach((btn) => {
        btn.addEventListener("click", () => {
          btns.forEach((b) => {
            const active = b === btn;
            b.setAttribute("aria-pressed", String(active));
            const panel = document.getElementById(b.dataset.toggleTarget);
            if (panel) panel.classList.toggle("hidden", !active);
          });
          fitLiveImageOverlays();
        });
      });
    });

    fitLiveImageOverlays();
    window.addEventListener("somewhere:langchange", fitLiveImageOverlays);
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(fitLiveImageOverlays);
    }
  }

  /* ---- 9. FAQ Accordion Expand/Collapse All ------------------------------ */
  function wireFaq() {
    document.querySelectorAll("[data-faq-section]").forEach((section) => {
      const btn = section.querySelector("[data-faq-toggle-all]");
      const items = Array.from(section.querySelectorAll(".faq-accordion > details"));
      if (!btn || !items.length) return;
      const sync = () => btn.setAttribute("aria-expanded", String(items.every((d) => d.open)));
      btn.addEventListener("click", () => {
        const expand = btn.getAttribute("aria-expanded") !== "true";
        items.forEach((d) => { d.open = expand; });
        sync();
      });
      items.forEach((d) => d.addEventListener("toggle", sync));
      sync();
    });
  }

  /* ---- 11. What's New Major Version Filter ------------------------------- */
  function wireReleaseFilters() {
    const btns = Array.from(document.querySelectorAll("[data-ver-filter]"));
    const cards = Array.from(document.querySelectorAll(".news-list > .news-card"));
    if (!btns.length || !cards.length) return;
    btns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const ver = btn.dataset.verFilter;
        btns.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
        cards.forEach((card) => {
          const heading = card.querySelector(".news-card__version");
          const v = heading ? heading.textContent.trim().replace(/^v/i, "") : "";
          const show = ver === "all" || v.startsWith(ver + ".");
          card.classList.toggle("hidden", !show);
        });
      });
    });
  }

  /* ---- 12. Static Route Language Switchers (Feature / Notices / News) ---- */
  function wireRouteLanguages() {
    document.querySelectorAll("[data-feature-language], [data-route-language]").forEach((select) => {
      if (select.dataset.routeLangBound) return;
      select.dataset.routeLangBound = "1";
      select.addEventListener("change", () => {
        try {
          localStorage.setItem("somewhere-lang-explicit", select.value);
          localStorage.setItem("somewhere-lang", select.value);
        } catch (_) {}
        const option = select.selectedOptions && select.selectedOptions[0];
        if (option && option.dataset.href) {
          window.location.assign(withCampaign(option.dataset.href));
        }
      });
    });
  }

  /* ---- Init -------------------------------------------------------------- */
  document.addEventListener("DOMContentLoaded", () => {
    applyColorScheme(storedScheme());
    if (window.SomewhereI18N && !document.documentElement.hasAttribute("data-page-lang")) {
      window.SomewhereI18N.applyLang(window.SomewhereI18N.detectLang());
    }

    document.querySelectorAll('[data-action="toggle-theme"]').forEach((b) => b.addEventListener("click", toggleColorScheme));
    document.querySelectorAll('[data-action="change-lang"]').forEach((sel) => {
      if (sel.dataset.landingLangBound) return;
      sel.addEventListener("change", () => {
        if (window.SomewhereI18N) window.SomewhereI18N.selectLang(sel.value);
      });
    });

    wireStoreLinks();
    wireCampaignLinks();
    wireLegalLinks();
    wireQRCodes();
    wireCopyButtons();
    wireDialogs();
    wireHeaderAndReveal();
    wireHeroSwitcher();
    wireAiPrompts();
    wireToggleGroups();
    wireFaq();
    wireReleaseFilters();
    wireRouteLanguages();
  });
})();
