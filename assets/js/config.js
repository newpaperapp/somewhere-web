/* ============================================================
   Somewhere — shared config
   Store links sourced from somewhere-kmp/core/utils/value.kt
   ============================================================ */
window.SOMEWHERE = {
  // Store badge clicks (web-badge)
  PLAY_STORE_URL:
    "https://play.google.com/store/apps/details?id=com.newpaperapp.somewhere&referrer=utm_source%3Dweb%26utm_medium%3Dbadge%26utm_campaign%3Dweb-badge",
  APP_STORE_URL: "https://apps.apple.com/app/apple-store/id6780403625?pt=129019852&ct=web-badge&mt=8",

  // Mobile auto-redirect from /download (web-download-redirect)
  PLAY_STORE_REDIRECT_URL:
    "https://play.google.com/store/apps/details?id=com.newpaperapp.somewhere&referrer=utm_source%3Dweb%26utm_medium%3Dredirect%26utm_campaign%3Dweb-download-redirect",
  APP_STORE_REDIRECT_URL: "https://apps.apple.com/app/apple-store/id6780403625?pt=129019852&ct=web-download-redirect&mt=8",

  // QR code scans (/download?src=qr)
  PLAY_STORE_QR_URL:
    "https://play.google.com/store/apps/details?id=com.newpaperapp.somewhere&referrer=utm_source%3Dweb%26utm_medium%3Dqr%26utm_campaign%3Dweb-qr",
  APP_STORE_QR_URL: "https://apps.apple.com/app/apple-store/id6780403625?pt=129019852&ct=web-qr&mt=8",

  // Web trip viewer (/s/) campaign links (web-trip-viewer / web-trip-viewer-qr)
  PLAY_STORE_TRIP_VIEWER_URL:
    "https://play.google.com/store/apps/details?id=com.newpaperapp.somewhere&referrer=utm_source%3Dweb%26utm_medium%3Dtrip_viewer%26utm_campaign%3Dweb-trip-viewer",
  APP_STORE_TRIP_VIEWER_URL: "https://apps.apple.com/app/apple-store/id6780403625?pt=129019852&ct=web-trip-viewer&mt=8",
  PLAY_STORE_TRIP_VIEWER_QR_URL:
    "https://play.google.com/store/apps/details?id=com.newpaperapp.somewhere&referrer=utm_source%3Dweb%26utm_medium%3Dtrip_viewer_qr%26utm_campaign%3Dweb-trip-viewer-qr",
  APP_STORE_TRIP_VIEWER_QR_URL: "https://apps.apple.com/app/apple-store/id6780403625?pt=129019852&ct=web-trip-viewer-qr&mt=8",

  // Public read-only Cloud Functions (asia-northeast3)
  PUBLIC_SHARE_API_URL:
    "https://asia-northeast3-somewhere-505011.cloudfunctions.net/getPublicTripShare",
  PUBLIC_INVITE_PREVIEW_API_URL:
    "https://asia-northeast3-somewhere-505011.cloudfunctions.net/getPublicTripInvitePreview",

  // Google Maps Embed API key (HTTP-referrer restricted to https://npsomewhere.com/*)
  GOOGLE_MAPS_EMBED_API_KEY: "AIzaSyDalDXAiN-PjsyhxsVKgnxSFKdtKDcGwYY",

  // Campaign landing pages: npsomewhere.com/<key>/ opens the home page in the visitor's language with these
  // store links. `lang` is used for link previews and for browsers in an unsupported language.
  // Names and links follow somewhere-business-docs/store-campaign-links.md.
  CAMPAIGN_PAGES: {
    "20261223-4apps": {
      lang: "en",
      APP_STORE_URL:
        "https://apps.apple.com/app/apple-store/id6780403625?pt=129019852&ct=threads-261223-en-4apps&mt=8",
      PLAY_STORE_URL:
        "https://play.google.com/store/apps/details?id=com.newpaperapp.somewhere&referrer=utm_source%3Dthreads%26utm_medium%3Dsocial%26utm_content%3D261223-en-4apps%26utm_campaign%3Dthreads-261223-en-4apps",
    },
    "20261229-tw-4apps": {
      lang: "zh-TW",
      APP_STORE_URL:
        "https://apps.apple.com/app/apple-store/id6780403625?pt=129019852&ct=threads-261229-tw-4apps&mt=8",
      PLAY_STORE_URL:
        "https://play.google.com/store/apps/details?id=com.newpaperapp.somewhere&referrer=utm_source%3Dthreads%26utm_medium%3Dsocial%26utm_content%3D261229-tw-4apps%26utm_campaign%3Dthreads-261229-tw-4apps",
    },
    "20261230-tw-japan-tax-free": {
      lang: "zh-TW",
      APP_STORE_URL:
        "https://apps.apple.com/app/apple-store/id6780403625?pt=129019852&ct=threads-261230-tw-japan-tax-free&mt=8",
      PLAY_STORE_URL:
        "https://play.google.com/store/apps/details?id=com.newpaperapp.somewhere&referrer=utm_source%3Dthreads%26utm_medium%3Dsocial%26utm_content%3D261230-tw-japan-tax-free%26utm_campaign%3Dthreads-261230-tw-japan-tax-free",
    },
    "20261230-ko-private-expense": {
      lang: "ko",
      APP_STORE_URL:
        "https://apps.apple.com/app/apple-store/id6780403625?pt=129019852&ct=threads-261230-ko-private-expense&mt=8",
      PLAY_STORE_URL:
        "https://play.google.com/store/apps/details?id=com.newpaperapp.somewhere&referrer=utm_source%3Dthreads%26utm_medium%3Dsocial%26utm_content%3D261230-ko-private-expense%26utm_campaign%3Dthreads-261230-ko-private-expense",
    },
    "20261231-ko-ai-trip": {
      lang: "ko",
      APP_STORE_URL:
        "https://apps.apple.com/app/apple-store/id6780403625?pt=129019852&ct=threads-261231-ko-ai-trip&mt=8",
      PLAY_STORE_URL:
        "https://play.google.com/store/apps/details?id=com.newpaperapp.somewhere&referrer=utm_source%3Dthreads%26utm_medium%3Dsocial%26utm_content%3D261231-ko-ai-trip%26utm_campaign%3Dthreads-261231-ko-ai-trip",
    },
    "20261231-ko-live-activities": {
      lang: "ko",
      APP_STORE_URL:
        "https://apps.apple.com/app/apple-store/id6780403625?pt=129019852&ct=threads-261231-ko-live-activities&mt=8",
      PLAY_STORE_URL:
        "https://play.google.com/store/apps/details?id=com.newpaperapp.somewhere&referrer=utm_source%3Dthreads%26utm_medium%3Dsocial%26utm_content%3D261231-ko-live-activities%26utm_campaign%3Dthreads-261231-ko-live-activities",
    },
    instagram: {
      lang: "ko",
      APP_STORE_URL: "https://apps.apple.com/app/apple-store/id6780403625?pt=129019852&ct=instagram-bio&mt=8",
      PLAY_STORE_URL:
        "https://play.google.com/store/apps/details?id=com.newpaperapp.somewhere&referrer=utm_source%3Dinstagram%26utm_medium%3Dsocial%26utm_content%3Dbio%26utm_campaign%3Dinstagram-bio",
    },
    threads: {
      lang: "ko",
      APP_STORE_URL: "https://apps.apple.com/app/apple-store/id6780403625?pt=129019852&ct=threads-bio&mt=8",
      PLAY_STORE_URL:
        "https://play.google.com/store/apps/details?id=com.newpaperapp.somewhere&referrer=utm_source%3Dthreads%26utm_medium%3Dsocial%26utm_content%3Dbio%26utm_campaign%3Dthreads-bio",
    },
  },

  CONTACT_EMAIL: "contact@npsomewhere.com",
  DEVELOPER: "Sejong Lee",
};

// On a campaign page, or a page opened from one (?c=<key>), every store link uses that campaign.
// The key travels in the URL because the privacy policy limits browser storage to language and theme.
(function (cfg) {
  if (!window.location) return; // The build reads this file outside a browser.
  const key = [
    window.location.pathname.split("/")[1],
    new URLSearchParams(window.location.search).get("c"),
  ].find((value) => Object.keys(cfg.CAMPAIGN_PAGES).includes(value));
  if (!key) return;
  const { APP_STORE_URL, PLAY_STORE_URL } = cfg.CAMPAIGN_PAGES[key];
  Object.assign(cfg, {
    CAMPAIGN: key,
    APP_STORE_URL,
    PLAY_STORE_URL,
    APP_STORE_REDIRECT_URL: APP_STORE_URL,
    PLAY_STORE_REDIRECT_URL: PLAY_STORE_URL,
    APP_STORE_QR_URL: APP_STORE_URL,
    PLAY_STORE_QR_URL: PLAY_STORE_URL,
  });
})(window.SOMEWHERE);
