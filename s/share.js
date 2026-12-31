(function () {
  "use strict";

  const TOKEN_RE = /^[A-Za-z0-9_-]{43}$/;
  const DEFAULT_CITY_RE = /^default_([a-z0-9_]+)\.webp$/;
  const ASSETS_TAG = "city-v5";

  const COPY = {
    ko: {
      downloadApp: "앱 다운로드",
      bannerText: "일정·준비물·바우처·지출까지 한 번에",
      desktopCta: "SOMEWHERE 앱에서 일정·준비물·바우처·지출까지 한 번에 정리해 보세요",
      allDays: "전체",
      backToTrip: "일정 목록으로",
      googleMaps: "Google 지도",
      googleMapsDirections: "Google 지도 길찾기",
      noNotes: "메모 없음",
      noTitle: "제목 없음",
      noDateTitle: "날짜 제목",
      loadingTitle: "일정을 불러오고 있어요",
      notFoundTitle: "볼 수 없는 일정이에요",
      notFoundDesc: "링크가 바뀌었거나 공유가 꺼졌을 수 있어요.",
      emptyTitle: "아직 등록된 장소가 없어요",
      emptyDesc: "호스트가 일정을 추가하면 여기에서 바로 볼 수 있어요.",
      errorTitle: "일정을 불러오지 못했어요",
      errorDesc: "잠시 후 다시 시도해 주세요.",
      maintenanceTitle: "잠시 점검 중이에요",
      maintenanceDesc: "점검이 끝난 뒤 다시 열어 주세요.",
      missingTitle: "공유된 여행 링크로 열어 주세요",
      missingDesc: "SOMEWHERE 앱에서 공유받은 일정 링크를 열면 로그인 없이 바로 볼 수 있어요.",
      retry: "다시 시도",
      goHome: "SOMEWHERE 홈으로",
      moveLabel: "이동",
      untitled: "제목 없는 여행",
      hourShort: "시간",
      minShort: "분",
      prevDay: "이전 날짜",
      nextDay: "다음 날짜",
      prevSpot: "이전 일정",
      nextSpot: "다음 일정",
      close: "닫기",
      switchToDark: "다크 모드로 전환",
      switchToLight: "라이트 모드로 전환",
      mapNotice: "지도를 불러오면 IP 주소 등이 Google로 전송되고 쿠키가 사용될 수 있어요. 선택은 이 브라우저에 6개월 동안 저장돼요.",
      mapShow: "지도 보기",
      mapStop: "지도 자동 표시 끄기",
      privacyPolicy: "개인정보처리방침",
    },
    en: {
      downloadApp: "Download App",
      bannerText: "Itinerary, packing, tickets & expenses in one app",
      desktopCta: "Manage your itinerary, packing list, vouchers, and expenses in SOMEWHERE",
      allDays: "All",
      backToTrip: "Back to itinerary",
      googleMaps: "Google Maps",
      googleMapsDirections: "Google Maps directions",
      noNotes: "No notes",
      noTitle: "No title",
      noDateTitle: "Day title",
      loadingTitle: "Loading itinerary",
      notFoundTitle: "This trip isn't available",
      notFoundDesc: "The link may have changed or sharing may have been turned off.",
      emptyTitle: "No places added yet",
      emptyDesc: "Places will appear here once the host adds them.",
      errorTitle: "Couldn't load the trip",
      errorDesc: "Please try again in a moment.",
      maintenanceTitle: "Under maintenance",
      maintenanceDesc: "Please try again shortly.",
      missingTitle: "Open a shared trip link",
      missingDesc: "Open a trip link shared from SOMEWHERE to view it without signing in.",
      retry: "Try again",
      goHome: "SOMEWHERE Home",
      moveLabel: "Move",
      untitled: "Untitled trip",
      hourShort: "h",
      minShort: "m",
      prevDay: "Previous day",
      nextDay: "Next day",
      prevSpot: "Previous item",
      nextSpot: "Next item",
      close: "Close",
      switchToDark: "Switch to dark theme",
      switchToLight: "Switch to light theme",
      mapNotice: "Loading the map sends your IP address and other details to Google, which may use cookies. Your choice is saved in this browser for 6 months.",
      mapShow: "Show map",
      mapStop: "Stop showing maps automatically",
      privacyPolicy: "Privacy Policy",
    },
    ja: {
      downloadApp: "アプリをダウンロード",
      bannerText: "日程・持ち物・チケット・支出をまとめて",
      desktopCta: "SOMEWHEREアプリで日程・持ち物・バウチャー・支出までまとめて管理",
      allDays: "すべて",
      backToTrip: "日程一覧へ",
      googleMaps: "Googleマップ",
      googleMapsDirections: "Googleマップ経路",
      noNotes: "メモなし",
      noTitle: "タイトルなし",
      noDateTitle: "日付タイトル",
      loadingTitle: "日程を読み込んでいます",
      notFoundTitle: "この日程は表示できません",
      notFoundDesc: "リンクが変更されたか、共有がオフになった可能性があります。",
      emptyTitle: "まだ場所が登録されていません",
      emptyDesc: "ホストが場所を追加するとここに表示されます。",
      errorTitle: "読み込みに失敗しました",
      errorDesc: "しばらくしてからもう一度お試しください。",
      maintenanceTitle: "メンテナンス中です",
      maintenanceDesc: "終了後にもう一度お試しください。",
      missingTitle: "共有リンクから開いてください",
      missingDesc: "SOMEWHEREで共有されたリンクを開くとログインなしで閲覧できます。",
      retry: "再試行",
      goHome: "SOMEWHEREホームへ",
      moveLabel: "移動",
      untitled: "無題の旅行",
      hourShort: "時間",
      minShort: "分",
      prevDay: "前の日",
      nextDay: "次の日",
      prevSpot: "前の予定",
      nextSpot: "次の予定",
      close: "閉じる",
      switchToDark: "ダークモードに切り替え",
      switchToLight: "ライトモードに切り替え",
      mapNotice: "地図を読み込むと、IPアドレスなどがGoogleに送信され、Cookieが使用される場合があります。選択はこのブラウザーに6か月間保存されます。",
      mapShow: "地図を表示",
      mapStop: "地図の自動表示をオフにする",
      privacyPolicy: "プライバシーポリシー",
    },
    "zh-CN": {
      downloadApp: "下载应用",
      bannerText: "行程、清单、票券与花销一站搞定",
      desktopCta: "在 SOMEWHERE 应用中一站式整理行程、行李清单、凭证与花销",
      allDays: "全部",
      backToTrip: "返回行程",
      googleMaps: "Google 地图",
      googleMapsDirections: "Google 地图路线",
      noNotes: "暂无备注",
      noTitle: "无标题",
      noDateTitle: "日期标题",
      loadingTitle: "正在加载行程",
      notFoundTitle: "无法查看此行程",
      notFoundDesc: "链接可能已更改或已关闭分享。",
      emptyTitle: "尚未添加地点",
      emptyDesc: "添加行程后将显示在这里。",
      errorTitle: "加载失败",
      errorDesc: "请稍后重试。",
      maintenanceTitle: "系统维护中",
      maintenanceDesc: "请稍后再试。",
      missingTitle: "请通过分享链接打开",
      missingDesc: "打开 SOMEWHERE 分享的行程链接即可免登录查看。",
      retry: "重试",
      goHome: "返回 SOMEWHERE 首页",
      moveLabel: "移动",
      untitled: "未命名旅行",
      hourShort: "小时",
      minShort: "分钟",
      prevDay: "上一天",
      nextDay: "下一天",
      prevSpot: "上一个行程",
      nextSpot: "下一个行程",
      close: "关闭",
      switchToDark: "切换到深色模式",
      switchToLight: "切换到浅色模式",
      mapNotice: "加载地图时，您的 IP 地址等信息会发送给 Google，并可能使用 Cookie。您的选择会在此浏览器中保存 6 个月。",
      mapShow: "显示地图",
      mapStop: "关闭地图自动显示",
      privacyPolicy: "隐私政策",
    },
    "zh-TW": {
      downloadApp: "下載 App",
      bannerText: "行程、清單、票券與旅費一站搞定",
      desktopCta: "在 SOMEWHERE App 中一站式整理行程、行李清單、憑證與旅費",
      allDays: "全部",
      backToTrip: "返回行程",
      googleMaps: "Google 地圖",
      googleMapsDirections: "Google 地圖路線",
      noNotes: "無備註",
      noTitle: "無標題",
      noDateTitle: "日期標題",
      loadingTitle: "正在載入行程",
      notFoundTitle: "無法檢視此行程",
      notFoundDesc: "連結可能已變更或已關閉分享。",
      emptyTitle: "尚未新增地點",
      emptyDesc: "主辦人新增地點後就會顯示在這裡。",
      errorTitle: "載入失敗",
      errorDesc: "請稍後再試。",
      maintenanceTitle: "系統維護中",
      maintenanceDesc: "維護完成後請再試一次。",
      missingTitle: "請透過分享連結開啟",
      missingDesc: "開啟 SOMEWHERE 分享的行程連結即可免登入瀏覽。",
      retry: "重試",
      goHome: "回到 SOMEWHERE 首頁",
      moveLabel: "移動",
      untitled: "未命名旅行",
      hourShort: "小時",
      minShort: "分鐘",
      prevDay: "前一天",
      nextDay: "下一天",
      prevSpot: "上一個行程",
      nextSpot: "下一個行程",
      close: "關閉",
      switchToDark: "切換至深色模式",
      switchToLight: "切換至淺色模式",
      mapNotice: "載入地圖時，您的 IP 位址等資訊會傳送給 Google，並可能使用 Cookie。您的選擇會在此瀏覽器中保存 6 個月。",
      mapShow: "顯示地圖",
      mapStop: "關閉地圖自動顯示",
      privacyPolicy: "隱私權政策",
    },
    fr: {
      downloadApp: "Télécharger l'app",
      bannerText: "Itinéraire, valise, billets et dépenses",
      desktopCta: "Gérez itinéraire, liste, billets et dépenses dans SOMEWHERE",
      allDays: "Tous",
      backToTrip: "Retour",
      googleMaps: "Google Maps",
      googleMapsDirections: "Itinéraire Google Maps",
      noNotes: "Aucun mémo",
      noTitle: "Sans titre",
      noDateTitle: "Titre du jour",
      loadingTitle: "Chargement de l'itinéraire",
      notFoundTitle: "Voyage indisponible",
      notFoundDesc: "Le lien a peut-être changé ou le partage a été désactivé.",
      emptyTitle: "Aucun lieu ajouté",
      emptyDesc: "Les lieux apparaîtront ici dès qu'ils seront ajoutés.",
      errorTitle: "Impossible de charger le voyage",
      errorDesc: "Veuillez réessayer dans un instant.",
      maintenanceTitle: "Maintenance en cours",
      maintenanceDesc: "Veuillez réessayer plus tard.",
      missingTitle: "Ouvrez un lien partagé",
      missingDesc: "Ouvrez un lien SOMEWHERE pour consulter l'itinéraire sans compte.",
      retry: "Réessayer",
      goHome: "Accueil SOMEWHERE",
      moveLabel: "Trajet",
      untitled: "Voyage sans titre",
      hourShort: "h",
      minShort: "min",
      prevDay: "Jour précédent",
      nextDay: "Jour suivant",
      prevSpot: "Étape précédente",
      nextSpot: "Étape suivante",
      close: "Fermer",
      switchToDark: "Passer au mode sombre",
      switchToLight: "Passer au mode clair",
      mapNotice: "Le chargement de la carte envoie votre adresse IP et d'autres informations à Google, qui peut utiliser des cookies. Votre choix est enregistré dans ce navigateur pendant 6 mois.",
      mapShow: "Afficher la carte",
      mapStop: "Ne plus afficher les cartes automatiquement",
      privacyPolicy: "Politique de confidentialité",
    },
    de: {
      downloadApp: "App laden",
      bannerText: "Plan, Packliste, Tickets & Ausgaben",
      desktopCta: "Verwalte Reiseplan, Packliste, Tickets und Ausgaben in SOMEWHERE",
      allDays: "Alle",
      backToTrip: "Zurück",
      googleMaps: "Google Maps",
      googleMapsDirections: "Google Maps Route",
      noNotes: "Keine Notiz",
      noTitle: "Kein Titel",
      noDateTitle: "Tagestitel",
      loadingTitle: "Reiseplan wird geladen",
      notFoundTitle: "Reise nicht verfügbar",
      notFoundDesc: "Der Link wurde möglicherweise geändert oder deaktiviert.",
      emptyTitle: "Noch keine Orte hinzugefügt",
      emptyDesc: "Orte erscheinen hier, sobald sie hinzugefügt werden.",
      errorTitle: "Laden fehlgeschlagen",
      errorDesc: "Bitte versuche es gleich noch einmal.",
      maintenanceTitle: "Wartungsarbeiten",
      maintenanceDesc: "Bitte versuche es später erneut.",
      missingTitle: "Geteilten Link öffnen",
      missingDesc: "Öffne einen SOMEWHERE-Link, um den Plan ohne Anmeldung anzusehen.",
      retry: "Erneut versuchen",
      goHome: "SOMEWHERE Startseite",
      moveLabel: "Weg",
      untitled: "Unbenannte Reise",
      hourShort: "Std.",
      minShort: "Min.",
      prevDay: "Vorheriger Tag",
      nextDay: "Nächster Tag",
      prevSpot: "Vorheriger Eintrag",
      nextSpot: "Nächster Eintrag",
      close: "Schließen",
      switchToDark: "Zum dunklen Modus wechseln",
      switchToLight: "Zum hellen Modus wechseln",
      mapNotice: "Beim Laden der Karte werden deine IP-Adresse und weitere Daten an Google gesendet, und Google kann Cookies verwenden. Deine Auswahl wird 6 Monate in diesem Browser gespeichert.",
      mapShow: "Karte anzeigen",
      mapStop: "Karten nicht mehr automatisch anzeigen",
      privacyPolicy: "Datenschutzhinweise",
    },
    es: {
      downloadApp: "Descargar app",
      bannerText: "Itinerario, equipaje, boletos y gastos",
      desktopCta: "Organiza itinerario, equipaje, boletos y gastos en SOMEWHERE",
      allDays: "Todos",
      backToTrip: "Volver",
      googleMaps: "Google Maps",
      googleMapsDirections: "Cómo llegar en Google Maps",
      noNotes: "Sin notas",
      noTitle: "Sin título",
      noDateTitle: "Título del día",
      loadingTitle: "Cargando itinerario",
      notFoundTitle: "Viaje no disponible",
      notFoundDesc: "Es posible que el enlace haya cambiado o se haya desactivado.",
      emptyTitle: "Aún no hay lugares",
      emptyDesc: "Los lugares aparecerán aquí cuando se agreguen.",
      errorTitle: "No se pudo cargar el viaje",
      errorDesc: "Inténtalo de nuevo en un momento.",
      maintenanceTitle: "En mantenimiento",
      maintenanceDesc: "Inténtalo de nuevo más tarde.",
      missingTitle: "Abre un enlace compartido",
      missingDesc: "Abre un enlace de SOMEWHERE para ver el itinerario sin iniciar sesión.",
      retry: "Reintentar",
      goHome: "Inicio de SOMEWHERE",
      moveLabel: "Traslado",
      untitled: "Viaje sin título",
      hourShort: "h",
      minShort: "min",
      prevDay: "Día anterior",
      nextDay: "Día siguiente",
      prevSpot: "Elemento anterior",
      nextSpot: "Elemento siguiente",
      close: "Cerrar",
      switchToDark: "Cambiar a modo oscuro",
      switchToLight: "Cambiar a modo claro",
      mapNotice: "Al cargar el mapa, tu dirección IP y otros datos se envían a Google, que puede usar cookies. Tu elección se guarda en este navegador durante 6 meses.",
      mapShow: "Mostrar mapa",
      mapStop: "Dejar de mostrar mapas automáticamente",
      privacyPolicy: "Política de privacidad",
    },
  };

  const CATEGORY_LABELS = {
    ko: { SIGHTSEEING: "관광", MUSEUM_GALLERY: "박물관·미술관", ACTIVITY: "액티비티", SHOPPING: "쇼핑", FOOD: "음식", TRANSPORT: "교통", FLIGHT: "항공", LODGING: "숙소", OTHER: "기타" },
    en: { SIGHTSEEING: "Sightseeing", MUSEUM_GALLERY: "Museum", ACTIVITY: "Activity", SHOPPING: "Shopping", FOOD: "Food", TRANSPORT: "Transport", FLIGHT: "Flight", LODGING: "Lodging", OTHER: "Other" },
    ja: { SIGHTSEEING: "観光", MUSEUM_GALLERY: "美術館・博物館", ACTIVITY: "アクティビティ", SHOPPING: "ショッピング", FOOD: "食事", TRANSPORT: "交通", FLIGHT: "フライト", LODGING: "宿泊", OTHER: "その他" },
    "zh-CN": { SIGHTSEEING: "观光", MUSEUM_GALLERY: "博物馆", ACTIVITY: "活动", SHOPPING: "购物", FOOD: "餐饮", TRANSPORT: "交通", FLIGHT: "航班", LODGING: "住宿", OTHER: "其他" },
    "zh-TW": { SIGHTSEEING: "觀光", MUSEUM_GALLERY: "博物館", ACTIVITY: "活動", SHOPPING: "購物", FOOD: "餐飲", TRANSPORT: "交通", FLIGHT: "航班", LODGING: "住宿", OTHER: "其他" },
    fr: { SIGHTSEEING: "Visite", MUSEUM_GALLERY: "Musée", ACTIVITY: "Activité", SHOPPING: "Shopping", FOOD: "Repas", TRANSPORT: "Transport", FLIGHT: "Vol", LODGING: "Hébergement", OTHER: "Autre" },
    de: { SIGHTSEEING: "Sehenswürdigkeit", MUSEUM_GALLERY: "Museum", ACTIVITY: "Aktivität", SHOPPING: "Shopping", FOOD: "Essen", TRANSPORT: "Verkehr", FLIGHT: "Flug", LODGING: "Unterkunft", OTHER: "Sonstiges" },
    es: { SIGHTSEEING: "Turismo", MUSEUM_GALLERY: "Museo", ACTIVITY: "Actividad", SHOPPING: "Compras", FOOD: "Comida", TRANSPORT: "Transporte", FLIGHT: "Vuelo", LODGING: "Alojamiento", OTHER: "Otro" },
  };

  const MOVEMENT_LABELS = {
    ko: { WALK: "도보", BICYCLE: "자전거", CAR: "자동차", TAXI: "택시", BUS: "버스", SUBWAY: "지하철", TRAIN: "기차", BOAT: "배", PLANE: "비행기", OTHER: "이동" },
    en: { WALK: "Walk", BICYCLE: "Bicycle", CAR: "Car", TAXI: "Taxi", BUS: "Bus", SUBWAY: "Subway", TRAIN: "Train", BOAT: "Boat", PLANE: "Flight", OTHER: "Move" },
    ja: { WALK: "徒歩", BICYCLE: "自転車", CAR: "車", TAXI: "タクシー", BUS: "バス", SUBWAY: "地下鉄", TRAIN: "電車", BOAT: "船", PLANE: "飛行機", OTHER: "移動" },
    "zh-CN": { WALK: "步行", BICYCLE: "自行车", CAR: "驾车", TAXI: "出租车", BUS: "公交", SUBWAY: "地铁", TRAIN: "火车", BOAT: "船", PLANE: "飞机", OTHER: "移动" },
    "zh-TW": { WALK: "步行", BICYCLE: "自行車", CAR: "開車", TAXI: "計程車", BUS: "公車", SUBWAY: "捷運", TRAIN: "火車", BOAT: "船", PLANE: "飛機", OTHER: "移動" },
    fr: { WALK: "Marche", BICYCLE: "Vélo", CAR: "Voiture", TAXI: "Taxi", BUS: "Bus", SUBWAY: "Métro", TRAIN: "Train", BOAT: "Bateau", PLANE: "Avion", OTHER: "Trajet" },
    de: { WALK: "Zu Fuß", BICYCLE: "Fahrrad", CAR: "Auto", TAXI: "Taxi", BUS: "Bus", SUBWAY: "U-Bahn", TRAIN: "Zug", BOAT: "Boot", PLANE: "Flugzeug", OTHER: "Weg" },
    es: { WALK: "A pie", BICYCLE: "Bicicleta", CAR: "Coche", TAXI: "Taxi", BUS: "Autobús", SUBWAY: "Metro", TRAIN: "Tren", BOAT: "Barco", PLANE: "Avión", OTHER: "Traslado" },
  };

  // Exact colors from Color.kt (TripItemCategoryColors & MovementTypeColors)
  const CATEGORY_COLORS = {
    SIGHTSEEING: { bg: "#493CFA", fg: "#FFFFFF", light: "#D3D0F6", dark: "#211980" },
    MUSEUM_GALLERY: { bg: "#C58A4E", fg: "#FFFFFF", light: "#EBE0D4", dark: "#684E31" },
    ACTIVITY: { bg: "#F96558", fg: "#FFFFFF", light: "#F6D8D6", dark: "#7D221C" },
    SHOPPING: { bg: "#FF69DE", fg: "#FFFFFF", light: "#F7D9F0", dark: "#7E1B67" },
    FOOD: { bg: "#F3CB7C", fg: "#000000", light: "#F5EDDD", dark: "#765A23" },
    TRANSPORT: { bg: "#47DE9F", fg: "#FFFFFF", light: "#D2F0E4", dark: "#267354" },
    FLIGHT: { bg: "#60C0FF", fg: "#FFFFFF", light: "#D7EAF7", dark: "#1A5680" },
    LODGING: { bg: "#901AEB", fg: "#FFFFFF", light: "#E1C9F3", dark: "#531C7D" },
    OTHER: { bg: "#8C8C8C", fg: "#FFFFFF", light: "#E0E0E0", dark: "#4D4D4D" },
  };
  const MOVEMENT_COLORS = {
    WALK: { bg: "#F96558", fg: "#FFFFFF", light: "#F6D8D6", dark: "#472926" },
    BICYCLE: { bg: "#FF69DE", fg: "#FFFFFF", light: "#F7D9F0", dark: "#482A41" },
    CAR: { bg: "#901AEB", fg: "#FFFFFF", light: "#E1C9F3", dark: "#321A44" },
    TAXI: { bg: "#F3CB7C", fg: "#FFFFFF", light: "#F5EDDD", dark: "#453D2E" },
    BUS: { bg: "#47DE9F", fg: "#FFFFFF", light: "#D2F0E4", dark: "#234135" },
    SUBWAY: { bg: "#505050", fg: "#FFFFFF", light: "#D4D4D4", dark: "#252525" },
    TRAIN: { bg: "#C58A4E", fg: "#FFFFFF", light: "#EBE0D4", dark: "#3C3024" },
    BOAT: { bg: "#493CFA", fg: "#FFFFFF", light: "#D3D0F6", dark: "#232147" },
    PLANE: { bg: "#60C0FF", fg: "#FFFFFF", light: "#D7EAF7", dark: "#283B48" },
    OTHER: { bg: "#8C8C8C", fg: "#FFFFFF", light: "#E0E0E0", dark: "#313131" },
  };
  const DAY_FALLBACK_COLORS = [
    "#2962FF", "#00C853", "#FF6D00", "#AA00FF", "#FF1744",
    "#FFD600", "#00B0FF", "#D500F9", "#1DE9B6", "#FF4081",
  ];

  // Exact official Material Icons Rounded SVG paths matching SomewhereIcons.kt
  // (TripItemCategoryIcons, MovementTypeIcons, and drawable/google_maps.xml)
  const SVG_PATHS = {
    SIGHTSEEING: "M20.45 5.37A.999.999 0 0 0 19.52 4H7V3c0-.55-.45-1-1-1s-1 .45-1 1v19h2v-8h12.52c.71 0 1.19-.71.93-1.37L19 9l1.45-3.63zM15 9c0 1.1-.9 2-2 2s-2-.9-2-2 .9-2 2-2 2 .9 2 2z",
    MUSEUM_GALLERY: "M21 19V5c0-1.1-.9-2-2-2H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2zM8.9 13.98l2.1 2.53 3.1-3.99c.2-.26.6-.26.8.01l3.51 4.68a.5.5 0 0 1-.4.8H6.02c-.42 0-.65-.48-.39-.81L8.12 14c.19-.26.57-.27.78-.02z",
    ACTIVITY: "M20 12c0-.76.43-1.42 1.06-1.76.6-.33.94-1.01.94-1.7V6c0-1.1-.9-2-2-2H4c-1.1 0-1.99.89-1.99 1.99v2.55c0 .69.33 1.37.94 1.69C3.58 10.58 4 11.24 4 12s-.43 1.43-1.06 1.76c-.6.33-.94 1.01-.94 1.7V18c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2v-2.54c0-.69-.34-1.37-.94-1.7-.63-.34-1.06-1-1.06-1.76zm-5.5 4.1L12 14.5l-2.5 1.61c-.38.24-.87-.11-.75-.55l.75-2.88-2.3-1.88a.503.503 0 0 1 .29-.89l2.96-.17 1.08-2.75c.17-.42.77-.42.93 0l1.08 2.76 2.96.17c.45.03.64.6.29.89l-2.3 1.88.76 2.86c.12.45-.37.8-.75.55z",
    SHOPPING: "M18 6h-2c0-2.21-1.79-4-4-4S8 3.79 8 6H6c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V8c0-1.1-.9-2-2-2zm-8 4c0 .55-.45 1-1 1s-1-.45-1-1V8h2v2zm2-6c1.1 0 2 .9 2 2h-4c0-1.1.9-2 2-2zm4 6c0 .55-.45 1-1 1s-1-.45-1-1V8h2v2z",
    FOOD: "M16 6v6c0 1.1.9 2 2 2h1v7c0 .55.45 1 1 1s1-.45 1-1V3.13c0-.65-.61-1.13-1.24-.98C17.6 2.68 16 4.51 16 6zm-5 3H9V3c0-.55-.45-1-1-1s-1 .45-1 1v6H5V3c0-.55-.45-1-1-1s-1 .45-1 1v6c0 2.21 1.79 4 4 4v8c0 .55.45 1 1 1s1-.45 1-1v-8c2.21 0 4-1.79 4-4V3c0-.55-.45-1-1-1s-1 .45-1 1v6z",
    TRANSPORT: "M4 16c0 .88.39 1.67 1 2.22v1.28c0 .83.67 1.5 1.5 1.5S8 20.33 8 19.5V19h8v.5c0 .82.67 1.5 1.5 1.5.82 0 1.5-.67 1.5-1.5v-1.28c.61-.55 1-1.34 1-2.22V6c0-3.5-3.58-4-8-4s-8 .5-8 4v10zm3.5 1c-.83 0-1.5-.67-1.5-1.5S6.67 14 7.5 14s1.5.67 1.5 1.5S8.33 17 7.5 17zm9 0c-.83 0-1.5-.67-1.5-1.5s.67-1.5 1.5-1.5 1.5.67 1.5 1.5-.67 1.5-1.5 1.5zm1.5-6H6V6h12v5z",
    FLIGHT: "M21 14.58c0-.36-.19-.69-.49-.89L13 9V3.5c0-.83-.67-1.5-1.5-1.5S10 2.67 10 3.5V9l-7.51 4.69a1.05 1.05 0 0 0 .87 1.89L10 13.5V19l-1.8 1.35a.48.48 0 0 0-.2.4v.59c0 .33.32.57.64.48L11.5 21l2.86.82c.32.09.64-.15.64-.48v-.59a.48.48 0 0 0-.2-.4L13 19v-5.5l6.64 2.08c.68.21 1.36-.3 1.36-1z",
    LODGING: "M7 13c1.66 0 3-1.34 3-3S8.66 7 7 7s-3 1.34-3 3 1.34 3 3 3zm12-6h-6c-1.1 0-2 .9-2 2v5H3V6c0-.55-.45-1-1-1s-1 .45-1 1v13c0 .55.45 1 1 1s1-.45 1-1v-2h18v2c0 .55.45 1 1 1s1-.45 1-1v-8c0-2.21-1.79-4-4-4z",
    OTHER: "M6 10c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zm12 0c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2zm-6 0c-1.1 0-2 .9-2 2s.9 2 2 2 2-.9 2-2-.9-2-2-2z",
    WALK: "M13.5 5.5c1.1 0 2-.9 2-2s-.9-2-2-2-2 .9-2 2 .9 2 2 2zM9.8 8.9 7.24 21.81c-.13.61.35 1.19.98 1.19h.08c.47 0 .87-.32.98-.78L10.9 15l2.1 2v5c0 .55.45 1 1 1s1-.45 1-1v-5.64c0-.55-.22-1.07-.62-1.45L12.9 13.5l.6-3a7.321 7.321 0 0 0 4.36 2.41c.6.09 1.14-.39 1.14-1 0-.49-.36-.9-.85-.98-1.52-.25-2.78-1.15-3.45-2.33l-1-1.6a2.145 2.145 0 0 0-2.65-.84L7.22 7.78A2.01 2.01 0 0 0 6 9.63V12c0 .55.45 1 1 1s1-.45 1-1V9.6l1.8-.7",
    BICYCLE: "M15.5 5.5c1.1 0 2-.9 2-2s-.9-2-2-2-2 .9-2 2 .9 2 2 2zM5 12c-2.8 0-5 2.2-5 5s2.2 5 5 5 5-2.2 5-5-2.2-5-5-5zm0 8.5c-1.9 0-3.5-1.6-3.5-3.5s1.6-3.5 3.5-3.5 3.5 1.6 3.5 3.5-1.6 3.5-3.5 3.5zm5.8-10 2.4-2.4.8.8c1.06 1.06 2.38 1.78 3.96 2.02.6.09 1.14-.39 1.14-1 0-.49-.37-.91-.85-.99-1.11-.18-2.02-.71-2.75-1.43l-1.9-1.9c-.5-.4-1-.6-1.6-.6s-1.1.2-1.4.6L7.8 8.4c-.4.4-.6.9-.6 1.4 0 .6.2 1.1.6 1.4L11 14v4c0 .55.45 1 1 1s1-.45 1-1v-4.4c0-.52-.2-1.01-.55-1.38L10.8 10.5zM19 12c-2.8 0-5 2.2-5 5s2.2 5 5 5 5-2.2 5-5-2.2-5-5-5zm0 8.5c-1.9 0-3.5-1.6-3.5-3.5s1.6-3.5 3.5-3.5 3.5 1.6 3.5 3.5-1.6 3.5-3.5 3.5z",
    CAR: "M18.92 6.01C18.72 5.42 18.16 5 17.5 5h-11c-.66 0-1.21.42-1.42 1.01l-1.97 5.67c-.07.21-.11.43-.11.66v7.16c0 .83.67 1.5 1.5 1.5S6 20.33 6 19.5V19h12v.5c0 .82.67 1.5 1.5 1.5.82 0 1.5-.67 1.5-1.5v-7.16c0-.22-.04-.45-.11-.66l-1.97-5.67zM6.5 16c-.83 0-1.5-.67-1.5-1.5S5.67 13 6.5 13s1.5.67 1.5 1.5S7.33 16 6.5 16zm11 0c-.83 0-1.5-.67-1.5-1.5s.67-1.5 1.5-1.5 1.5.67 1.5 1.5-.67 1.5-1.5 1.5zM5 11l1.27-3.82c.14-.4.52-.68.95-.68h9.56c.43 0 .81.28.95.68L19 11H5z",
    TAXI: "M18.92 6.01C18.72 5.42 18.16 5 17.5 5H15V4c0-.55-.45-1-1-1h-4c-.55 0-1 .45-1 1v1H6.5c-.66 0-1.21.42-1.42 1.01l-1.97 5.67c-.07.21-.11.43-.11.66v7.16c0 .83.67 1.5 1.5 1.5S6 20.33 6 19.5V19h12v.5c0 .82.67 1.5 1.5 1.5.82 0 1.5-.67 1.5-1.5v-7.16c0-.22-.04-.45-.11-.66l-1.97-5.67zM6.5 16c-.83 0-1.5-.67-1.5-1.5S5.67 13 6.5 13s1.5.67 1.5 1.5S7.33 16 6.5 16zm11 0c-.83 0-1.5-.67-1.5-1.5s.67-1.5 1.5-1.5 1.5.67 1.5 1.5-.67 1.5-1.5 1.5zM5 11l1.5-4.5h11L19 11H5z",
    BUS: "M4 16c0 .88.39 1.67 1 2.22v1.28c0 .83.67 1.5 1.5 1.5S8 20.33 8 19.5V19h8v.5c0 .82.67 1.5 1.5 1.5.82 0 1.5-.67 1.5-1.5v-1.28c.61-.55 1-1.34 1-2.22V6c0-3.5-3.58-4-8-4s-8 .5-8 4v10zm3.5 1c-.83 0-1.5-.67-1.5-1.5S6.67 14 7.5 14s1.5.67 1.5 1.5S8.33 17 7.5 17zm9 0c-.83 0-1.5-.67-1.5-1.5s.67-1.5 1.5-1.5 1.5.67 1.5 1.5-.67 1.5-1.5 1.5zm1.5-6H6V6h12v5z",
    SUBWAY: "M12 2c-4.42 0-8 .5-8 4v9.5C4 17.43 5.57 19 7.5 19l-1.15 1.15a.5.5 0 0 0 .36.85H17.3c.45 0 .67-.54.35-.85L16.5 19c1.93 0 3.5-1.57 3.5-3.5V6c0-3.5-3.58-4-8-4zM7.5 17c-.83 0-1.5-.67-1.5-1.5S6.67 14 7.5 14s1.5.67 1.5 1.5S8.33 17 7.5 17zm3.5-6H6V6h5v5zm5.5 6c-.83 0-1.5-.67-1.5-1.5s.67-1.5 1.5-1.5 1.5.67 1.5 1.5-.67 1.5-1.5 1.5zm1.5-6h-5V6h5v5z",
    TRAIN: "M4 15.5C4 17.43 5.57 19 7.5 19l-1.14 1.15c-.32.31-.1.85.35.85h10.58c.45 0 .67-.54.35-.85L16.5 19c1.93 0 3.5-1.57 3.5-3.5V5c0-3.5-3.58-4-8-4s-8 .5-8 4v10.5zm8 1.5c-1.1 0-2-.9-2-2s.9-2 2-2 2 .9 2 2-.9 2-2 2zm6-7H6V5h12v5z",
    BOAT: "M20 21c-1.19 0-2.38-.35-3.47-.98-.33-.19-.73-.19-1.07 0a6.825 6.825 0 0 1-6.93 0c-.33-.19-.73-.19-1.07 0-1.08.63-2.27.98-3.46.98H3c-.55 0-1 .45-1 1s.45 1 1 1h1c1.38 0 2.74-.35 4-.99a8.752 8.752 0 0 0 8 0c1.26.65 2.62.99 4 .99h1c.55 0 1-.45 1-1s-.45-1-1-1h-1zM3.95 19H4c1.27 0 2.42-.55 3.33-1.33.39-.34.95-.34 1.34 0C9.58 18.45 10.73 19 12 19s2.42-.55 3.33-1.33c.39-.34.95-.34 1.34 0 .91.78 2.06 1.33 3.33 1.33h.05l1.9-6.68c.11-.37.04-1.06-.66-1.28L20 10.62V6c0-1.1-.9-2-2-2h-3V2c0-.55-.45-1-1-1h-4c-.55 0-1 .45-1 1v2H6c-1.1 0-2 .9-2 2v4.62l-1.29.42c-.63.19-.81.84-.66 1.28L3.95 19zM6 6h12v3.97L12.62 8.2c-.41-.13-.84-.13-1.25 0L6 9.97V6z",
    PLANE: "M21 14.58c0-.36-.19-.69-.49-.89L13 9V3.5c0-.83-.67-1.5-1.5-1.5S10 2.67 10 3.5V9l-7.51 4.69a1.05 1.05 0 0 0 .87 1.89L10 13.5V19l-1.8 1.35a.48.48 0 0 0-.2.4v.59c0 .33.32.57.64.48L11.5 21l2.86.82c.32.09.64-.15.64-.48v-.59a.48.48 0 0 0-.2-.4L13 19v-5.5l6.64 2.08c.68.21 1.36-.3 1.36-1z",
    ARROW_RIGHT: "M5 13h11.17l-4.88 4.88c-.39.39-.39 1.03 0 1.42.39.39 1.02.39 1.41 0l6.59-6.59a.996.996 0 0 0 0-1.41l-6.58-6.6a.996.996 0 1 0-1.41 1.41L16.17 11H5c-.55 0-1 .45-1 1s.45 1 1 1z",
    CHEVRON_LEFT: "M14.71 15.88 10.83 12l3.88-3.88a.996.996 0 1 0-1.41-1.41L8.71 11.3a.996.996 0 0 0 0 1.41l4.59 4.59c.39.39 1.02.39 1.41 0 .38-.39.39-1.03 0-1.42z",
    CHEVRON_RIGHT: "M9.29 15.88 13.17 12 9.29 8.12a.996.996 0 1 1 1.41-1.41l4.59 4.59c.39.39.39 1.02 0 1.41L10.7 17.3a.996.996 0 0 1-1.41 0c-.38-.39-.39-1.03 0-1.42z",
    DIRECTIONS: "m12.93 4.26 6.15 14.99c.34.83-.51 1.66-1.33 1.29l-5.34-2.36c-.26-.11-.55-.11-.81 0l-5.34 2.36c-.82.36-1.67-.46-1.33-1.29l6.15-14.99c.33-.83 1.51-.83 1.85 0z",
    MAP_PIN: [
      "M18.285,10C15.937,10 13.813,11.8 13.813,14.584C13.813,16.362 15.183,18.452 17.916,20.862C18.129,21.046 18.447,21.046 18.66,20.862C21.388,18.452 22.757,16.362 22.757,14.584C22.757,11.8 20.633,10 18.285,10ZM18.285,15.59C17.67,15.59 17.167,15.087 17.167,14.472C17.167,13.857 17.67,13.354 18.285,13.354C18.9,13.354 19.403,13.857 19.403,14.472C19.403,15.087 18.9,15.59 18.285,15.59Z",
      "M8.35,3.22C8.77,3.08 9.23,3.08 9.65,3.23L14.65,4.98C14.88,5.059 15.12,5.05 15.34,4.97L18.27,3.83C19.579,3.32 20.99,4.28 20.99,5.69V9.732C20.184,9.257 19.25,9 18.285,9C17.079,9 15.922,9.403 15,10.128V7.22L9,5.11V16.78L14.965,18.877C15.388,19.406 15.879,19.95 16.438,20.511L15.64,20.78C15.22,20.92 14.76,20.92 14.34,20.77L9.34,19.02C9.12,18.94 8.87,18.941 8.65,19.03L5.72,20.17C4.41,20.68 3,19.72 3,18.31V6.46C3,5.6 3.55,4.84 4.36,4.56L8.35,3.22Z",
    ],
  };

  function makeSvg(pathKey, className) {
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("aria-hidden", "true");
    if (className) svg.setAttribute("class", className);
    const data = SVG_PATHS[pathKey] || SVG_PATHS.OTHER;
    const paths = Array.isArray(data) ? data : [data];
    for (const d of paths) {
      const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
      path.setAttribute("d", d);
      svg.appendChild(path);
    }
    return svg;
  }

  function detectLang() {
    try {
      const saved = localStorage.getItem("somewhere-lang");
      if (saved && COPY[saved]) return saved;
    } catch (e) {}
    const nav = (navigator.language || "en").toLowerCase();
    if (nav.startsWith("ko")) return "ko";
    if (nav.startsWith("ja")) return "ja";
    if (nav === "zh-tw" || nav === "zh-hk" || nav.includes("hant")) return "zh-TW";
    if (nav.startsWith("zh")) return "zh-CN";
    if (nav.startsWith("fr")) return "fr";
    if (nav.startsWith("de")) return "de";
    if (nav.startsWith("es")) return "es";
    return "en";
  }

  let currentLang = detectLang();
  let loadedToken = null;
  let currentData = null;
  let selectedDayIndex = 0; // 0 = all
  let selectedSpotKey = null;
  let mobileSpotOpen = false;

  function t(key) {
    return (COPY[currentLang] && COPY[currentLang][key]) || COPY.en[key] || key;
  }

  const THEME_KEY = "somewhere-theme";

  function getActiveTheme() {
    const attr = document.documentElement.getAttribute("data-theme");
    if (attr === "dark" || attr === "light") return attr;
    try {
      const saved = localStorage.getItem(THEME_KEY);
      if (saved === "dark" || saved === "light") return saved;
    } catch (e) {}
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches
      ? "dark"
      : "light";
  }

  function applyTheme(theme, persist) {
    document.documentElement.setAttribute("data-theme", theme);
    if (persist) {
      try {
        localStorage.setItem(THEME_KEY, theme);
        localStorage.setItem("somewhere-color-scheme", theme);
      } catch (e) {}
    }
    const btn = document.getElementById("theme-toggle");
    if (btn) {
      btn.setAttribute("aria-label", theme === "dark" ? t("switchToLight") : t("switchToDark"));
    }
  }

  function isDarkMode() {
    return getActiveTheme() === "dark";
  }

  function resolveDayColor(day) {
    if (typeof day.color === "number" && Number.isFinite(day.color)) {
      const rgb = (day.color >>> 0) & 0xffffff;
      return "#" + rgb.toString(16).padStart(6, "0");
    }
    return DAY_FALLBACK_COLORS[(day.dayIndex - 1) % DAY_FALLBACK_COLORS.length];
  }

  function contrastOnColor(hex) {
    const clean = hex.replace("#", "");
    const r = parseInt(clean.slice(0, 2), 16);
    const g = parseInt(clean.slice(2, 4), 16);
    const b = parseInt(clean.slice(4, 6), 16);
    const lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255;
    return lum > 0.65 ? "#000000" : "#FFFFFF";
  }

  function resolveSpotColors(spot) {
    const palette =
      spot.role === "MOVE"
        ? MOVEMENT_COLORS[spot.movementType] || MOVEMENT_COLORS.OTHER
        : CATEGORY_COLORS[spot.category] || CATEGORY_COLORS.OTHER;
    return {
      bg: palette.bg,
      fg: palette.fg,
      tint: isDarkMode() ? palette.dark : palette.light,
    };
  }

  function formatSpotTypeLabel(spot) {
    if (spot.role === "MOVE" && spot.movementType) {
      const m = MOVEMENT_LABELS[currentLang] || MOVEMENT_LABELS.en;
      return m[spot.movementType] || spot.movementType;
    }
    if (spot.category) {
      const c = CATEGORY_LABELS[currentLang] || CATEGORY_LABELS.en;
      return c[spot.category] || spot.category;
    }
    return "";
  }

  function formatTimeText(raw) {
    if (typeof raw !== "string") return "";
    const trimmed = raw.trim();
    const m = /^(\d{1,2}):(\d{1,2})(?::\d{1,2})?$/.exec(trimmed);
    if (!m) return trimmed;
    const h = Number(m[1]);
    const min = Number(m[2]);
    if (!Number.isInteger(h) || !Number.isInteger(min) || h < 0 || h > 23 || min < 0 || min > 59) {
      return trimmed;
    }
    return `${h}:${String(min).padStart(2, "0")}`;
  }

  function computeDurationText(startTime, endTime) {
    if (!startTime || !endTime) return null;
    const sp = startTime.split(":").map(Number);
    const ep = endTime.split(":").map(Number);
    if (sp.length < 2 || ep.length < 2) return null;
    const mins = ep[0] * 60 + ep[1] - (sp[0] * 60 + sp[1]);
    if (!Number.isFinite(mins) || mins <= 0) return null;
    const h = Math.floor(mins / 60);
    const m = mins % 60;
    if (h > 0 && m > 0) return `${h}${t("hourShort")} ${m}${t("minShort")}`;
    if (h > 0) return `${h}${t("hourShort")}`;
    return `${m}${t("minShort")}`;
  }

  function resolveStoreUrl(isQr) {
    const cfg = window.SOMEWHERE || {};
    const ua = navigator.userAgent || "";
    const isAndroid = /Android/i.test(ua);
    const isApple = /iPhone|iPad|iPod|Macintosh/i.test(ua);
    if (isQr) {
      if (isAndroid && cfg.PLAY_STORE_TRIP_VIEWER_QR_URL) return cfg.PLAY_STORE_TRIP_VIEWER_QR_URL;
      if (isApple && cfg.APP_STORE_TRIP_VIEWER_QR_URL) return cfg.APP_STORE_TRIP_VIEWER_QR_URL;
    } else {
      if (isAndroid && cfg.PLAY_STORE_TRIP_VIEWER_URL) return cfg.PLAY_STORE_TRIP_VIEWER_URL;
      if (isApple && cfg.APP_STORE_TRIP_VIEWER_URL) return cfg.APP_STORE_TRIP_VIEWER_URL;
    }
    return "../download.html";
  }

  function parseHash() {
    const raw = (window.location.hash || "").replace(/^#/, "");
    if (!raw) return { token: null, spotId: null };
    const parts = raw.split("/");
    const token = parts[0] || null;
    const spotId = parts[1] === "spot" && parts[2] ? parts[2] : null;
    return { token, spotId };
  }

  function buildCityImageUrls(fileName) {
    if (typeof fileName !== "string") return null;
    const m = DEFAULT_CITY_RE.exec(fileName);
    if (!m) return null;
    const cityId = m[1];
    return {
      cdn: `https://cdn.jsdelivr.net/gh/newpaperapp/somewhere-assets@${ASSETS_TAG}/city/${cityId}.webp`,
      fallback: `https://raw.githubusercontent.com/newpaperapp/somewhere-assets/${ASSETS_TAG}/city/${cityId}.webp`,
    };
  }

  function buildGoogleMapsUrl(spot) {
    if (spot.googlePlaceId) {
      const q = encodeURIComponent(spot.googlePlaceName || spot.title || "");
      const pid = encodeURIComponent(spot.googlePlaceId);
      return `https://www.google.com/maps/search/?api=1&query=${q}&query_place_id=${pid}`;
    }
    if (typeof spot.lat === "number" && typeof spot.lng === "number") {
      const coords = `${spot.lat.toFixed(7)},${spot.lng.toFixed(7)}`;
      return `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(coords)}`;
    }
    if (spot.title) {
      return `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(spot.title)}`;
    }
    return null;
  }

  function buildEmbedMapUrl(spot) {
    const apiKey = (window.SOMEWHERE && window.SOMEWHERE.GOOGLE_MAPS_EMBED_API_KEY) || "";
    if (!apiKey || spot.role === "MOVE") return null;
    let q = null;
    if (spot.googlePlaceId) {
      q = `place_id:${spot.googlePlaceId}`;
    } else if (typeof spot.lat === "number" && typeof spot.lng === "number") {
      q = `${spot.lat.toFixed(7)},${spot.lng.toFixed(7)}`;
    }
    if (!q) return null;
    return `https://www.google.com/maps/embed/v1/place?key=${encodeURIComponent(apiKey)}&q=${encodeURIComponent(q)}`;
  }

  // Google Maps loads only after the visitor agrees; the choice is kept in this browser and asked again after 6 months.
  const MAP_CONSENT_KEY = "somewhere-map-consent";
  const MAP_CONSENT_MS = 180 * 24 * 60 * 60 * 1000;
  let mapConsentAt = 0;

  function hasMapConsent() {
    let at = mapConsentAt;
    try {
      at = Math.max(at, Number(localStorage.getItem(MAP_CONSENT_KEY)) || 0);
    } catch (e) {}
    const age = Date.now() - at;
    return at > 0 && age >= 0 && age < MAP_CONSENT_MS;
  }

  function setMapConsent(allowed) {
    const now = Date.now();
    mapConsentAt = 0;
    try {
      if (allowed) localStorage.setItem(MAP_CONSENT_KEY, String(now));
      else localStorage.removeItem(MAP_CONSENT_KEY);
    } catch (e) {
      // Keep the choice in memory only when it could not be saved, so turning maps off in another tab still counts.
      if (allowed) mapConsentAt = now;
    }
  }

  function renderMapSection(section, embedUrl, title, allowed) {
    clearEl(section);
    const mapCard = document.createElement("div");
    mapCard.className = "sw-map-card";
    section.appendChild(mapCard);
    const button = document.createElement("button");
    button.type = "button";
    if (allowed) {
      const iframe = document.createElement("iframe");
      iframe.className = "sw-map-frame";
      iframe.loading = "lazy";
      iframe.referrerPolicy = "origin";
      iframe.allowFullscreen = true;
      iframe.title = title || "Map";
      iframe.src = embedUrl;
      mapCard.appendChild(iframe);
      button.className = "sw-btn sw-btn--sm sw-btn--ghost sw-map-stop";
      button.textContent = t("mapStop");
      section.appendChild(button);
    } else {
      const consent = document.createElement("div");
      consent.className = "sw-map-consent";
      const notice = document.createElement("p");
      notice.className = "sw-map-consent__text";
      notice.textContent = t("mapNotice") + " ";
      const policy = document.createElement("a");
      policy.href = `/privacy/?lang=${encodeURIComponent(currentLang)}`;
      policy.target = "_blank";
      policy.rel = "noopener";
      policy.textContent = t("privacyPolicy");
      notice.appendChild(policy);
      consent.appendChild(notice);
      button.className = "sw-btn sw-btn--md sw-btn--primary";
      button.textContent = t("mapShow");
      consent.appendChild(button);
      mapCard.appendChild(consent);
    }
    button.addEventListener("click", function () {
      setMapConsent(!allowed);
      renderMapSection(section, embedUrl, title, !allowed);
      section.querySelector("button").focus({ preventScroll: true });
    });
  }

  const MODAL_COPY = {
    ko: { title: "SOMEWHERE 다운로드", qr: "카메라로 스캔해서 다운로드", platforms: "Android · iOS · iPadOS · macOS · visionOS 무료 다운로드" },
    en: { title: "Download SOMEWHERE", qr: "Scan with your camera to download", platforms: "Free download for Android · iOS · iPadOS · macOS · visionOS" },
    ja: { title: "SOMEWHEREをダウンロード", qr: "カメラでスキャンしてダウンロード", platforms: "Android · iOS · iPadOS · macOS · visionOS 無料ダウンロード" },
    "zh-CN": { title: "下载 SOMEWHERE", qr: "使用相机扫码下载", platforms: "Android · iOS · iPadOS · macOS · visionOS 免费下载" },
    "zh-TW": { title: "下載 SOMEWHERE", qr: "使用相機掃描下載", platforms: "Android · iOS · iPadOS · macOS · visionOS 免費下載" },
    fr: { title: "Télécharger SOMEWHERE", qr: "Scannez avec votre caméra pour télécharger", platforms: "Téléchargement gratuit sur Android · iOS · iPadOS · macOS · visionOS" },
    de: { title: "SOMEWHERE herunterladen", qr: "Mit der Kamera scannen zum Herunterladen", platforms: "Kostenloser Download für Android · iOS · iPadOS · macOS · visionOS" },
    es: { title: "Descargar SOMEWHERE", qr: "Escanea con tu cámara para descargar", platforms: "Descarga gratis en Android · iOS · iPadOS · macOS · visionOS" },
  };

  function parseIsoDateUtc(iso) {
    if (typeof iso !== "string") return null;
    const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso.trim());
    if (!m) return null;
    return new Date(Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3])));
  }

  function formatKoDate(d, includeYear, includeWeekday) {
    const y = d.getUTCFullYear();
    const m = d.getUTCMonth() + 1;
    const day = d.getUTCDate();
    const base = includeYear ? `${y}. ${m}. ${day}` : `${m}. ${day}`;
    if (!includeWeekday) return base;
    const wd = new Intl.DateTimeFormat("ko", {
      weekday: "short",
      timeZone: "UTC",
    }).format(d);
    return `${base} (${wd})`;
  }

  function formatDates(startDate, endDate) {
    const sd = parseIsoDateUtc(startDate);
    const ed = parseIsoDateUtc(endDate);
    if (currentLang === "ko") {
      if (sd && ed && startDate !== endDate) {
        const sameYear = sd.getUTCFullYear() === ed.getUTCFullYear();
        return `${formatKoDate(sd, true, false)} - ${formatKoDate(ed, !sameYear, false)}`;
      }
      if (sd) return formatKoDate(sd, true, false);
      if (ed) return formatKoDate(ed, true, false);
    }
    try {
      const fmt = new Intl.DateTimeFormat(currentLang, {
        year: "numeric",
        month: "short",
        day: "numeric",
        timeZone: "UTC",
      });
      if (sd && ed && startDate !== endDate) {
        if (typeof fmt.formatRange === "function") {
          return fmt.formatRange(sd, ed);
        }
        return `${fmt.format(sd)} – ${fmt.format(ed)}`;
      }
      if (sd) return fmt.format(sd);
      if (ed) return fmt.format(ed);
    } catch (e) {}
    if (startDate && endDate && startDate !== endDate) return `${startDate} – ${endDate}`;
    return startDate || endDate || "";
  }

  function formatDayDate(isoDate) {
    const d = parseIsoDateUtc(isoDate);
    if (!d) return isoDate || "";
    if (currentLang === "ko") {
      return formatKoDate(d, false, true);
    }
    try {
      return new Intl.DateTimeFormat(currentLang, {
        month: "short",
        day: "numeric",
        weekday: "short",
        timeZone: "UTC",
      }).format(d);
    } catch (e) {
      return isoDate;
    }
  }

  function openDownloadModal() {
    const cfg = window.SOMEWHERE || {};
    const ua = navigator.userAgent || "";
    const isAndroid = /Android/i.test(ua);
    const isIOS =
      /iPhone|iPad|iPod/i.test(ua) ||
      (/Macintosh/i.test(ua) && navigator.maxTouchPoints > 1);

    if (isAndroid && cfg.PLAY_STORE_TRIP_VIEWER_URL) {
      window.location.href = cfg.PLAY_STORE_TRIP_VIEWER_URL;
      return;
    }
    if (isIOS && cfg.APP_STORE_TRIP_VIEWER_URL) {
      window.location.href = cfg.APP_STORE_TRIP_VIEWER_URL;
      return;
    }

    const modal = document.getElementById("download-modal");
    if (!modal || typeof modal.showModal !== "function") {
      window.open(resolveStoreUrl(false), "_blank", "noopener,noreferrer");
      return;
    }
    const qrEl = document.getElementById("download-modal-qr");
    if (qrEl && !qrEl.dataset.qrDone && typeof window.qrcode === "function") {
      const qr = window.qrcode(0, "M");
      qr.addData("https://npsomewhere.com/download?src=trip-viewer-qr");
      qr.make();
      qrEl.innerHTML = qr.createSvgTag({ cellSize: 4, scalable: true });
      qrEl.dataset.qrDone = "1";
    }
    if (!modal.open) modal.showModal();
  }

  function clearEl(el) {
    while (el.firstChild) el.removeChild(el.firstChild);
  }

  function showState(kind, onRetry) {
    const stateEl = document.getElementById("state-view");
    const viewerEl = document.getElementById("viewer-shell");
    const mobileBanner = document.getElementById("mobile-banner");
    const headerMeta = document.getElementById("header-trip-meta");
    const fabNav = document.getElementById("spot-fab-nav");
    viewerEl.hidden = true;
    mobileBanner.hidden = true;
    headerMeta.hidden = true;
    if (fabNav) fabNav.hidden = true;
    stateEl.hidden = false;
    clearEl(stateEl);

    if (kind === "loading") {
      const h = document.createElement("h1");
      h.className = "sw-state__title";
      h.textContent = t("loadingTitle");
      stateEl.appendChild(h);
      for (let i = 0; i < 3; i += 1) {
        const sk = document.createElement("div");
        sk.className = "sw-skeleton";
        sk.style.width = `${80 - i * 15}%`;
        stateEl.appendChild(sk);
      }
      return;
    }

    const titleMap = {
      not_found: ["notFoundTitle", "notFoundDesc"],
      error: ["errorTitle", "errorDesc"],
      maintenance: ["maintenanceTitle", "maintenanceDesc"],
      missing: ["missingTitle", "missingDesc"],
    };
    const [titleKey, descKey] = titleMap[kind] || titleMap.error;

    const h = document.createElement("h1");
    h.className = "sw-state__title";
    h.textContent = t(titleKey);
    const p = document.createElement("p");
    p.className = "sw-state__desc";
    p.textContent = t(descKey);
    const actions = document.createElement("div");
    actions.className = "sw-state__actions";

    if (kind === "error" && onRetry) {
      const retryBtn = document.createElement("button");
      retryBtn.type = "button";
      retryBtn.className = "sw-btn sw-btn--primary sw-btn--md";
      retryBtn.textContent = t("retry");
      retryBtn.addEventListener("click", onRetry);
      actions.appendChild(retryBtn);
    }

    const dl = document.createElement("button");
    dl.type = "button";
    dl.className = "sw-btn sw-btn--primary sw-btn--md";
    dl.textContent = t("downloadApp");
    dl.addEventListener("click", openDownloadModal);
    actions.appendChild(dl);

    const home = document.createElement("a");
    home.className = "sw-btn sw-btn--ghost sw-btn--md";
    home.href = "../index.html";
    home.textContent = t("goHome");
    actions.appendChild(home);

    stateEl.appendChild(h);
    stateEl.appendChild(p);
    stateEl.appendChild(actions);
  }

  function flattenSpots(data) {
    const out = [];
    for (const day of data.days || []) {
      for (const spot of day.spots || []) {
        const key = `${day.dayIndex}:${spot.spotId != null ? spot.spotId : spot.order}`;
        out.push({ key, day, spot });
      }
    }
    return out;
  }

  function renderFabNav(allSpots, currentIdx) {
    const fabNav = document.getElementById("spot-fab-nav");
    if (!fabNav) return;
    if (allSpots.length === 0 || currentIdx < 0) {
      fabNav.hidden = true;
      clearEl(fabNav);
      return;
    }

    fabNav.hidden = false;
    clearEl(fabNav);

    const entry = allSpots[currentIdx];
    const { day, spot } = entry;
    const days = (currentData && currentData.days) || [];
    const dayArrayIdx = days.findIndex((d) => d.dayIndex === day.dayIndex);

    // 1. Date Navigation Pill
    const datePill = document.createElement("div");
    datePill.className = "sw-fab-pill";

    const prevDayBtn = document.createElement("button");
    prevDayBtn.type = "button";
    prevDayBtn.className = "sw-fab-icon-btn";
    prevDayBtn.setAttribute("aria-label", t("prevDay"));
    prevDayBtn.disabled = dayArrayIdx <= 0;
    prevDayBtn.appendChild(makeSvg("CHEVRON_LEFT"));
    prevDayBtn.addEventListener("click", () => {
      if (dayArrayIdx > 0) {
        const targetDay = days[dayArrayIdx - 1];
        const first = allSpots.find((s) => s.day.dayIndex === targetDay.dayIndex);
        if (first) selectSpot(first.key, mobileSpotOpen);
      }
    });

    const dayLabel = document.createElement("span");
    dayLabel.className = "sw-fab-day-label";
    dayLabel.textContent = `DAY${day.dayIndex}`;

    const nextDayBtn = document.createElement("button");
    nextDayBtn.type = "button";
    nextDayBtn.className = "sw-fab-icon-btn";
    nextDayBtn.setAttribute("aria-label", t("nextDay"));
    nextDayBtn.disabled = dayArrayIdx < 0 || dayArrayIdx >= days.length - 1;
    nextDayBtn.appendChild(makeSvg("CHEVRON_RIGHT"));
    nextDayBtn.addEventListener("click", () => {
      if (dayArrayIdx >= 0 && dayArrayIdx < days.length - 1) {
        const targetDay = days[dayArrayIdx + 1];
        const first = allSpots.find((s) => s.day.dayIndex === targetDay.dayIndex);
        if (first) selectSpot(first.key, mobileSpotOpen);
      }
    });

    datePill.appendChild(prevDayBtn);
    datePill.appendChild(dayLabel);
    datePill.appendChild(nextDayBtn);

    // 2. Spot Navigation Pill
    const spotPill = document.createElement("div");
    spotPill.className = "sw-fab-pill";

    const prevSpotBtn = document.createElement("button");
    prevSpotBtn.type = "button";
    prevSpotBtn.className = "sw-fab-icon-btn";
    prevSpotBtn.setAttribute("aria-label", t("prevSpot"));
    prevSpotBtn.disabled = currentIdx <= 0;
    prevSpotBtn.appendChild(makeSvg("CHEVRON_LEFT"));
    prevSpotBtn.addEventListener("click", () => {
      if (currentIdx > 0) selectSpot(allSpots[currentIdx - 1].key, mobileSpotOpen);
    });

    const colors = resolveSpotColors(spot);
    const badge = document.createElement("span");
    badge.className = "sw-fab-spot-badge";
    badge.style.setProperty("--badge-bg", colors.bg);
    badge.style.setProperty("--badge-fg", colors.fg);
    badge.textContent = spot.role === "MOVE" ? "" : spot.iconText || String(spot.order);

    const nextSpotBtn = document.createElement("button");
    nextSpotBtn.type = "button";
    nextSpotBtn.className = "sw-fab-icon-btn";
    nextSpotBtn.setAttribute("aria-label", t("nextSpot"));
    nextSpotBtn.disabled = currentIdx >= allSpots.length - 1;
    nextSpotBtn.appendChild(makeSvg("CHEVRON_RIGHT"));
    nextSpotBtn.addEventListener("click", () => {
      if (currentIdx < allSpots.length - 1) {
        selectSpot(allSpots[currentIdx + 1].key, mobileSpotOpen);
      }
    });

    spotPill.appendChild(prevSpotBtn);
    spotPill.appendChild(badge);
    spotPill.appendChild(nextSpotBtn);

    fabNav.appendChild(datePill);
    fabNav.appendChild(spotPill);
  }

  function renderSpotDetail(allSpots) {
    const detailEl = document.getElementById("spot-detail");
    clearEl(detailEl);

    const idx = allSpots.findIndex((item) => item.key === selectedSpotKey);
    const safeIdx = idx >= 0 ? idx : 0;
    const entry = allSpots[safeIdx];
    if (!entry) {
      renderFabNav([], -1);
      return;
    }
    selectedSpotKey = entry.key;

    const { spot } = entry;
    const isMove = spot.role === "MOVE";
    const colors = resolveSpotColors(spot);
    const typeLabel = formatSpotTypeLabel(spot);
    const durationText = computeDurationText(spot.startTime, spot.endTime);

    // 1. SpotSummaryCard (exact app layout)
    const summaryCard = document.createElement("div");
    summaryCard.className = "sw-summary-card";

    const leftCol = document.createElement("div");
    leftCol.className = "sw-summary-card__left";

    const titleEl = document.createElement("h2");
    titleEl.className = "sw-summary-card__title";
    titleEl.textContent = spot.title || t("noTitle");
    leftCol.appendChild(titleEl);

    const timeRow = document.createElement("div");
    timeRow.className = "sw-summary-card__time-row";
    if (spot.startTime || spot.endTime) {
      if (spot.startTime) {
        const st = document.createElement("span");
        st.textContent = formatTimeText(spot.startTime);
        timeRow.appendChild(st);
      }
      if (spot.endTime) {
        timeRow.appendChild(makeSvg("ARROW_RIGHT", "sw-summary-card__arrow"));
        const et = document.createElement("span");
        et.textContent = formatTimeText(spot.endTime);
        timeRow.appendChild(et);
      }
      if (durationText) {
        const dur = document.createElement("span");
        dur.className = "sw-summary-card__duration";
        dur.textContent = durationText;
        timeRow.appendChild(dur);
      }
    } else if (typeLabel) {
      const catSpan = document.createElement("span");
      catSpan.className = "sw-summary-card__cat-fallback";
      catSpan.textContent = typeLabel;
      timeRow.appendChild(catSpan);
    }
    leftCol.appendChild(timeRow);
    summaryCard.appendChild(leftCol);

    const rightCol = document.createElement("div");
    rightCol.className = "sw-summary-card__right";
    const iconBox = document.createElement("span");
    iconBox.className = "sw-cat-icon" + (isMove ? " sw-cat-icon--move" : "");
    iconBox.style.setProperty("--icon-bg", colors.bg);
    const iconKey = isMove ? spot.movementType || "OTHER" : spot.category || "OTHER";
    iconBox.appendChild(makeSvg(iconKey));
    rightCol.appendChild(iconBox);
    summaryCard.appendChild(rightCol);
    detailEl.appendChild(summaryCard);

    // 2. SpotMapCard (Google Maps Embed iframe, loaded after consent)
    const embedUrl = buildEmbedMapUrl(spot);
    if (embedUrl) {
      const mapSection = document.createElement("div");
      mapSection.className = "sw-map-section";
      renderMapSection(mapSection, embedUrl, spot.title, hasMapConsent());
      detailEl.appendChild(mapSection);
    }

    // 3. SpotActionButton (Google Maps button — exact 52dp height, 22dp radius, surfaceBright)
    const mapsUrl = buildGoogleMapsUrl(spot);
    if (!isMove || mapsUrl) {
      const actionCard = document.createElement("a");
      actionCard.className =
        "sw-action-card" + (mapsUrl ? "" : " sw-action-card--disabled");
      if (mapsUrl) {
        actionCard.href = mapsUrl;
        actionCard.target = "_blank";
        actionCard.rel = "noopener noreferrer";
      }
      actionCard.appendChild(
        makeSvg(isMove ? "DIRECTIONS" : "MAP_PIN", "sw-action-card__icon")
      );
      const textCol = document.createElement("div");
      textCol.className = "sw-action-card__text-col";
      const actTitle = document.createElement("div");
      actTitle.className = "sw-action-card__title";
      actTitle.textContent = isMove ? t("googleMapsDirections") : t("googleMaps");
      textCol.appendChild(actTitle);

      if (spot.googlePlaceName) {
        const sub = document.createElement("div");
        sub.className = "sw-action-card__sub";
        sub.textContent = spot.googlePlaceName;
        textCol.appendChild(sub);
      }
      actionCard.appendChild(textCol);
      detailEl.appendChild(actionCard);
    }

    // 4. MemoCard (exact View Mode: no top label, bodyLarge 17px, "No notes" in onSurfaceVariant when empty; hidden when includeMemo is false)
    if (currentData && currentData.includeMemo) {
      const hasMemo = typeof spot.memo === "string" && spot.memo.trim().length > 0;
      const memoCard = document.createElement("div");
      memoCard.className = "sw-memo-card";
      const memoP = document.createElement("p");
      memoP.className =
        "sw-memo-card__text" + (hasMemo ? "" : " sw-memo-card__text--empty");
      memoP.textContent = hasMemo ? spot.memo : t("noNotes");
      memoCard.appendChild(memoP);
      detailEl.appendChild(memoCard);
    }

    // 5. Floating FAB DateSpotNavigationButtons
    renderFabNav(allSpots, safeIdx);
  }

  function selectSpot(spotKey, openMobile, updateHash) {
    selectedSpotKey = spotKey;
    mobileSpotOpen = Boolean(openMobile);
    if (updateHash !== false && loadedToken && currentData) {
      const allSpots = flattenSpots(currentData);
      const entry = allSpots.find((item) => item.key === spotKey);
      if (entry && entry.spot.spotId != null) {
        const nextHash = `#${loadedToken}/spot/${entry.spot.spotId}`;
        if (window.location.hash !== nextHash) {
          window.location.hash = nextHash;
          return;
        }
      }
    }
    renderViewer();
  }

  function renderViewer() {
    if (!currentData) return;
    const allSpots = flattenSpots(currentData);

    const stateEl = document.getElementById("state-view");
    const viewerEl = document.getElementById("viewer-shell");
    const mobileBanner = document.getElementById("mobile-banner");
    const headerMeta = document.getElementById("header-trip-meta");
    stateEl.hidden = true;
    viewerEl.hidden = false;
    mobileBanner.hidden = false;
    headerMeta.hidden = false;

    viewerEl.classList.toggle("sw-split--spot-open", mobileSpotOpen && allSpots.length > 0);

    const trip = currentData.trip || {};
    const title = trip.title || t("untitled");
    const dates = formatDates(trip.startDate, trip.endDate);
    document.title = `${title} — SOMEWHERE`;
    document.getElementById("header-trip-title").textContent = title;
    document.getElementById("header-trip-dates").textContent = dates;
    document.getElementById("trip-title").textContent = title;
    document.getElementById("trip-dates").textContent = dates;

    const memoEl = document.getElementById("trip-memo");
    if (currentData.includeMemo && trip.memo) {
      memoEl.hidden = false;
      memoEl.textContent = trip.memo;
    } else {
      memoEl.hidden = true;
      memoEl.textContent = "";
    }

    const heroEl = document.getElementById("trip-hero");
    const coverWrap = document.getElementById("trip-cover-wrap");
    const coverImg = document.getElementById("trip-cover-img");
    const cityUrls = buildCityImageUrls(trip.defaultCityImage);
    if (cityUrls) {
      coverWrap.hidden = false;
      if (heroEl) heroEl.classList.add("sw-hero--has-cover");
      if (coverImg.dataset.city !== trip.defaultCityImage) {
        coverImg.dataset.city = trip.defaultCityImage;
        coverImg.onerror = function () {
          if (coverImg.src !== cityUrls.fallback) {
            coverImg.src = cityUrls.fallback;
          } else {
            coverWrap.hidden = true;
            if (heroEl) heroEl.classList.remove("sw-hero--has-cover");
          }
        };
        coverImg.src = cityUrls.cdn;
      }
    } else {
      coverWrap.hidden = true;
      if (heroEl) heroEl.classList.remove("sw-hero--has-cover");
    }

    const chipsEl = document.getElementById("day-chips");
    clearEl(chipsEl);
    const listEl = document.getElementById("timeline-list");
    clearEl(listEl);

    if (allSpots.length === 0) {
      const emptyBox = document.createElement("div");
      emptyBox.className = "sw-state";
      emptyBox.style.margin = "24px 0";
      const eh = document.createElement("h2");
      eh.className = "sw-state__title";
      eh.textContent = t("emptyTitle");
      const ep = document.createElement("p");
      ep.className = "sw-state__desc";
      ep.textContent = t("emptyDesc");
      emptyBox.appendChild(eh);
      emptyBox.appendChild(ep);
      listEl.appendChild(emptyBox);
      clearEl(document.getElementById("spot-detail"));
      renderFabNav([], -1);
      return;
    }

    // TripDayFilterChips (DAY 1, DAY 2 with day.color selected fill)
    const makeChip = (label, dayIdx, dayHex) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.setAttribute("role", "tab");
      const active = selectedDayIndex === dayIdx;
      btn.setAttribute("aria-selected", active ? "true" : "false");
      btn.className = "sw-chip" + (active ? " sw-chip--active" : "");
      if (active && dayHex) {
        btn.style.setProperty("--chip-bg", dayHex);
        btn.style.setProperty("--chip-fg", contrastOnColor(dayHex));
      }
      btn.textContent = label;
      btn.addEventListener("click", () => {
        selectedDayIndex = dayIdx;
        renderViewer();
      });
      return btn;
    };
    chipsEl.appendChild(makeChip(t("allDays"), 0, null));
    for (const day of currentData.days || []) {
      chipsEl.appendChild(
        makeChip(`DAY ${day.dayIndex}`, day.dayIndex, resolveDayColor(day))
      );
    }

    const visibleDays = (currentData.days || []).filter(
      (d) => selectedDayIndex === 0 || d.dayIndex === selectedDayIndex
    );

    if (!selectedSpotKey && allSpots.length > 0) {
      selectedSpotKey = allSpots[0].key;
    }

    for (const day of visibleDays) {
      const section = document.createElement("section");
      section.className = "sw-date-section";

      // Outside header ABOVE DateCard: DAY 1  2026-04-10
      const outerHead = document.createElement("div");
      outerHead.className = "sw-date-outer-head";
      const daySpan = document.createElement("span");
      daySpan.className = "sw-date-outer-day";
      daySpan.textContent = `DAY ${day.dayIndex}`;
      outerHead.appendChild(daySpan);
      if (day.date) {
        const dateSpan = document.createElement("span");
        dateSpan.className = "sw-date-outer-date";
        dateSpan.textContent = formatDayDate(day.date);
        outerHead.appendChild(dateSpan);
      }
      section.appendChild(outerHead);

      // DateCard SomewhereCard (22dp radius, surfaceBright)
      const dateCard = document.createElement("div");
      dateCard.className = "sw-date-card";

      // Card top row: SetDateColorButton (16px circle) + Date Title
      const titleRow = document.createElement("div");
      titleRow.className = "sw-date-card__title-row";
      const colorDot = document.createElement("span");
      colorDot.className = "sw-date-color-dot";
      colorDot.style.background = resolveDayColor(day);
      titleRow.appendChild(colorDot);
      const dayTitleEl = document.createElement("span");
      dayTitleEl.className =
        "sw-date-card__title-text" + (day.title ? "" : " sw-date-card__title-placeholder");
      dayTitleEl.textContent = day.title || t("noDateTitle");
      titleRow.appendChild(dayTitleEl);
      dateCard.appendChild(titleRow);

      // ListItemDivider (16px horizontal inset)
      const divider = document.createElement("div");
      divider.className = "sw-date-card__divider";
      dateCard.appendChild(divider);

      // GraphListItem rows
      const spots = day.spots || [];
      spots.forEach((spot, sIdx) => {
        const key = `${day.dayIndex}:${spot.spotId != null ? spot.spotId : spot.order}`;
        const isMove = spot.role === "MOVE";
        const isPrevMove = sIdx > 0 && spots[sIdx - 1].role === "MOVE";
        const isNextMove = sIdx < spots.length - 1 && spots[sIdx + 1].role === "MOVE";
        const colors = resolveSpotColors(spot);
        const isFirst = !isMove && sIdx === 0 && !isPrevMove;
        const isLast = !isMove && sIdx === spots.length - 1 && !isNextMove;

        const row = document.createElement("button");
        row.type = "button";
        row.className =
          "sw-graph-row" + (selectedSpotKey === key ? " sw-graph-row--selected" : "");
        row.style.setProperty("--row-tint", colors.tint);
        row.addEventListener("click", () => selectSpot(key, true));

        // Left sideText (startTime, centered 70px, bodySmall 13px Regular tnum)
        const side = document.createElement("div");
        side.className = "sw-graph-side";
        side.textContent = spot.startTime ? formatTimeText(spot.startTime) : "";
        row.appendChild(side);

        // Center 40px rail: dotted full-height line (no circle) for MOVE, solid 7px line + 24px circle for non-MOVE
        const rail = document.createElement("div");
        rail.className = "sw-graph-rail";
        if (isMove) {
          const dottedLine = document.createElement("span");
          dottedLine.className = "sw-graph-line sw-graph-line--dotted-full";
          rail.appendChild(dottedLine);
        } else {
          if (!isFirst) {
            const topLine = document.createElement("span");
            topLine.className =
              "sw-graph-line sw-graph-line--top" +
              (isPrevMove ? " sw-graph-line--top-rounded" : "");
            rail.appendChild(topLine);
          }
          if (!isLast) {
            const botLine = document.createElement("span");
            botLine.className =
              "sw-graph-line sw-graph-line--bottom" +
              (isNextMove ? " sw-graph-line--bottom-rounded" : "");
            rail.appendChild(botLine);
          }
          const point = document.createElement("span");
          point.className = "sw-graph-point";
          point.style.setProperty("--point-bg", colors.bg);
          point.style.setProperty("--point-fg", colors.fg);
          point.textContent = spot.iconText || String(spot.order);
          rail.appendChild(point);
        }
        row.appendChild(rail);

        // Right body (title only; memo is shown in Spot detail)
        const body = document.createElement("div");
        body.className = "sw-graph-body";
        const titleEl = document.createElement("div");
        titleEl.className = "sw-graph-title";
        titleEl.textContent = spot.title || (isMove ? formatSpotTypeLabel(spot) : t("noTitle"));
        body.appendChild(titleEl);

        row.appendChild(body);
        dateCard.appendChild(row);
      });

      section.appendChild(dateCard);
      listEl.appendChild(section);
    }

    renderSpotDetail(allSpots);
  }

  function applyStaticCopy() {
    document.documentElement.lang = currentLang;
    document.getElementById("header-download-btn").textContent = t("downloadApp");
    document.getElementById("spot-back-btn").textContent = `← ${t("backToTrip")}`;
    document.getElementById("desktop-cta-text").textContent = t("desktopCta");
    document.getElementById("desktop-cta-btn").textContent = t("downloadApp");
    document.getElementById("mobile-banner-text").textContent = t("bannerText");
    document.getElementById("mobile-banner-btn").textContent = t("downloadApp");
    const select = document.getElementById("lang-select");
    const labelEl = document.getElementById("lang-picker-label");
    if (select) {
      select.value = currentLang;
      const opt = select.options[select.selectedIndex];
      if (labelEl && opt) labelEl.textContent = opt.textContent;
    }
    const mc = MODAL_COPY[currentLang] || MODAL_COPY.en;
    const cfg = window.SOMEWHERE || {};
    const mTitle = document.getElementById("download-modal-title");
    const mQrCap = document.getElementById("download-modal-qr-caption");
    const mPlat = document.getElementById("download-modal-platforms");
    const mIos = document.getElementById("download-modal-ios");
    const mAnd = document.getElementById("download-modal-android");
    const mClose = document.getElementById("download-modal-close");
    if (mTitle) mTitle.textContent = mc.title;
    if (mQrCap) mQrCap.textContent = mc.qr;
    if (mPlat) mPlat.textContent = mc.platforms;
    if (mClose) mClose.setAttribute("aria-label", t("close"));
    if (mIos && cfg.APP_STORE_TRIP_VIEWER_URL) mIos.href = cfg.APP_STORE_TRIP_VIEWER_URL;
    if (mAnd && cfg.PLAY_STORE_TRIP_VIEWER_URL) mAnd.href = cfg.PLAY_STORE_TRIP_VIEWER_URL;
    const themeBtn = document.getElementById("theme-toggle");
    if (themeBtn) {
      themeBtn.setAttribute(
        "aria-label",
        getActiveTheme() === "dark" ? t("switchToLight") : t("switchToDark")
      );
    }
  }

  async function loadShare() {
    const { token, spotId } = parseHash();
    if (!token || !TOKEN_RE.test(token)) {
      loadedToken = null;
      currentData = null;
      showState("missing");
      return;
    }

    if (token === loadedToken && currentData) {
      const allSpots = flattenSpots(currentData);
      if (spotId) {
        const matched = allSpots.find(
          (item) => String(item.spot.spotId) === String(spotId)
        );
        if (matched) {
          selectedSpotKey = matched.key;
          mobileSpotOpen = true;
        }
      } else {
        mobileSpotOpen = false;
      }
      renderViewer();
      return;
    }

    const apiUrl =
      (window.SOMEWHERE && window.SOMEWHERE.PUBLIC_SHARE_API_URL) || "";
    if (!apiUrl) {
      showState("error", loadShare);
      return;
    }

    showState("loading");
    try {
      const resp = await fetch(apiUrl, {
        method: "GET",
        headers: { "X-Share-Token": token },
      });
      if (resp.status === 404) {
        loadedToken = null;
        currentData = null;
        showState("not_found");
        return;
      }
      if (resp.status === 503) {
        loadedToken = null;
        currentData = null;
        showState("maintenance", loadShare);
        return;
      }
      if (!resp.ok) {
        loadedToken = null;
        currentData = null;
        showState("error", loadShare);
        return;
      }
      loadedToken = token;
      currentData = await resp.json();
      selectedDayIndex = 0;
      const allSpots = flattenSpots(currentData);
      if (spotId) {
        const matched = allSpots.find(
          (item) => String(item.spot.spotId) === String(spotId)
        );
        if (matched) {
          selectedSpotKey = matched.key;
          mobileSpotOpen = true;
        }
      } else {
        mobileSpotOpen = false;
      }
      renderViewer();
    } catch (e) {
      loadedToken = null;
      currentData = null;
      showState("error", loadShare);
    }
  }

  document.addEventListener("DOMContentLoaded", function () {
    let savedTheme = null;
    try {
      const s = localStorage.getItem(THEME_KEY);
      if (s === "dark" || s === "light") savedTheme = s;
    } catch (e) {}
    if (savedTheme) applyTheme(savedTheme, false);
    applyStaticCopy();

    const themeBtn = document.getElementById("theme-toggle");
    if (themeBtn) {
      themeBtn.addEventListener("click", function () {
        const next = getActiveTheme() === "dark" ? "light" : "dark";
        applyTheme(next, true);
        if (currentData) renderViewer();
      });
    }

    const langSelect = document.getElementById("lang-select");
    if (langSelect) {
      langSelect.addEventListener("change", function (e) {
        const next = e.target.value;
        if (!COPY[next]) return;
        currentLang = next;
        try {
          localStorage.setItem("somewhere-lang", next);
        } catch (err) {}
        applyStaticCopy();
        if (currentData) {
          renderViewer();
        } else {
          loadShare();
        }
      });
    }

    const backBtn = document.getElementById("spot-back-btn");
    if (backBtn) {
      backBtn.addEventListener("click", function () {
        mobileSpotOpen = false;
        if (loadedToken && window.location.hash !== `#${loadedToken}`) {
          window.location.hash = `#${loadedToken}`;
        } else {
          renderViewer();
        }
      });
    }

    document.querySelectorAll("[data-open-download]").forEach((btn) => {
      btn.addEventListener("click", openDownloadModal);
    });

    const dlModal = document.getElementById("download-modal");
    const dlClose = document.getElementById("download-modal-close");
    if (dlClose && dlModal) {
      dlClose.addEventListener("click", () => dlModal.close());
    }
    if (dlModal) {
      dlModal.addEventListener("click", (e) => {
        if (e.target === dlModal) dlModal.close();
      });
    }

    if (window.matchMedia) {
      const darkMq = window.matchMedia("(prefers-color-scheme: dark)");
      const onThemeChange = () => {
        if (!document.documentElement.getAttribute("data-theme") && currentData) {
          renderViewer();
        }
      };
      if (typeof darkMq.addEventListener === "function") {
        darkMq.addEventListener("change", onThemeChange);
      } else if (typeof darkMq.addListener === "function") {
        darkMq.addListener(onThemeChange);
      }
    }

    window.addEventListener("hashchange", loadShare);
    loadShare();
  });
})();
