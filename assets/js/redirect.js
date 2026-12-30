/* ============================================================
   Somewhere — smart store redirect
   Android  -> Google Play
   iOS      -> App Store
   Other    -> show both buttons (no auto-redirect)
   ============================================================ */
(function () {
  const cfg = window.SOMEWHERE || {};
  const ua = navigator.userAgent || navigator.vendor || "";

  const isAndroid = /android/i.test(ua);
  // iPadOS 13+ reports as Mac; detect touch to disambiguate.
  const isIOS =
    /iPad|iPhone|iPod/.test(ua) ||
    (/Macintosh/.test(ua) && "ontouchend" in document);

  // QR codes link to /download?src=qr (web-qr) or /download?src=trip-viewer-qr (web-trip-viewer-qr).
  const src = new URLSearchParams(window.location.search).get("src");

  let target = null;
  if (isAndroid) {
    if (src === "trip-viewer-qr" && cfg.PLAY_STORE_TRIP_VIEWER_QR_URL) {
      target = cfg.PLAY_STORE_TRIP_VIEWER_QR_URL;
    } else if (src === "qr") {
      target = cfg.PLAY_STORE_QR_URL;
    } else {
      target = cfg.PLAY_STORE_REDIRECT_URL;
    }
  } else if (isIOS) {
    if (src === "trip-viewer-qr" && cfg.APP_STORE_TRIP_VIEWER_QR_URL) {
      target = cfg.APP_STORE_TRIP_VIEWER_QR_URL;
    } else if (src === "qr") {
      target = cfg.APP_STORE_QR_URL;
    } else {
      target = cfg.APP_STORE_REDIRECT_URL;
    }
  }

  if (target) {
    document.documentElement.classList.add("redirect--auto");
    window.location.replace(target);
  } else {
    // desktop / unknown: hide spinner, show manual choices
    document.addEventListener("DOMContentLoaded", function () {
      const auto = document.getElementById("auto-state");
      const manual = document.getElementById("manual-state");
      if (auto) auto.classList.add("hidden");
      if (manual) manual.classList.remove("hidden");
    });
  }
})();
