/* ============================================================
   Somewhere - privacy page versions
   Each date is stored in assets/legal/privacy/YYYY-MM-DD.html.
   The id is the effective date; legal-doc.js picks the current version from it.
   ============================================================ */
(function () {
  if (!window.SomewhereLegalDoc) return;

  window.SomewhereLegalDoc.init({
    selectId: "policy-version",
    labels: {
      ko: { eff: "시행일", upcomingNotice: "{date}부터 개정된 개인정보처리방침이 적용돼요" },
      en: { eff: "Effective", upcomingNotice: "A revised Privacy Policy takes effect on {date}" },
    },
    versions: [
      {
        id: "2027-01-07",
        ko: "2027년 1월 7일",
        en: "January 7, 2027",
        path: "assets/legal/privacy/2027-01-07.html",
        langs: ["ko", "en"],
      },
      {
        id: "2027-01-01",
        ko: "2027년 1월 1일",
        en: "January 1, 2027",
        path: "assets/legal/privacy/2027-01-01.html",
        langs: ["ko", "en"],
      },
      {
        id: "2026-12-26",
        ko: "2026년 12월 26일",
        en: "December 26, 2026",
        path: "assets/legal/privacy/2026-12-26.html",
        langs: ["ko", "en"],
      },
      {
        id: "2026-12-21",
        ko: "2026년 12월 21일",
        en: "December 21, 2026",
        path: "assets/legal/privacy/2026-12-21.html",
        langs: ["ko", "en"],
      },
      {
        id: "2026-12-08",
        ko: "2026년 12월 8일",
        en: "December 8, 2026",
        path: "assets/legal/privacy/2026-12-08.html",
        langs: ["ko", "en"],
      },
      {
        id: "2026-12-05",
        ko: "2026년 12월 5일",
        en: "December 5, 2026",
        path: "assets/legal/privacy/2026-12-05.html",
        langs: ["ko", "en"],
      },
      {
        id: "2026-10-28",
        ko: "2026년 10월 28일",
        en: "October 28, 2026",
        path: "assets/legal/privacy/2026-10-28.html",
        langs: ["ko", "en"],
      },
      {
        id: "2026-10-16",
        ko: "2026년 10월 16일",
        en: "October 16, 2026",
        path: "assets/legal/privacy/2026-10-16.html",
        langs: ["ko", "en"],
      },
      {
        id: "2026-09-28",
        ko: "2026년 9월 28일",
        en: "September 28, 2026",
        path: "assets/legal/privacy/2026-09-28.html",
        langs: ["ko", "en"],
      },
      {
        id: "2026-08-17",
        ko: "2026년 8월 17일",
        en: "August 17, 2026",
        path: "assets/legal/privacy/2026-08-17.html",
        langs: ["ko", "en"],
      },
      {
        id: "2026-08-13",
        ko: "2026년 8월 13일",
        en: "August 13, 2026",
        path: "assets/legal/privacy/2026-08-13.html",
        langs: ["ko", "en"],
      },
      {
        id: "2026-06-24",
        ko: "2026년 6월 24일",
        en: "June 24, 2026",
        path: "assets/legal/privacy/2026-06-24.html",
        langs: ["ko", "en"],
      },
      {
        id: "2026-06-15",
        ko: "2026년 6월 15일",
        en: "June 15, 2026",
        path: "assets/legal/privacy/2026-06-15.html",
        langs: ["ko", "en"],
      },
      {
        id: "2024-10-23",
        ko: "2024년 10월 23일",
        en: "October 23, 2024",
        path: "assets/legal/privacy/2024-10-23.html",
        langs: ["ko"],
      },
      {
        id: "2023-10-21",
        ko: "2023년 10월 21일",
        en: "October 21, 2023",
        path: "assets/legal/privacy/2023-10-21.html",
        langs: ["ko", "en"],
      },
    ],
  });
})();
