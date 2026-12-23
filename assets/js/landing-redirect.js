/* Send returning visitors from the default Korean page to their chosen language page,
   and on every localized static page suggest the browser's language without
   redirecting crawlers. Self-contained so static pages need not load i18n.js. */
(function () {
  const allSupported = ["ko", "en", "ja", "zh-CN", "zh-TW", "fr", "de", "es"];
  const explicitKey = "somewhere-lang-explicit";
  const storedKey = "somewhere-lang";
  const dismissedKey = "somewhere-lang-banner-dismissed";
  const bannerCopy = {
    ko: { message: "이 페이지는 한국어로도 볼 수 있어요", action: "한국어로 보기", close: "닫기" },
    en: { message: "This page is also available in English", action: "View in English", close: "Close" },
    ja: { message: "このページは日本語でもご覧いただけます", action: "日本語で見る", close: "閉じる" },
    "zh-CN": { message: "此页面也提供简体中文版本", action: "查看简体中文版", close: "关闭" },
    "zh-TW": { message: "此頁面也提供繁體中文版本", action: "查看繁體中文版", close: "關閉" },
    fr: { message: "Cette page est aussi disponible en français", action: "Voir en français", close: "Fermer" },
    de: { message: "Diese Seite gibt es auch auf Deutsch", action: "Auf Deutsch ansehen", close: "Schließen" },
    es: { message: "Esta página también está disponible en español", action: "Ver en español", close: "Cerrar" },
  };

  const root = document.documentElement;
  const pageBase = root.getAttribute("data-page-base") || "";
  // Set by the build on campaign landing pages (CAMPAIGN_PAGES in config.js).
  const campaign = root.getAttribute("data-campaign");
  const pageLangsAttr = root.getAttribute("data-page-langs");
  const supported = pageLangsAttr
    ? pageLangsAttr.split(",").map((v) => v.trim()).filter(Boolean)
    : allSupported;

  function normalize(value, pool, resolveBareZh) {
    const allowed = pool || allSupported;
    let raw = String(value || "").trim().replace(/_/g, "-").toLowerCase();
    if (!raw) return null;
    if (resolveBareZh && raw === "zh") {
      const browserZh = (navigator.languages || []).find((lang) => /^zh/i.test(lang));
      if (browserZh) raw = browserZh.replace(/_/g, "-").toLowerCase();
    }
    const exact = allowed.find((language) => language.toLowerCase() === raw);
    if (exact) return exact;
    let mapped = null;
    if (raw.startsWith("ko")) mapped = "ko";
    else if (raw.startsWith("ja")) mapped = "ja";
    else if (raw.startsWith("fr")) mapped = "fr";
    else if (raw.startsWith("de")) mapped = "de";
    else if (raw.startsWith("es")) mapped = "es";
    else if (raw.startsWith("zh")) mapped = /(?:-tw|-hk|-mo|hant)/.test(raw) ? "zh-TW" : "zh-CN";
    else if (raw.startsWith("en")) mapped = "en";
    if (!mapped) return null;
    if (allowed.includes(mapped)) return mapped;
    return allowed.includes("en") ? "en" : null;
  }

  const pageLanguage = normalize(root.getAttribute("data-page-lang"), supported);
  if (!pageLanguage) return;

  function localizedPath(language) {
    let dest;
    if (pageBase === "import-place") {
      dest = language === "ko" ? "/import-place" : "/en/import-place/";
    } else {
      dest = language === "ko" ? "/" : `/${language.toLowerCase()}/`;
    }
    const params = new URLSearchParams(window.location.search);
    params.delete("lang");
    if (campaign) params.set("c", campaign);
    const qs = params.toString();
    return `${dest}${qs ? "?" + qs : ""}${window.location.hash}`;
  }

  function readStorage(key) {
    try { return localStorage.getItem(key); } catch (_) { return null; }
  }

  function writeStorage(key, value) {
    try { localStorage.setItem(key, value); } catch (_) { /* Browser storage is optional. */ }
  }

  const queryLangParam = new URLSearchParams(window.location.search).get("lang");
  const queryLanguage = queryLangParam
    ? (normalize(queryLangParam, supported, true) || (supported.includes("en") ? "en" : pageLanguage))
    : null;
  if (queryLanguage && queryLanguage !== pageLanguage) {
    window.location.replace(localizedPath(queryLanguage));
    return;
  }

  const explicit = normalize(readStorage(explicitKey), supported);
  const path = window.location.pathname.replace(/\/+$/, "") || "/";
  const isDefaultRoot = pageBase === "import-place"
    ? (path === "/import-place" || path === "/import-place.html")
    : (path === "/" || path === "/index.html");

  const preferences = Array.isArray(navigator.languages) && navigator.languages.length
    ? navigator.languages
    : [navigator.language || "en"];
  let browserLanguage = null;
  for (const preference of preferences) {
    browserLanguage = normalize(preference, supported);
    if (browserLanguage) break;
  }

  if ((isDefaultRoot || campaign) && !queryLanguage) {
    // The old site saved its Korean root page as if it were a user choice, so
    // a saved "ko" is not treated as a preference here.
    const saved = normalize(readStorage(storedKey), supported);
    let automatic = saved && saved !== "ko" ? saved : null;
    // Campaign links follow the browser's language. The saved value can come from merely opening
    // a legal page, so it is ignored there and on the root page a campaign link leads to (?c=).
    if (campaign) automatic = browserLanguage;
    else if (new URLSearchParams(window.location.search).has("c")) automatic = null;
    const preferred = explicit || automatic;
    if (preferred && preferred !== pageLanguage) {
      window.location.replace(localizedPath(preferred));
      return;
    }
  }

  function wireLanguagePicker() {
    document.querySelectorAll("[data-action='change-lang']").forEach((select) => {
      if (select.dataset.landingLangBound) return;
      select.dataset.landingLangBound = "1";
      select.addEventListener("change", () => {
        const next = normalize(select.value, supported) || "en";
        writeStorage(explicitKey, next);
        writeStorage(storedKey, next);
        if (next !== pageLanguage) {
          window.location.assign(localizedPath(next));
        }
      });
    });
  }

  const suggested = explicit || browserLanguage || (supported.includes("en") ? "en" : pageLanguage);
  const shouldShowBanner = !queryLanguage && suggested !== pageLanguage && readStorage(dismissedKey) !== suggested;

  function showBanner() {
    if (!shouldShowBanner) return;
    const copy = bannerCopy[suggested] || bannerCopy.en;
    if (!copy || !copy.message) return;

    const banner = document.createElement("div");
    banner.className = "lang-banner";
    banner.setAttribute("role", "region");
    banner.setAttribute("aria-label", copy.message);
    banner.lang = suggested;

    const text = document.createElement("span");
    text.className = "lang-banner__text";
    text.textContent = copy.message;

    const action = document.createElement("a");
    action.className = "lang-banner__action";
    action.href = localizedPath(suggested);
    action.textContent = copy.action;
    action.addEventListener("click", () => {
      writeStorage(explicitKey, suggested);
      writeStorage(storedKey, suggested);
    });

    const close = document.createElement("button");
    close.type = "button";
    close.className = "lang-banner__close";
    close.setAttribute("aria-label", copy.close);
    const svgNS = "http://www.w3.org/2000/svg";
    const icon = document.createElementNS(svgNS, "svg");
    icon.setAttribute("viewBox", "0 0 24 24");
    icon.setAttribute("aria-hidden", "true");
    const cross = document.createElementNS(svgNS, "path");
    cross.setAttribute("d", "M6 6l12 12M18 6L6 18");
    icon.appendChild(cross);
    close.appendChild(icon);
    close.addEventListener("click", () => {
      writeStorage(dismissedKey, suggested);
      banner.remove();
    });

    banner.append(text, action, close);
    document.body.appendChild(banner);
  }

  function onReady() {
    wireLanguagePicker();
    showBanner();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", onReady);
  } else {
    onReady();
  }
})();
