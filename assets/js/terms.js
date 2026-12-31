/* ============================================================
   Somewhere - terms page versions
   Each date is stored in assets/legal/terms/YYYY-MM-DD.html.
   The id is the effective date; legal-doc.js picks the current version from it.
   ============================================================ */
(function () {
  if (!window.SomewhereLegalDoc) return;

  window.SomewhereLegalDoc.init({
    selectId: "terms-version",
    labels: {
      ko: { eff: "시행일", upcomingNotice: "{date}부터 개정된 이용약관이 적용돼요" },
      en: { eff: "Effective", upcomingNotice: "Revised Terms of Service take effect on {date}" },
    },
    versions: [
      {
        id: "2027-02-01",
        ko: "2027년 2월 1일",
        en: "February 1, 2027",
        path: "assets/legal/terms/2027-02-01.html",
        langs: ["ko", "en"],
      },
      {
        id: "2027-01-20",
        ko: "2027년 1월 20일",
        en: "January 20, 2027",
        path: "assets/legal/terms/2027-01-20.html",
        langs: ["ko", "en"],
      },
      {
        id: "2026-12-21",
        ko: "2026년 12월 21일",
        en: "December 21, 2026",
        path: "assets/legal/terms/2026-12-21.html",
        langs: ["ko", "en"],
      },
      {
        id: "2026-12-12",
        ko: "2026년 12월 12일",
        en: "December 12, 2026",
        path: "assets/legal/terms/2026-12-12.html",
        langs: ["ko", "en"],
      },
      {
        id: "2026-12-08",
        ko: "2026년 12월 8일",
        en: "December 8, 2026",
        path: "assets/legal/terms/2026-12-08.html",
        langs: ["ko", "en"],
      },
      {
        id: "2026-12-05",
        ko: "2026년 12월 5일",
        en: "December 5, 2026",
        path: "assets/legal/terms/2026-12-05.html",
        langs: ["ko", "en"],
      },
      {
        id: "2026-11-30",
        ko: "2026년 11월 30일",
        en: "November 30, 2026",
        path: "assets/legal/terms/2026-11-30.html",
        langs: ["ko", "en"],
      },
      {
        id: "2026-09-28",
        ko: "2026년 9월 28일",
        en: "September 28, 2026",
        path: "assets/legal/terms/2026-09-28.html",
        langs: ["ko", "en"],
      },
      {
        id: "2026-08-13",
        ko: "2026년 8월 13일",
        en: "August 13, 2026",
        path: "assets/legal/terms/2026-08-13.html",
        langs: ["ko", "en"],
      },
      {
        id: "2026-06-24",
        ko: "2026년 6월 24일",
        en: "June 24, 2026",
        path: "assets/legal/terms/2026-06-24.html",
        langs: ["ko", "en"],
      },
    ],
  });
})();
