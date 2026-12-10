/* Redirect explicit ?lang= links (for example from the mobile app's in-app browser)
   to the matching static localized alternate URL without modifying stored site language.
   Crawlers and direct visitors without ?lang= see no redirect. */
(function () {
  const params = new URLSearchParams(window.location.search);
  const param = params.get("lang");
  if (!param) return;

  function resolveLang(raw) {
    let value = String(raw || "").trim().replace(/_/g, "-").toLowerCase();
    // Android reports Chinese as a bare "zh", so check the browser's Chinese variant.
    if (value === "zh") {
      const browserZh = (navigator.languages || []).find((lang) => /^zh/i.test(lang));
      if (browserZh) value = browserZh.replace(/_/g, "-").toLowerCase();
    }
    if (value.startsWith("ko")) return "ko";
    if (value.startsWith("ja")) return "ja";
    if (value.startsWith("fr")) return "fr";
    if (value.startsWith("de")) return "de";
    if (value.startsWith("es")) return "es";
    if (value.startsWith("zh")) return /(?:-tw|-hk|-mo|hant)/.test(value) ? "zh-TW" : "zh-CN";
    return "en";
  }

  const target = resolveLang(param);
  const current = (document.documentElement.getAttribute("lang") || "").trim();
  if (current.toLowerCase() === target.toLowerCase()) return;

  function alternateHref(lang) {
    const link = document.querySelector(`link[rel="alternate"][hreflang="${lang}"]`);
    if (!link || !link.href) return null;
    try {
      const url = new URL(link.href);
      if (url.origin === window.location.origin || url.hostname === "npsomewhere.com") {
        return url.pathname;
      }
    } catch (_) {}
    return null;
  }

  const dest = alternateHref(target) || alternateHref("en");
  if (dest && dest !== window.location.pathname) {
    params.delete("lang");
    const rest = params.toString();
    window.location.replace(dest + (rest ? "?" + rest : "") + window.location.hash);
  }
})();
