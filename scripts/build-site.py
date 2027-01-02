"""Build static localized landing pages using the existing HTML and JS catalog.

Requires Python 3.9+ and Node.js 22+. No package install or browser is needed.
Only public files are copied; scripts, source screenshots and repository
metadata never enter the deployment artifact. Output is the ignored dist/ tree.
"""
import hashlib
import html
import json
import os
import re
import shutil
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urlencode, urljoin, urlsplit, urlunsplit
from zoneinfo import ZoneInfo

from site_common import IMPORT_PLACE_COPY, ROOT, ORIGIN, catalog, home_path
from content_i18n import UI_LABELS
from content_pages import SITE_PAGE_LABELS, build_content_pages, build_rss_feed

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
LOCALES = {"ko": "ko_KR", "en": "en_US", "ja": "ja_JP", "zh-CN": "zh_CN", "zh-TW": "zh_TW",
           "fr": "fr_FR", "de": "de_DE", "es": "es_ES"}
BREADCRUMB_LABELS = {
    "ko": "현재 위치", "en": "Breadcrumb", "ja": "パンくずリスト",
    "zh-CN": "面包屑导航", "zh-TW": "導覽路徑",
    "fr": "Fil d’Ariane", "de": "Brotkrümelnavigation", "es": "Ruta de navegación",
}
# Direct canonical regional legal links per site language; main.js preserves saved region,
# EU-English browser locale, and Chinese-to-Korean-English routing on click via /privacy/ and /terms/.
LEGAL_ROUTES = {
    "ko": {"privacy.html": "/privacy.html", "terms.html": "/terms.html"},
    "en": {"privacy.html": "/us/privacy.html", "terms.html": "/us/terms.html"},
    "ja": {"privacy.html": "/ja/privacy.html", "terms.html": "/ja/terms.html"},
    "zh-CN": {"privacy.html": "/privacy.html", "terms.html": "/terms.html"},
    "zh-TW": {"privacy.html": "/privacy.html", "terms.html": "/terms.html"},
    "fr": {"privacy.html": "/eu/fr/privacy.html", "terms.html": "/eu/fr/terms.html"},
    "de": {"privacy.html": "/eu/de/privacy.html", "terms.html": "/eu/de/terms.html"},
    "es": {"privacy.html": "/eu/es/privacy.html", "terms.html": "/eu/es/terms.html"},
}
# Hand-written feature pages: features/<slug>/<lang>.html holds the localized <title>, description
# and <main>, wrapped in features/_shell.html and served at feature_path(slug, lang).
# Each date is the page's last content change and becomes its sitemap lastmod.
FEATURE_PAGES = {"expense": "2026-12-08", "map": "2026-12-30", "together": "2026-12-10", "ai": "2026-11-27",
                 "packing": "2026-11-27", "vouchers": "2026-12-04"}
FEATURE_LANGUAGES = ["ko", "en", "ja", "zh-CN", "zh-TW", "fr", "de", "es"]
IMPORT_PLACE_LANGUAGES = ["ko", "en"]
# Hand-written how-to guides: guides/<slug>/<lang>.html holds the localized <title>, description
# and <main>, wrapped in features/_shell.html and served at guide_path(lang, slug).
# Each value is (published, last content change, languages); the second becomes the sitemap lastmod.
GUIDE_LANGUAGES = FEATURE_LANGUAGES
GUIDE_PAGES = {
    "triple-alternative": ("2026-12-30", "2026-12-30", ["ko"]),
    "google-maps-list-to-itinerary": ("2026-12-30", "2026-12-30", ["ko", "en"]),
    "split-travel-expenses": ("2026-12-22", "2026-12-22", GUIDE_LANGUAGES),
    "shared-fund-private-expenses": ("2026-12-22", "2026-12-22", GUIDE_LANGUAGES),
    "foreign-currency-settlement": ("2026-12-22", "2026-12-22", GUIDE_LANGUAGES),
    "receipts-to-spreadsheet": ("2026-12-22", "2026-12-22", GUIDE_LANGUAGES),
}
# Guide list copy: (heading, description, author line with {np}, link to the expense feature page).
GUIDES_COPY = {
    "ko": ("여행 가이드", "트리플(NOL 통합) 이후 갈아타기, Google 지도 저장 목록으로 일정 만들기, 여행 경비 정산·공금·환율·영수증 정리까지 실전 방법을 정리했어요",
           "작성: SOMEWHERE를 만드는 {np}", "SOMEWHERE 여행 경비 정산 기능"),
    "en": ("Travel Guides", "Practical guides to turning Google Maps lists into itineraries, splitting travel costs with friends, running a shared fund, choosing an exchange rate, and organizing receipts",
           "By {np}, the maker of SOMEWHERE", "Expense splitting in SOMEWHERE"),
    "ja": ("旅行費用ガイド", "友達との割り勘、共同経費の管理、為替レートの決め方、レシートの整理まで、旅行のお金の管理に役立つ方法を計算例と一緒に紹介します",
           "作成：SOMEWHEREを開発する{np}", "SOMEWHEREの割り勘・精算機能"),
    "zh-CN": ("旅行费用指南", "和朋友 AA、管理共同基金、选择汇率、整理小票，用计算示例了解旅行中的各种费用管理方法",
              "作者：SOMEWHERE 开发者 {np}", "SOMEWHERE 旅行分账功能"),
    "zh-TW": ("旅行費用指南", "和朋友分帳、管理公費、選擇匯率、整理收據，用計算範例了解旅行中的各種費用管理方法",
              "作者：SOMEWHERE 開發者 {np}", "SOMEWHERE 旅行分帳功能"),
    "fr": ("Guides des dépenses de voyage", "Partager les frais entre amis, gérer une cagnotte, choisir un taux de change et organiser ses tickets : des guides pratiques avec des exemples chiffrés",
           "Par {np}, l’éditeur de SOMEWHERE", "Partager les dépenses avec SOMEWHERE"),
    "de": ("Ratgeber Reisekosten", "Kosten mit Freunden teilen, eine Reisekasse führen, den Wechselkurs wählen und Belege ordnen: praktische Ratgeber mit Rechenbeispielen",
           "Von {np}, dem Entwickler von SOMEWHERE", "Reisekosten abrechnen mit SOMEWHERE"),
    "es": ("Guías de gastos de viaje", "Dividir gastos con amigos, gestionar un fondo común, elegir el tipo de cambio y organizar recibos: guías prácticas con ejemplos de cálculo",
           "Por {np}, creador de SOMEWHERE", "Dividir gastos con SOMEWHERE"),
}
LANDING_LASTMOD = "2026-12-23"
IMPORT_PLACE_LASTMOD = "2026-12-10"
PROTECTED_HTML = {"join/index.html", "privacy/index.html", "terms/index.html"}
APP_SCREENSHOT_TEMPLATES = [
    "1-apple-{lang}-trips.webp",
    "2-android-{lang}-tripmap.webp",
    "6-apple-{lang}-expense.webp",
    "7-apple-{lang}-tripmates.webp",
    "10-apple-{lang}-supplies.webp",
    "10-apple-{lang}-ticket.webp",
]
OG_IMAGE_SCHEMA = {
    "@type": "ImageObject",
    "url": ORIGIN + "/assets/img/og-image.jpg",
    "width": 2400,
    "height": 1260,
}
# Legal shells: page -> (fragment folder, page language, script listing its versions).
# Each fragment's file name is its effective date. The build embeds the version in
# force on the build day in Korea, and a daily scheduled deploy keeps it current.
LEGAL_DOCUMENTS = {
    "privacy.html": ("assets/legal/privacy", "ko", "assets/js/privacy.js"),
    "terms.html": ("assets/legal/terms", "ko", "assets/js/terms.js"),
    **{f"{page}/{doc}.html": (f"assets/legal/{key}/{doc}", key.split("/")[1], "assets/js/regional-legal.js")
       for key, page in {"us/en": "us", "eu/en": "eu", "eu/fr": "eu/fr", "eu/de": "eu/de",
                         "eu/es": "eu/es", "jp/ja": "ja"}.items()
       for doc in ["privacy", "terms"]},
}
LEGAL_MONTHS = {
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September",
           "October", "November", "December"],
    "fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre",
           "octobre", "novembre", "décembre"],
    "de": ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September",
           "Oktober", "November", "Dezember"],
    "es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre",
           "octubre", "noviembre", "diciembre"],
}
LEGAL_BODY = re.compile(r"(<!-- legal-body:start -->\n).*?(\n<!-- legal-body:end -->)", re.S)


def feature_path(slug, lang):
    return home_path(lang) + "features/" + slug + "/"


def guide_path(lang, slug=""):
    return home_path(lang) + "guides/" + (f"{slug}/" if slug else "")


def whats_new_path(lang):
    return home_path(lang) + "whats-new/"


def notices_path(lang):
    return home_path(lang) + "notices/"


def notice_path(nid, lang):
    return home_path(lang) + f"notices/{nid}/"


def import_place_path(lang):
    return "/import-place" if lang == "ko" else f"/{lang.lower()}/import-place/"


def with_query_param(href, key, value):
    parts = urlsplit(href)
    params = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if k != key]
    params.append((key, value))
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(params), parts.fragment))


def alternates_html(path_for, languages, default_lang="en"):
    return "\n    ".join(
        f'<link rel="alternate" hreflang="{alternative}" href="{ORIGIN + path_for(default_lang if alternative == "x-default" else alternative)}" />'
        for alternative in languages + ["x-default"])


def locale_alternates_html(lang, languages):
    return "\n    ".join(
        f'<meta property="og:locale:alternate" content="{LOCALES[alternative]}" />'
        for alternative in languages if alternative != lang)


def common_shell_values(lang, data):
    dictionary, english = data["translations"][lang], data["translations"]["en"]

    def translate(key):
        assert key in dictionary or key in english, f"Missing translation: {lang}/{key}"
        return dictionary.get(key, english.get(key))

    return {
        "lang": lang,
        "locale": LOCALES[lang],
        "home": home_path(lang),
        "language_name": html.escape(translate("lang.option." + lang)),
        "language_label": html.escape(translate("lang.select")),
        "theme_label": html.escape(translate("theme.toggle")),
        "nav_features": html.escape(translate("nav.features")),
        "nav_live": html.escape(translate("nav.live")),
        "nav_pro": html.escape(translate("nav.pro")),
        "nav_download": html.escape(translate("nav.downloadCta")),
        "nav_close": html.escape(translate("nav.close")),
        "modal_title": html.escape(translate("modal.title")),
        "modal_qr": html.escape(translate("cta.qr")),
        "modal_platforms": html.escape(translate("modal.platforms")),
        "import_place_href": import_place_path("ko" if lang == "ko" else "en"),
        "footer_import_place": html.escape(translate("footer.importPlace")),
        "footer_contact": html.escape(translate("footer.contact")),
        "copy_email_label": html.escape(translate("footer.copyEmail")),
        "notices_href": notices_path(lang),
        "whats_new_href": whats_new_path(lang),
        "privacy": LEGAL_ROUTES[lang]["privacy.html"],
        "terms": LEGAL_ROUTES[lang]["terms.html"],
        "footer_privacy": html.escape(translate("footer.privacy")),
        "footer_terms": html.escape(translate("footer.terms")),
        "footer_notices": html.escape(translate("footer.notices")),
        "footer_whats_new": html.escape(translate("whatsNew.title")),
        "footer_business": html.escape(translate("footer.business")),
        "footer_business_info": translate("footer.businessInfo"),
        "footer_legal": html.escape(translate("footer.legal")),
    }


def build_day():
    """Today in Korea, or SITE_BUILD_DATE (YYYY-MM-DD) to preview a future switch."""
    return os.environ.get("SITE_BUILD_DATE") or datetime.now(ZoneInfo("Asia/Seoul")).date().isoformat()


def legal_versions(folder):
    """Effective dates of a document's fragments, newest first."""
    return sorted((p.stem for p in (ROOT / folder).glob("*.html")
                   if re.fullmatch(r"\d{4}-\d{2}-\d{2}", p.stem)), reverse=True)


def legal_date(day, lang):
    """Same wording as legal-doc.js labels, for pages read without JavaScript."""
    year, month, date = (int(part) for part in day.split("-"))
    if lang == "ko":
        return f"{year}년 {month}월 {date}일"
    if lang == "ja":
        return f"{year}年{month}月{date}日"
    name = LEGAL_MONTHS[lang][month - 1]
    return {"fr": f"{'1er' if date == 1 else date} {name} {year}", "de": f"{date}. {name} {year}",
            "es": f"{date} de {name} de {year}"}.get(lang, f"{name} {date}, {year}")


def validate_legal():
    """Version lists match the fragment files, and sources embed their newest fragment."""
    normalize = lambda value: re.sub(r"\s+", " ", value).strip()
    regional = {}
    for key, ids in re.findall(r'"(\w+/\w+/\w+)": \[([^\]]*)\]', (ROOT / "assets/js/regional-legal.js").read_text()):
        regional[key] = re.findall(r'"([\d-]+)"', ids)
    for page, (folder, _, script) in LEGAL_DOCUMENTS.items():
        files = legal_versions(folder)
        if script.endswith("regional-legal.js"):
            listed = regional.get(folder.removeprefix("assets/legal/"), [])
        else:
            listed = re.findall(re.escape(folder) + r"/([\d-]+)\.html", (ROOT / script).read_text())
        assert sorted(listed, reverse=True) == files, f"{script} must list every fragment in {folder}"
        source = (ROOT / page).read_text()
        body = LEGAL_BODY.search(source)
        assert body, f"Missing legal body markers in {page}"
        newest = (ROOT / folder / f"{files[0]}.html").read_text()
        assert normalize(body.group(0)[len(body[1]):-len(body[2])]) == normalize(newest), \
            f"{page} must embed {folder}/{files[0]}.html"
        assert f'data-legal-embedded="{files[0]}"' in source, f"{page} must mark {files[0]} as embedded"


def embed_legal(output, day):
    """Puts the version in force on `day` into each built legal shell; returns page -> its date."""
    in_force = {}
    for page, (folder, lang, _) in LEGAL_DOCUMENTS.items():
        current = next(v for v in legal_versions(folder) if v <= day)
        fragment = (ROOT / folder / f"{current}.html").read_text().rstrip("\n")
        target = output / page
        content = LEGAL_BODY.sub(lambda match: match[1] + fragment + match[2], target.read_text())
        content = re.sub(r'data-legal-embedded="[^"]*"', f'data-legal-embedded="{current}"', content)
        content = re.sub(r"(<span data-eff-date>)[^<]*(</span>)",
                         lambda match: match[1] + legal_date(current, lang) + match[2], content)
        target.write_text(content)
        in_force[page] = current
    return in_force


class Element:
    def __init__(self, tag, attrs=()):
        self.tag, self.attrs, self.children = tag, dict(attrs), []

    def render(self):
        attrs = "".join(" " + key + ("" if value is None else '="' + html.escape(value, quote=True) + '"')
                        for key, value in self.attrs.items())
        start = "<" + self.tag + attrs + ">"
        if self.tag in VOID:
            return start
        return start + "".join(c.render() if isinstance(c, Element) else c for c in self.children) + "</" + self.tag + ">"


class Document(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=False)
        self.root = Element("document")
        self.stack = [self.root]
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        node = Element(tag, attrs)
        self.stack[-1].children.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        assert self.stack[-1].tag == tag, f"Unexpected closing tag: {tag}"
        self.stack.pop()

    def handle_data(self, data):
        self.stack[-1].children.append(data)

    def handle_comment(self, data):
        self.handle_data("<!--" + data + "-->")

    def handle_decl(self, decl):
        self.handle_data("<!" + decl + ">")

    def handle_entityref(self, name):
        self.handle_data("&" + name + ";")

    def handle_charref(self, name):
        self.handle_data("&#" + name + ";")

    def elements(self, node=None):
        for child in (node or self.root).children:
            if isinstance(child, Element):
                yield child
                yield from self.elements(child)

    def render(self):
        return "".join(c.render() if isinstance(c, Element) else c for c in self.root.children)


def text(value):
    return html.unescape(re.sub("<[^>]*>", "", value)).strip()


def validate_resources(output):
    """Check all public HTML and CSS, including utility-page inline fonts."""
    def check_url(source, value):
        parts = urlsplit(value)
        if parts.scheme or parts.netloc or not parts.path:
            return
        base = "https://local/" + source.relative_to(output).as_posix()
        path = unquote(urlsplit(urljoin(base, value)).path).lstrip("/")
        assert (output / path).is_file(), f"Broken resource in {source.relative_to(output)}: {value}"

    def check_css(source, css):
        for match in re.finditer(r"url\(\s*(?:\"([^\"]*)\"|'([^']*)'|([^)]*))\s*\)", css):
            value = next(group for group in match.groups() if group is not None).strip()
            check_url(source, value)

    class ResourceParser(HTMLParser):
        def __init__(self, source):
            super().__init__()
            self.source = source
            self.in_style = False

        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            if tag == "style":
                self.in_style = True
            if tag in {"img", "script", "link", "source"}:
                for attribute in ["src", "href"]:
                    if attrs.get(attribute):
                        check_url(self.source, attrs[attribute])
            if tag in {"img", "source"} and attrs.get("srcset"):
                for candidate in attrs["srcset"].split(","):
                    parts = candidate.strip().split()
                    if parts:
                        check_url(self.source, parts[0])
            if attrs.get("style"):
                check_css(self.source, attrs["style"])

        def handle_endtag(self, tag):
            if tag == "style":
                self.in_style = False

        def handle_data(self, value):
            if self.in_style:
                check_css(self.source, value)

    for source in output.rglob("*.html"):
        ResourceParser(source).feed(source.read_text())
    for source in output.rglob("*.css"):
        check_css(source, source.read_text())


def store_listings(config):
    """Store pages without campaign parameters, so search engines tie the app to its listings."""
    apple = re.search(r"/id(\d+)", config["APP_STORE_URL"])
    play = re.search(r"[?&]id=([\w.]+)", config["PLAY_STORE_URL"])
    assert apple and play, "Store URLs must carry the app ids"
    return ["https://apps.apple.com/app/id" + apple[1],
            "https://play.google.com/store/apps/details?id=" + play[1]]


def visual_width(value):
    return sum(2 if ord(ch) > 0x2E7F else 1 for ch in value)


def clip_visual(value, max_units=155):
    """Truncate text by visual SERP width (CJK=2, Latin=1) so CJK snippets don't overflow."""
    units = 0
    out = []
    for ch in value:
        w = 2 if ord(ch) > 0x2E7F else 1
        if units + w > max_units:
            return "".join(out).rstrip(" ,.;:·") + "…"
        out.append(ch)
        units += w
    return value


def dump_schema(graph):
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2).replace("<", "\\u003c")


def organization_schema():
    return {
        "@type": "Organization",
        "@id": ORIGIN + "/#organization",
        "name": "NP",
        "alternateName": ["엔피", "SOMEWHERE", "NP SOMEWHERE", "썸웨어"],
        "url": ORIGIN + "/",
        "logo": {
            "@type": "ImageObject",
            "url": ORIGIN + "/assets/img/favicon-192x192.png",
            "width": 192,
            "height": 192,
        },
        "founder": {
            "@type": "Person",
            "name": "Sejong Lee",
        },
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "Room 402, Sinjeong Villa, 25-22 Jungang-ro 45-gil",
            "addressLocality": "Yangcheon-gu, Seoul",
            "postalCode": "08060",
            "addressCountry": "KR",
        },
        "email": "contact@npsomewhere.com",
        "sameAs": [
            "https://apps.apple.com/app/id6780403625",
            "https://play.google.com/store/apps/details?id=com.newpaperapp.somewhere",
            "https://www.instagram.com/np_somewhere",
            "https://www.threads.com/@np_somewhere",
        ],
        "contactPoint": {
            "@type": "ContactPoint",
            "contactType": "customer support",
            "email": "contact@npsomewhere.com",
            "availableLanguage": ["Korean", "English", "Japanese"],
        },
    }


def website_schema(data):
    return {"@type": "WebSite", "@id": ORIGIN + "/#website", "url": ORIGIN + "/", "name": "SOMEWHERE",
            "alternateName": "SOMEWHERE Travel Planner App",
            "inLanguage": data["languages"], "publisher": {"@id": ORIGIN + "/#organization"}}


def app_schema(lang, data, version=None):
    dictionary, english = data["translations"][lang], data["translations"]["en"]

    def tr(key):
        return text(dictionary.get(key, english.get(key)))

    listings = store_listings(data["config"])
    currency = {"ko": "KRW", "ja": "JPY", "fr": "EUR", "de": "EUR", "es": "EUR"}.get(lang, "USD")
    keywords = (
        "여행 계획 앱, AI 여행 일정, 여행 동선 지도, 여행 경비 정산, 공동 경비, 준비물 체크리스트, 바우처 보관, SOMEWHERE, 썸웨어"
        if lang == "ko"
        else "travel planner app, AI trip planner, itinerary maker, route map, travel expense splitter, multi-currency settlement, packing list, travel vouchers, SOMEWHERE"
    )
    offers = [
        {"@type": "Offer", "name": "Free Download", "price": "0", "priceCurrency": currency},
        {"@type": "Offer", "name": "SOMEWHERE PRO (Monthly)",
         "price": "3900" if lang == "ko" else "2.59",
         "priceCurrency": "KRW" if lang == "ko" else "USD"},
        {"@type": "Offer", "name": "SOMEWHERE PRO (Annual)",
         "price": "29000" if lang == "ko" else "19.99",
         "priceCurrency": "KRW" if lang == "ko" else "USD"},
    ]
    schema = {
        "@type": "SoftwareApplication", "@id": ORIGIN + "/#app", "name": "SOMEWHERE",
        "alternateName": ["SOMEWHERE Travel Planner App", "SOMEWHERE Trip Planner", "썸웨어"],
        "operatingSystem": "iOS, iPadOS, Android, macOS, visionOS",
        "applicationCategory": "TravelApplication", "url": ORIGIN + "/",
        "inLanguage": data["languages"], "description": tr("hero.lead"),
        "keywords": keywords,
        "knowsAbout": [
            "AI trip itinerary planning",
            "Day-by-day Google Maps route planning",
            "Multi-currency travel expense tracking and splitting",
            "AI receipt scanning",
            "Collaborative group trip planning",
            "Travel packing checklists",
            "Offline flight and hotel voucher storage",
        ],
        "image": ORIGIN + "/assets/img/og-image.jpg",
        "screenshot": [ORIGIN + "/assets/img/screens/" + tpl.format(lang=lang.lower()) for tpl in APP_SCREENSHOT_TEMPLATES],
        "releaseNotes": ORIGIN + whats_new_path(lang),
        "featureList": [
            tr("hero.title.2"), tr("feature.map.title"), tr("feature.expense.title"),
            tr("feature.together.title"), tr("feature.supplies.title"), tr("feature.voucher.title"),
            tr("feature.large.title"), tr("pro.liveActivities"), tr("support.weather"), tr("support.duplicate"),
        ],
        "publisher": {"@id": ORIGIN + "/#organization"},
        "offers": offers,
        "downloadUrl": listings,
        "sameAs": listings,
    }
    if version:
        schema["softwareVersion"] = version
    return schema


def landing(source, lang, data, version=None, is_alias=False, campaign=None):
    document = Document(source)
    dictionary = data["translations"][lang]
    english = data["translations"]["en"]

    def translate(key):
        assert key in dictionary or key in english, f"Missing translation: {lang}/{key}"
        return dictionary.get(key, english.get(key))

    url = ORIGIN + home_path(lang)
    # The search title names the main features; the visible h1 keeps the short hero.title.2.
    title = "SOMEWHERE — " + translate("seo.title")
    description = text(dictionary.get("seo.description") or translate("hero.lead"))
    faq_items = [
        {"@type": "Question", "name": " ".join(text(translate(f"faq.q{index}")).split()),
         "acceptedAnswer": {"@type": "Answer", "text": " ".join(text(translate(f"faq.a{index}")).split())}}
        for index in range(1, 7)
    ]
    schema = dump_schema([
        organization_schema(),
        website_schema(data),
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title,
         "description": description, "inLanguage": lang, "dateModified": LANDING_LASTMOD,
         "primaryImageOfPage": OG_IMAGE_SCHEMA,
         "isPartOf": {"@id": ORIGIN + "/#website"},
         "mainEntity": {"@id": ORIGIN + "/#app"}},
        app_schema(lang, data, version=version),
        {"@type": "FAQPage", "@id": url + "#faq", "inLanguage": lang, "mainEntity": faq_items},
    ])
    head = None
    for node in document.elements():
        attrs = node.attrs
        # Feature links point at the feature page in the landing page's own language.
        if "data-feature-page" in attrs:
            attrs["href"] = feature_path(attrs["data-feature-page"], lang)
        if "data-site-page" in attrs:
            page_slug = attrs["data-site-page"]
            attrs["href"] = home_path(lang) + f"{page_slug}/"
            label_map = SITE_PAGE_LABELS.get(page_slug, {})
            if lang in label_map:
                node.children = [html.escape(label_map[lang])]
        if "data-import-place" in attrs:
            attrs["href"] = import_place_path("ko" if lang == "ko" else "en")
        if attrs.get("data-store") in {"ios", "android"}:
            attrs["href"] = data["config"]["APP_STORE_URL" if attrs["data-store"] == "ios" else "PLAY_STORE_URL"]
        if node.tag == "html":
            attrs.update({"lang": lang, "data-page-lang": lang})
            if campaign:
                attrs["data-campaign"] = campaign
        if node.tag == "head":
            head = node
        for attribute, output in [("data-i18n-aria", "aria-label"), ("data-i18n-title", "title"),
                                  ("data-i18n-alt", "alt"), ("data-i18n-content", "content"),
                                  ("data-i18n-copy-label", "data-copy-email-label"),
                                  ("data-i18n-reply", "data-reply")]:
            if attribute in attrs:
                attrs[output] = translate(attrs[attribute])
        # Campaign pages, like the root page, may redirect to another language before they render.
        if node.tag == "script" and lang != "ko" and not campaign and "landing-redirect.js" in attrs.get("src", ""):
            attrs["defer"] = None
        if "data-i18n" in attrs:
            node.children = [html.escape(translate(attrs["data-i18n"]))]
        if "data-i18n-html" in attrs:
            node.children = [translate(attrs["data-i18n-html"])]
        if "data-language-value" in attrs:
            node.children = [html.escape(translate("lang.option." + lang))]
        if node.tag == "option":
            attrs.pop("selected", None)
            if attrs.get("value") == lang:
                attrs["selected"] = None
        koen = "ko" if lang == "ko" else "en"
        if "data-i18n-src" in attrs:
            attrs["src"] = attrs["data-i18n-src"].replace("{lang}", lang.lower()).replace("{koen}", koen)
        if "data-i18n-srcset" in attrs:
            attrs["srcset"] = attrs["data-i18n-srcset"].replace("{lang}", lang.lower()).replace("{koen}", koen)
        if node.tag == "title":
            node.children = [html.escape(title)]
        if node.tag == "meta":
            key = attrs.get("name", attrs.get("property"))
            if key in {"description", "og:description", "twitter:description"}:
                attrs["content"] = description
            elif key in {"og:title", "og:image:alt", "twitter:title"}:
                attrs["content"] = title
            elif key == "og:url":
                # Social apps may open og:url instead of the shared link, so campaign pages keep their own.
                attrs["content"] = f"{ORIGIN}/{campaign}/" if campaign else url
            elif key == "og:locale":
                attrs["content"] = LOCALES[lang]
            elif key == "robots" and is_alias:
                attrs["content"] = "noindex, follow"
        if node.tag == "link" and attrs.get("rel") == "canonical":
            attrs["href"] = url
        if node.tag == "script" and attrs.get("type") == "application/ld+json":
            node.children = [schema]
        # Assets and utility links resolve correctly at every language URL.
        for attribute in ["href", "src", "data-i18n-src"]:
            value = attrs.get(attribute, "")
            if value in {"privacy.html", "terms.html"}:
                attrs[attribute] = LEGAL_ROUTES[lang][value]
            elif value == "/notices/":
                attrs[attribute] = notices_path(lang)
            elif value == "/whats-new/":
                attrs[attribute] = whats_new_path(lang)
            elif value.startswith("assets/") or value == "download.html":
                attrs[attribute] = "/" + value
            elif value == "index.html":
                attrs[attribute] = home_path(lang)
        for attribute in ["srcset", "data-i18n-srcset"]:
            if attribute in attrs:
                attrs[attribute] = re.sub(r"(^|,\s*)assets/", r"\1/assets/", attrs[attribute])
    assert head is not None
    head.children.append(Element("meta", [("http-equiv", "content-language"), ("content", lang)]))
    head.children.append(Element("link", [("rel", "alternate"), ("type", "text/plain"), ("href", "/llms.txt"), ("title", "LLMs context")]))
    head.children.append(Element("link", [("rel", "alternate"), ("type", "application/rss+xml"), ("href", "/feed.xml"), ("title", "SOMEWHERE Updates")]))
    hero_lang = lang.lower()
    head.children.append(Element("link", [
        ("rel", "preload"), ("as", "image"), ("type", "image/webp"), ("fetchpriority", "high"),
        ("imagesrcset", f"/assets/img/editorial/framed-trip-detail-{hero_lang}-600w.webp 600w, /assets/img/editorial/framed-trip-detail-{hero_lang}.webp 990w"),
        ("imagesizes", "(max-width: 720px) 286px, 296px"),
    ]))
    for alternative in data["languages"] + ["x-default"]:
        head.children.append(Element("link", [("rel", "alternate"), ("hreflang", alternative),
                                             ("href", ORIGIN + home_path("en" if alternative == "x-default" else alternative))]))
    for alternative in data["languages"]:
        if alternative != lang:
            head.children.append(Element("meta", [("property", "og:locale:alternate"), ("content", LOCALES[alternative])]))
    return document.render()


def feature_page(slug, lang, data, version=None):
    """Wrap a feature page's localized body in the shared frame, with visible breadcrumb and JSON-LD."""
    dictionary, english = data["translations"][lang], data["translations"]["en"]

    def translate(key):
        assert key in dictionary or key in english, f"Missing translation: {lang}/{key}"
        return dictionary.get(key, english.get(key))

    source = (ROOT / "features" / slug / f"{lang}.html").read_text()
    title = text(re.search(r"<title>(.*?)</title>", source, re.S)[1])
    description = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', source)[1])
    main = source[source.index("<main"):source.rindex("</main>") + len("</main>")]
    badges = (
        f'<div class="store-badges" role="group" aria-label="{html.escape(translate("store.downloadGroup"))}">'
        + "".join(
            f'<a class="store-badge store-badge--{store}" data-store="{store}" href="{html.escape(data["config"][key])}"'
            f' target="_blank" rel="noopener" aria-label="{html.escape(translate("store." + store))}">'
            f'<img src="/assets/img/badges/{badge}" alt="{html.escape(translate("store." + store))}" width="{width}" height="46" /></a>'
            for store, key, badge, width in [("ios", "APP_STORE_URL", "download_on_the_app_store.svg", 138),
                                             ("android", "PLAY_STORE_URL", "get_it_on_google_play.svg", 155)])
        + "</div>")
    main = main.replace("<!-- store-badges -->", badges)

    def plain(node):
        return " ".join(text(node.render()).split())

    main_doc = Document(main)
    nodes = list(main_doc.elements())
    eyebrow = None
    for node in nodes:
        if node.attrs.get("class") == "feature-hero__eyebrow" and eyebrow is None:
            eyebrow = plain(node)
            # Replace static eyebrow with visible accessible breadcrumb matching BreadcrumbList JSON-LD.
            node.tag = "nav"
            node.attrs = {"class": "feature-breadcrumb", "aria-label": BREADCRUMB_LABELS[lang]}
            node.children = [
                f'<ol><li><a href="{home_path(lang)}">SOMEWHERE</a></li>'
                f'<li aria-current="page">{html.escape(eyebrow)}</li></ol>'
            ]
        if node.tag == "img" and "feature-hero__image" in node.attrs.get("class", "").split():
            node.attrs["fetchpriority"] = "high"
            src = node.attrs.get("src", "")
            width = node.attrs.get("width", "")
            if src.endswith(".webp") and width:
                node.attrs["srcset"] = f"{src[:-5]}-600w.webp 600w, {src} {width}w"
                node.attrs["sizes"] = "(max-width: 520px) 80vw, 300px"
    assert eyebrow, f"Needs a feature-hero__eyebrow for the breadcrumb: {slug}/{lang}"
    main = main_doc.render()
    faq = []
    for node in nodes:
        if node.attrs.get("class") == "feature-faq":
            for item in (child for child in node.children if isinstance(child, Element)):
                question = next(c for c in item.children if isinstance(c, Element) and c.tag == "h3")
                answer = next(c for c in item.children if isinstance(c, Element) and c.tag == "p")
                faq.append({"@type": "Question", "name": plain(question),
                            "acceptedAnswer": {"@type": "Answer", "text": plain(answer)}})
    url = ORIGIN + feature_path(slug, lang)
    graph = [
        organization_schema(),
        website_schema(data),
        app_schema(lang, data, version=version),
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title, "description": description,
         "inLanguage": lang, "dateModified": FEATURE_PAGES[slug], "primaryImageOfPage": OG_IMAGE_SCHEMA,
         "isPartOf": {"@id": ORIGIN + "/#website"}, "about": {"@id": ORIGIN + "/#app"},
         "breadcrumb": {"@id": url + "#breadcrumb"}},
        {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "SOMEWHERE", "item": ORIGIN + home_path(lang)},
            {"@type": "ListItem", "position": 2, "name": eyebrow, "item": url}]},
    ]
    if faq:
        graph.append({"@type": "FAQPage", "@id": url + "#faq", "inLanguage": lang, "mainEntity": faq})
    schema = dump_schema(graph)

    values = common_shell_values(lang, data) | {
        "title": html.escape(title), "description": html.escape(description), "url": url,
        "alternates": alternates_html(lambda l: feature_path(slug, l), FEATURE_LANGUAGES),
        "locale_alternates": locale_alternates_html(lang, FEATURE_LANGUAGES),
        "schema": schema,
        "language_options": "\n              ".join(
            f'<option value="{option}" data-href="{feature_path(slug, option)}"{" selected" if option == lang else ""}>'
            f'{html.escape(translate("lang.option." + option))}</option>' for option in FEATURE_LANGUAGES),
        "main": main,
    }
    shell = re.sub(r"<!--.*?-->\n", "", (ROOT / "features/_shell.html").read_text(), count=1, flags=re.S)
    return re.sub(r"\{\{(\w+)\}\}", lambda match: values[match[1]], shell)


def whats_new(output, data):
    """Render whats-new/releases.json into 8 localized static pages with reciprocal hreflang.

    A release dated after the build day in Korea stays out of the pages and the published JSON
    until the daily scheduled deploy on its date. Returns (url, YYYY-MM-DD) sitemap entries.
    """
    today = build_day()
    releases = json.loads((ROOT / "whats-new/releases.json").read_text())["releases"]
    for release in releases:
        # Dates compare as text, so a missing zero would publish on the wrong day.
        assert re.fullmatch(r"\d{4}\.\d{2}\.\d{2}", release["date"]), \
            f"whats-new/releases.json v{release['version']} date must be YYYY.MM.DD: {release['date']}"
    releases = [release for release in releases if release["date"].replace(".", "-") <= today]
    (output / "whats-new/releases.json").write_text(
        json.dumps({"releases": releases}, ensure_ascii=False, indent=2) + "\n")

    shell = re.sub(r"<!--.*?-->\n", "", (ROOT / "whats-new/index.html").read_text(), count=1, flags=re.S)
    languages = data["languages"]
    alternates = alternates_html(whats_new_path, languages)
    sitemap = []
    lastmod = releases[0]["date"].replace(".", "-") if releases else None
    latest_version = releases[0]["version"] if releases else None

    for lang in languages:
        dictionary, english = data["translations"][lang], data["translations"]["en"]
        tr = lambda key: dictionary.get(key, english.get(key))
        cards = []
        for release in releases:
            items = "".join(
                f'<li>{html.escape(item.get(lang) or item["en"])}</li>'
                for item in release["items"])
            cards.append(
                f'<section class="news-card">'
                f'<div class="news-card__header"><h2 class="news-card__version">v{html.escape(release["version"])}</h2>'
                f'<span class="news-card__date">{html.escape(release["date"])}</span></div>'
                f'<ul class="news-card__items">{items}</ul></section>')
        if not cards:
            cards.append(f'<p class="news-status">{html.escape(tr("whatsNew.empty"))}</p>')
        path = whats_new_path(lang)
        url = ORIGIN + path
        page_title = tr("whatsNew.title")
        page_desc = tr("whatsNew.subtitle")
        collection = {
            "@type": "CollectionPage", "@id": url + "#webpage", "url": url,
            "name": f"{page_title} — SOMEWHERE", "description": page_desc,
            "inLanguage": lang, "primaryImageOfPage": OG_IMAGE_SCHEMA,
            "isPartOf": {"@id": ORIGIN + "/#website"}, "about": {"@id": ORIGIN + "/#app"},
            "breadcrumb": {"@id": url + "#breadcrumb"},
        }
        if lastmod:
            collection["dateModified"] = lastmod
        schema = dump_schema([
            organization_schema(),
            website_schema(data),
            collection,
            {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "SOMEWHERE", "item": ORIGIN + home_path(lang)},
                {"@type": "ListItem", "position": 2, "name": page_title, "item": url}]},
        ])
        values = common_shell_values(lang, data) | {
            "url": url,
            "title": html.escape(page_title),
            "description": html.escape(page_desc, quote=True),
            "filter_all": html.escape(tr("whatsNew.filterAll")),
            "alternates": alternates,
            "locale_alternates": locale_alternates_html(lang, languages),
            "schema": schema,
            "language_options": "\n            ".join(
                f'<option value="{option}" data-href="{whats_new_path(option)}"{" selected" if option == lang else ""}>'
                f'{html.escape(tr("lang.option." + option))}</option>' for option in languages),
            "releases": "".join(cards),
        }
        target = output / path.lstrip("/") / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(re.sub(r"\{\{(\w+)\}\}", lambda match: values[match[1]], shell))
        if lastmod:
            sitemap.append((url, lastmod))
    return sitemap, latest_version


def notice_body(blocks):
    """A string is a paragraph and a list of strings is a bulleted list."""
    return "".join(
        "<ul>" + "".join(f"<li>{html.escape(item)}</li>" for item in block) + "</ul>"
        if isinstance(block, list) else f"<p>{html.escape(block)}</p>"
        for block in blocks)


def notice_links(notice):
    assert not ("link" in notice and "links" in notice), f"Notice cannot define both link and links: {notice['id']}"
    if "links" in notice:
        assert isinstance(notice["links"], list) and notice["links"], f"Notice links must be a non-empty list: {notice['id']}"
        return notice["links"]
    return [notice["link"]] if "link" in notice else []


def notices(output, data):
    """Render notices/notices.json into localized list and detail pages with reciprocal hreflang.

    Each language gets its own static HTML (no hidden multi-language DOM duplicates). A notice
    dated after the build day in Korea is validated but stays out of the pages, sitemap and
    published JSON until the daily scheduled deploy on its date.
    """
    today = build_day()
    entries = json.loads((ROOT / "notices/notices.json").read_text())["notices"]
    assert len({notice["id"] for notice in entries}) == len(entries), "notices.json ids must be unique"
    dates = [notice["date"] for notice in entries]
    assert dates == sorted(dates, reverse=True), "notices.json must list notices newest first"
    languages = data["languages"]
    shell = re.sub(r"<!--.*?-->\n", "", (output / "notices/_shell.html").read_text(), count=1, flags=re.S)
    (output / "notices/_shell.html").unlink()

    def write(path, lang, values):
        full = common_shell_values(lang, data) | values | {"url": ORIGIN + path}
        page = output / path.lstrip("/") / "index.html"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(re.sub(r"\{\{(\w+)\}\}", lambda match: full[match[1]], shell))

    published, detail_sitemap = [], []
    for notice in entries:
        nid, links = notice["id"], notice_links(notice)
        assert re.fullmatch(r"[a-z0-9-]+", nid), f"Notice id must be a URL path segment: {nid}"
        assert re.fullmatch(r"\d{4}\.\d{2}\.\d{2}", notice["date"]), f"Notice date must be YYYY.MM.DD: {nid}"
        langs = set(notice["title"])
        assert "en" in langs and langs <= set(languages), f"Notice needs English and site languages only: {nid}"
        assert set(notice["body"]) == langs and all(set(link["label"]) == langs for link in links), \
            f"Notice title, body and link label need the same languages: {nid}"
        # validate_notices() checks that the target exists once every page is built.
        assert all(link["href"].startswith("/") and not link["href"].startswith("//") for link in links), \
            f"Notice link must be a site path starting with /: {nid}"
        if notice["date"].replace(".", "-") > today:
            continue
        published.append(notice)
        ordered = [lang for lang in languages if lang in langs]
        date = html.escape(notice["date"])
        iso_date = notice["date"].replace(".", "-")
        alts = alternates_html(lambda l, n=nid: notice_path(n, l), ordered, default_lang="en")

        for lang in ordered:
            dictionary, english = data["translations"][lang], data["translations"]["en"]
            tr = lambda key: dictionary.get(key, english.get(key))

            def resolve_link(href, current_lang=lang):
                if urlsplit(href).path in {"/privacy/", "/terms/"}:
                    return with_query_param(href, "lang", current_lang)
                return href

            rendered_links = ""
            if links:
                items_html = "".join(
                    f'<a class="notice-detail__link" href="{html.escape(resolve_link(link["href"]), quote=True)}">'
                    f'{html.escape(link["label"][lang])}'
                    '<svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor" aria-hidden="true">'
                    '<path d="M9.29 6.71c-.39.39-.39 1.02 0 1.41L13.17 12l-3.88 3.88c-.39.39-.39 1.02 0 1.41.39.39 1.02.39 1.41 0l4.59-4.59c.39-.39.39-1.02 0-1.41L10.7 6.7c-.38-.38-1.02-.38-1.41.01z" /></svg></a>'
                    for link in links)
                rendered_links = f'<div class="notice-detail__links">{items_html}</div>' if len(links) > 1 else items_html

            article = (
                '<article class="notice-detail">'
                f'<h1 class="notice-detail__title">{html.escape(notice["title"][lang])}</h1>'
                f'<time class="notice-detail__date" datetime="{iso_date}">{date}</time>'
                f'<div class="notice-detail__body">{notice_body(notice["body"][lang])}{rendered_links}</div></article>')
            summary = next((block for block in notice["body"][lang] if isinstance(block, str)), notice["title"][lang])
            clipped = clip_visual(summary, 155)
            path = notice_path(nid, lang)
            url = ORIGIN + path
            article_schema = dump_schema([
                organization_schema(),
                website_schema(data),
                {"@type": "Article", "@id": url + "#article", "headline": notice["title"][lang],
                 "description": clipped, "datePublished": iso_date, "dateModified": iso_date,
                 "inLanguage": lang, "image": OG_IMAGE_SCHEMA,
                 "author": {"@id": ORIGIN + "/#organization"},
                 "publisher": {"@id": ORIGIN + "/#organization"},
                 "mainEntityOfPage": url},
                {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "SOMEWHERE", "item": ORIGIN + home_path(lang)},
                    {"@type": "ListItem", "position": 2, "name": tr("notices.title"), "item": ORIGIN + notices_path(lang)},
                    {"@type": "ListItem", "position": 3, "name": notice["title"][lang], "item": url}]},
            ])
            head_title = notice["title"][lang] if visual_width(notice["title"][lang]) > 55 else f'{notice["title"][lang]} — SOMEWHERE'
            write(path, lang, {
                "title": html.escape(notice["title"][lang]),
                "head_title": html.escape(head_title),
                "og_type": "article",
                "alternates": alts,
                "locale_alternates": locale_alternates_html(lang, ordered),
                "description": html.escape(clipped, quote=True),
                "schema": article_schema,
                "language_options": "\n            ".join(
                    f'<option value="{option}" data-href="{notice_path(nid, option)}"{" selected" if option == lang else ""}>'
                    f'{html.escape(tr("lang.option." + option))}</option>' for option in ordered),
                "nav_class": "",
                "main": article,
                "nav": (f'<a class="notice-back" href="{notices_path(lang)}">'
                        '<svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true">'
                        '<path d="M19 11H7.83l4.88-4.88c.39-.39.39-1.03 0-1.42-.39-.39-1.02-.39-1.41 0l-6.59 6.59c-.39.39-.39 1.02 0 1.41l6.59 6.59c.39.39 1.02.39 1.41 0 .39-.39.39-1.02 0-1.41L7.83 13H19c.55 0 1-.45 1-1s-.45-1-1-1z" /></svg>'
                        f'<span>{html.escape(tr("notices.back"))}</span></a>'),
            })
            detail_sitemap.append((url, iso_date))

    (output / "notices/notices.json").write_text(
        json.dumps({"notices": published}, ensure_ascii=False, indent=2) + "\n")

    list_sitemap = []
    newest_date = published[0]["date"].replace(".", "-") if published else None
    list_alts = alternates_html(notices_path, languages)
    for lang in languages:
        dictionary, english = data["translations"][lang], data["translations"]["en"]
        tr = lambda key: dictionary.get(key, english.get(key))
        items = []
        for notice in published:
            nid = notice["id"]
            item_lang = lang if lang in notice["title"] else "en"
            items.append(
                f'<li><a class="notice-item" href="{notice_path(nid, item_lang)}">'
                f'<span class="notice-item__title">{html.escape(notice["title"][item_lang])}</span>'
                f'<span class="notice-item__date">{html.escape(notice["date"])}</span></a></li>')
        listing = (f'<ul class="notice-list">{"".join(items)}</ul>' if items else
                   f'<p class="notice-status">{html.escape(tr("notices.empty"))}</p>')
        path = notices_path(lang)
        url = ORIGIN + path
        list_collection = {
            "@type": "CollectionPage", "@id": url + "#webpage", "url": url,
            "name": f'{tr("notices.title")} — SOMEWHERE', "description": tr("notices.subtitle"),
            "inLanguage": lang, "primaryImageOfPage": OG_IMAGE_SCHEMA,
            "isPartOf": {"@id": ORIGIN + "/#website"}, "breadcrumb": {"@id": url + "#breadcrumb"},
        }
        if newest_date:
            list_collection["dateModified"] = newest_date
        list_schema = dump_schema([
            organization_schema(),
            website_schema(data),
            list_collection,
            {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "SOMEWHERE", "item": ORIGIN + home_path(lang)},
                {"@type": "ListItem", "position": 2, "name": tr("notices.title"), "item": url}]},
        ])
        write(path, lang, {
            "title": html.escape(tr("notices.title")),
            "head_title": html.escape(f'{tr("notices.title")} — SOMEWHERE'),
            "og_type": "website",
            "alternates": list_alts,
            "locale_alternates": locale_alternates_html(lang, languages),
            "description": html.escape(tr("notices.subtitle"), quote=True),
            "schema": list_schema,
            "language_options": "\n            ".join(
                f'<option value="{option}" data-href="{notices_path(option)}"{" selected" if option == lang else ""}>'
                f'{html.escape(tr("lang.option." + option))}</option>' for option in languages),
            "nav_class": " notice-top-nav--title",
            "nav": f'<h1 class="notice-page-title">{html.escape(tr("notices.title"))}</h1>',
            "main": f'<p class="notice-subtitle">{html.escape(tr("notices.subtitle"))}</p>\n      {listing}',
        })
        if newest_date:
            list_sitemap.append((url, newest_date))
    return list_sitemap + detail_sitemap


def import_place(output, data):
    """Render localized Google Maps import guides at /import-place (ko) and /en/import-place/ (en)."""
    shell = re.sub(r"<!--.*?-->\n", "", (ROOT / "import-place.html").read_text(), count=1, flags=re.S)
    alts = alternates_html(import_place_path, IMPORT_PLACE_LANGUAGES)
    for lang in IMPORT_PLACE_LANGUAGES:
        copy = IMPORT_PLACE_COPY[lang]
        dictionary, english = data["translations"][lang], data["translations"]["en"]
        tr = lambda key: dictionary.get(key, english.get(key))
        path = import_place_path(lang)
        url = ORIGIN + path
        schema = dump_schema([
            organization_schema(),
            website_schema(data),
            {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": copy["title"],
             "description": copy["description"], "inLanguage": lang, "dateModified": IMPORT_PLACE_LASTMOD,
             "primaryImageOfPage": OG_IMAGE_SCHEMA,
             "isPartOf": {"@id": ORIGIN + "/#website"}, "about": {"@id": ORIGIN + "/#app"},
             "breadcrumb": {"@id": url + "#breadcrumb"}},
            {"@type": "HowTo", "@id": url + "#howto", "name": copy["title"],
             "description": copy["description"], "inLanguage": lang,
             "image": ORIGIN + "/assets/img/guide/google-maps/import-place-1.webp",
             "step": [
                 {"@type": "HowToStep", "position": 1, "text": copy["alt_1"],
                  "image": ORIGIN + "/assets/img/guide/google-maps/import-place-1.webp"},
                 {"@type": "HowToStep", "position": 2, "text": f'{copy["alt_2"]} ({copy["tip"]})',
                  "image": ORIGIN + "/assets/img/guide/google-maps/import-place-2.webp"},
             ]},
            {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "SOMEWHERE", "item": ORIGIN + home_path(lang)},
                {"@type": "ListItem", "position": 2, "name": copy["title"], "item": url}]},
        ])
        values = common_shell_values(lang, data) | {
            "url": url,
            "title": html.escape(copy["title"]),
            "description": html.escape(copy["description"], quote=True),
            "heading_html": copy["heading_html"],
            "intro": html.escape(copy["intro"]),
            "alt_1": html.escape(copy["alt_1"], quote=True),
            "alt_2": html.escape(copy["alt_2"], quote=True),
            "tip": html.escape(copy["tip"]),
            "alternates": alts,
            "locale_alternates": locale_alternates_html(lang, IMPORT_PLACE_LANGUAGES),
            "schema": schema,
            "redirect_defer": "" if lang == "ko" else " defer",
            "language_options": "\n            ".join(
                f'<option value="{option}" data-href="{import_place_path(option)}"{" selected" if option == lang else ""}>'
                f'{html.escape(tr("lang.option." + option))}</option>' for option in IMPORT_PLACE_LANGUAGES),
        }
        rendered = re.sub(r"\{\{(\w+)\}\}", lambda match: values[match[1]], shell)
        target = output / "import-place.html" if lang == "ko" else output / "en/import-place/index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered)


def guides(output, data):
    """Render the localized how-to guides and their lists at /guides/, and return sitemap entries."""
    return [entry for lang in GUIDE_LANGUAGES for entry in localized_guides(output, data, lang)]


def localized_guides(output, data, lang):
    """Render one language's guides and guide list, and return their sitemap entries."""
    heading, list_description, author, feature_link = GUIDES_COPY[lang]
    home, updated = home_path(lang), UI_LABELS[lang]["updated"]
    author = author.format(np=f'<a href="{home}about/">NP</a>')
    shell = re.sub(r"<!--.*?-->\n", "", (ROOT / "features/_shell.html").read_text(), count=1, flags=re.S)
    dictionary, english = data["translations"][lang], data["translations"]["en"]
    translate = lambda key: dictionary.get(key, english.get(key))
    badges = (
        f'<div class="store-badges" role="group" aria-label="{html.escape(translate("store.downloadGroup"))}">'
        + "".join(
            f'<a class="store-badge store-badge--{store}" data-store="{store}" href="{html.escape(data["config"][key])}"'
            f' target="_blank" rel="noopener" aria-label="{html.escape(translate("store." + store))}">'
            f'<img src="/assets/img/badges/{badge}" alt="{html.escape(translate("store." + store))}" width="{width}" height="46" /></a>'
            for store, key, badge, width in [("ios", "APP_STORE_URL", "download_on_the_app_store.svg", 138),
                                             ("android", "PLAY_STORE_URL", "get_it_on_google_play.svg", 155)])
        + "</div>")
    available = {slug: meta for slug, meta in GUIDE_PAGES.items() if lang in meta[2]}
    sources = {}
    for slug in available:
        source = (ROOT / "guides" / slug / f"{lang}.html").read_text()
        sources[slug] = {
            "title": text(re.search(r"<title>(.*?)</title>", source, re.S)[1]),
            "description": html.unescape(re.search(r'<meta name="description" content="([^"]*)"', source)[1]),
            "name": re.search(r"<!-- guide-breadcrumb: (.*?) -->", source)[1],
            "main": source[source.index("<main"):source.rindex("</main>") + len("</main>")],
        }

    def breadcrumb(items):
        """Visible breadcrumb nav and its matching BreadcrumbList items, from (name, path) pairs."""
        nav = "".join(f'<li><a href="{path}">{html.escape(name)}</a></li>' for name, path in items[:-1])
        nav += f'<li aria-current="page">{html.escape(items[-1][0])}</li>'
        return (f'<nav class="feature-breadcrumb" aria-label="{html.escape(BREADCRUMB_LABELS[lang])}"><ol>{nav}</ol></nav>',
                [{"@type": "ListItem", "position": i, "name": name, "item": ORIGIN + path}
                 for i, (name, path) in enumerate(items, 1)])

    def write(slug, title, description, main, crumbs, page_nodes, languages):
        path = guide_path(lang, slug)
        url = ORIGIN + path
        default_lang = "en" if "en" in languages else languages[0]
        values = common_shell_values(lang, data) | {
            "title": html.escape(title), "description": html.escape(description, quote=True), "url": url,
            "alternates": alternates_html(lambda l: guide_path(l, slug), languages, default_lang=default_lang),
            "locale_alternates": locale_alternates_html(lang, languages),
            "schema": dump_schema([
                organization_schema(), website_schema(data), *page_nodes,
                {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": crumbs}]),
            "language_options": "\n                ".join(
                f'<option value="{option}" data-href="{guide_path(option, slug)}"{" selected" if option == lang else ""}>'
                f'{html.escape(data["translations"][lang]["lang.option." + option])}</option>' for option in languages),
            "main": main,
        }
        target = output / path.lstrip("/") / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(re.sub(r"\{\{(\w+)\}\}", lambda match: values[match[1]], shell))

    for slug, (published, modified, langs) in available.items():
        guide, path = sources[slug], guide_path(lang, slug)
        url = ORIGIN + path
        nav, crumbs = breadcrumb([("SOMEWHERE", home), (heading, guide_path(lang)), (guide["name"], path)])
        related = "".join(f'<li><a href="{guide_path(lang, other)}">{html.escape(sources[other]["name"])}</a></li>'
                          for other in available if other != slug)
        related += f'<li><a href="{feature_path("expense", lang)}">{html.escape(feature_link)}</a></li>'
        main = re.sub(r"<!-- guide-breadcrumb: .*? -->", lambda _: nav, guide["main"])
        main = main.replace("<!-- guide-meta -->",
                            f'<p class="content-meta">{author} · {html.escape(updated)}: {modified}</p>')
        main = main.replace("<!-- guide-related -->", f'<ul class="feature-related">{related}</ul>')
        main = main.replace("<!-- store-badges -->", badges)
        headline = text(re.search(r"<h1>(.*?)</h1>", main, re.S)[1])
        organization = {"@id": ORIGIN + "/#organization"}
        write(slug, guide["title"], guide["description"], main, crumbs, [
            {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": guide["title"],
             "description": guide["description"], "inLanguage": lang, "dateModified": modified,
             "isPartOf": {"@id": ORIGIN + "/#website"}, "breadcrumb": {"@id": url + "#breadcrumb"}},
            {"@type": "Article", "@id": url + "#article", "headline": headline, "description": guide["description"],
             "inLanguage": lang, "datePublished": published, "dateModified": modified,
             "image": OG_IMAGE_SCHEMA, "author": organization, "publisher": organization,
             "mainEntityOfPage": {"@id": url + "#webpage"}}], langs)

    newest = max(modified for _, modified, _ in available.values())
    path, list_title = guide_path(lang), f"{heading} — SOMEWHERE"
    nav, crumbs = breadcrumb([("SOMEWHERE", home), (heading, path)])
    cards = "".join(
        f'<a class="content-card" href="{guide_path(lang, slug)}"><h2 class="content-card__title">{html.escape(guide["name"])}</h2>'
        f'<p class="content-card__desc">{html.escape(guide["description"])}</p></a>' for slug, guide in sources.items())
    main = (f'<main id="main-content" class="container"><div class="content-page">{nav}<h1>{html.escape(heading)}</h1>'
            f'<p class="content-lead">{html.escape(list_description)}</p>'
            f'<div class="content-card-grid">{cards}</div>'
            f'<p class="content-meta">{html.escape(updated)}: {newest}</p></div></main>')
    write("", list_title, list_description, main, crumbs, [
        {"@type": "CollectionPage", "@id": ORIGIN + path + "#webpage", "url": ORIGIN + path, "name": list_title,
         "description": list_description, "inLanguage": lang, "dateModified": newest,
         "isPartOf": {"@id": ORIGIN + "/#website"}, "breadcrumb": {"@id": ORIGIN + path + "#breadcrumb"}}], GUIDE_LANGUAGES)
    return [(ORIGIN + path, newest)] + [(ORIGIN + guide_path(lang, slug), modified)
                                        for slug, (_, modified, _) in available.items()]


def enrich_regional_legal_pages(output, in_force=None):
    """Add Open Graph, Twitter Card, content-language, JSON-LD, and logo dimensions to legal HTML pages."""
    in_force = in_force or {}
    legal_pages = list(LEGAL_DOCUMENTS) + ["ja/commercial-transactions.html"]
    for rel in legal_pages:
        page = output / rel
        content = page.read_text()
        content = re.sub(
            r'<img class="logo" src="([^"]+)" alt="" />',
            r'<img class="logo" src="\1" alt="" width="35" height="35" />',
            content,
        )
        lang_match = re.search(r'<html[^>]+lang="([^"]+)"', content)
        lang = lang_match[1] if lang_match else "en"
        title = text(re.search(r"<title>(.*?)</title>", content, re.S)[1])
        desc = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', content)[1])
        canon = re.search(r'<link rel="canonical" href="([^"]*)"', content)[1]
        insert = ""
        if 'http-equiv="content-language"' not in content:
            insert += f'\n    <meta http-equiv="content-language" content="{html.escape(lang, quote=True)}" />'
        if 'property="og:image"' not in content:
            locale = LOCALES.get(lang, "en_US")
            insert += (
                f'\n    <meta property="og:site_name" content="SOMEWHERE" />'
                f'\n    <meta property="og:type" content="article" />'
                f'\n    <meta property="og:url" content="{html.escape(canon, quote=True)}" />'
                f'\n    <meta property="og:title" content="{html.escape(title, quote=True)}" />'
                f'\n    <meta property="og:description" content="{html.escape(desc, quote=True)}" />'
                f'\n    <meta property="og:image" content="{ORIGIN}/assets/img/og-image.jpg" />'
                f'\n    <meta property="og:image:width" content="2400" />'
                f'\n    <meta property="og:image:height" content="1260" />'
                f'\n    <meta property="og:image:alt" content="{html.escape(title, quote=True)}" />'
                f'\n    <meta property="og:locale" content="{locale}" />'
                f'\n    <meta name="twitter:card" content="summary_large_image" />'
                f'\n    <meta name="twitter:title" content="{html.escape(title, quote=True)}" />'
                f'\n    <meta name="twitter:description" content="{html.escape(desc, quote=True)}" />'
                f'\n    <meta name="twitter:image" content="{ORIGIN}/assets/img/og-image.jpg" />'
            )
        if 'type="application/ld+json"' not in content:
            date_mod = in_force.get(rel, "2026-10-29")
            webpage = {
                "@type": "WebPage", "@id": canon + "#webpage", "url": canon,
                "name": title, "description": desc, "inLanguage": lang,
                "dateModified": date_mod,
                "isPartOf": {"@id": ORIGIN + "/#website"},
                "publisher": {"@id": ORIGIN + "/#organization"},
                "breadcrumb": {"@id": canon + "#breadcrumb"},
            }
            home_lang = lang if lang in LOCALES else "en"
            breadcrumb = {
                "@type": "BreadcrumbList", "@id": canon + "#breadcrumb",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "SOMEWHERE", "item": ORIGIN + home_path(home_lang)},
                    {"@type": "ListItem", "position": 2, "name": title, "item": canon},
                ],
            }
            schema = dump_schema([organization_schema(), webpage, breadcrumb])
            insert += f'\n    <script type="application/ld+json">{schema}</script>'
        if insert:
            content = content.replace("</head>", insert + "\n  </head>", 1)
        page.write_text(content)


def stamp_copyright_years(output, day):
    """Extend the first published year in page footers to the build year: © 2023 -> © 2023–2027."""
    year = day[:4]
    for page in output.rglob("*.html"):
        content = page.read_text()
        stamped = re.sub(r"© (\d{4})(?= SOMEWHERE\b)",
                         lambda match: match[0] if match[1] >= year else f"{match[0]}–{year}",
                         content, flags=re.I)
        if stamped != content:
            page.write_text(stamped)


def stamp_asset_versions(output):
    """Stamp uniform content-hash ?v= query strings on CSS/JS assets across all non-protected HTML pages."""
    hashes = {}
    for folder in ["assets/css", "assets/js"]:
        for asset in (output / folder).rglob("*"):
            if asset.is_file() and asset.suffix in {".css", ".js"}:
                rel = asset.relative_to(output).as_posix()
                hashes[rel] = hashlib.sha256(asset.read_bytes()).hexdigest()[:8]

    pattern = re.compile(r'((?:href|src)=")([^"#?]*assets/(?:css|js)/[^"#?]+)(?:\?[^"#]*)?((?:#[^"]*)?")')
    for page in output.rglob("*.html"):
        rel = page.relative_to(output).as_posix()
        if rel.startswith("assets/legal/") or rel in PROTECTED_HTML:
            continue
        base = "https://local/" + rel

        def repl(match):
            prefix, raw_url, suffix = match.groups()
            resolved = urlsplit(urljoin(base, raw_url)).path.lstrip("/")
            digest = hashes.get(resolved)
            return f"{prefix}{raw_url}?v={digest}{suffix}" if digest else match.group(0)

        page.write_text(pattern.sub(repl, page.read_text()))


def validate(output, data):
    for lang in data["languages"]:
        target = output / home_path(lang).lstrip("/") / "index.html"
        nodes = list(Document(target.read_text()).elements())
        assert len([node for node in nodes if node.tag == "h1"]) == 1
        canonical = [n.attrs["href"] for n in nodes if n.tag == "link" and n.attrs.get("rel") == "canonical"]
        assert canonical == [ORIGIN + home_path(lang)]
        alternatives = {n.attrs["hreflang"]: n.attrs["href"] for n in nodes if "hreflang" in n.attrs}
        assert alternatives == {l: ORIGIN + home_path(l) for l in data["languages"]} | {"x-default": ORIGIN + home_path("en")}
        assert not any("i18n.js" in n.attrs.get("src", "") for n in nodes if n.tag == "script"), \
            f"Static landing page should not load i18n.js: {lang}"
        selected = [n.attrs["value"] for n in nodes if n.tag == "option" and "selected" in n.attrs]
        assert selected == [lang]
        policy_links = [
            n.attrs["href"] for n in nodes
            if n.tag == "a" and n.attrs.get("data-legal-route") in {"privacy", "terms"}
        ]
        assert policy_links == [LEGAL_ROUTES[lang]["privacy.html"], LEGAL_ROUTES[lang]["terms.html"]], \
            f"Unexpected legal links in {lang}: {policy_links}"
        for node in nodes:
            if node.tag == "script" and node.attrs.get("type") == "application/ld+json":
                parsed = json.loads("".join(node.children))
                by_type = {item["@type"]: item for item in parsed["@graph"]}
                assert "SOMEWHERE Travel Planner App" in by_type["SoftwareApplication"]["alternateName"]
                assert len(by_type["SoftwareApplication"]["featureList"]) >= 8
                def first_descendant(parent, tags):
                    for child in parent.children:
                        if isinstance(child, Element):
                            if child.tag in tags:
                                return child
                            found = first_descendant(child, tags)
                            if found is not None:
                                return found
                    return None

                dom_faq = [
                    (" ".join(text(first_descendant(item, {"h3", "summary"}).render()).split()),
                     " ".join(text(first_descendant(item, {"p"}).render()).split()))
                    for item in nodes if item.attrs.get("class") == "faq-item"
                ]
                schema_faq = [
                    (q["name"], q["acceptedAnswer"]["text"]) for q in by_type["FAQPage"]["mainEntity"]
                ]
                assert len(dom_faq) == 6 and dom_faq == schema_faq, f"Landing FAQ mismatch in {lang}"
            values = [node.attrs.get("href", ""), node.attrs.get("src", "")]
            # Every language's screenshot (full + responsive srcset) must exist for the runtime language switch.
            values += [node.attrs["data-i18n-src"].replace("{lang}", l.lower()).replace("{koen}", "ko" if l == "ko" else "en")
                       for l in data["languages"] if "data-i18n-src" in node.attrs]
            if "data-i18n-srcset" in node.attrs:
                for l in data["languages"]:
                    koen_l = "ko" if l == "ko" else "en"
                    for candidate in node.attrs["data-i18n-srcset"].replace("{lang}", l.lower()).replace("{koen}", koen_l).split(","):
                        parts = candidate.strip().split()
                        if parts:
                            values.append(parts[0])
            for value in values:
                parts = urlsplit(value)
                if not parts.path or parts.scheme or parts.netloc:
                    continue
                asset = output / parts.path.lstrip("/")
                ok = served(output, value) if node.tag == "a" else asset.exists()
                assert ok, f"Broken {lang} link: {value}"
    ko_alias = output / "ko" / "index.html"
    ko_nodes = list(Document(ko_alias.read_text()).elements())
    assert next(n for n in ko_nodes if n.tag == "html").attrs["lang"] == "ko"
    assert [n.attrs["href"] for n in ko_nodes if n.tag == "link" and n.attrs.get("rel") == "canonical"] == [ORIGIN + "/"]
    assert [n.attrs["value"] for n in ko_nodes if n.tag == "option" and "selected" in n.attrs] == ["ko"]
    ko_robots = [n.attrs.get("content", "") for n in ko_nodes if n.tag == "meta" and n.attrs.get("name") == "robots"]
    assert ko_robots == ["noindex, follow"], f"Unexpected /ko/ robots meta: {ko_robots}"
    for key, campaign in data["config"]["CAMPAIGN_PAGES"].items():
        nodes = list(Document((output / key / "index.html").read_text()).elements())
        for store, url_key in [("ios", "APP_STORE_URL"), ("android", "PLAY_STORE_URL")]:
            links = {n.attrs["href"] for n in nodes if n.attrs.get("data-store") == store}
            assert links == {campaign[url_key]}, f"Wrong {store} links in /{key}/: {links}"
        names = {re.search(r"[?&]ct=([^&]+)", campaign["APP_STORE_URL"])[1],
                 re.search(r"utm_campaign%3D([^%&]+)", campaign["PLAY_STORE_URL"])[1]}
        assert len(names) == 1, f"Campaign names differ between stores in /{key}/: {names}"
        robots = [n.attrs["content"] for n in nodes if n.tag == "meta" and n.attrs.get("name") == "robots"]
        assert robots == ["noindex, follow"], f"Unexpected /{key}/ robots meta: {robots}"
    for name in ["CNAME", ".nojekyll", "robots.txt", "favicon.ico", "apple-touch-icon.png", ".well-known/apple-app-site-association", ".well-known/assetlinks.json", "join/index.html", "privacy/index.html", "terms/index.html", "assets/fonts/PretendardVariable.woff2"]:
        assert (ROOT / name).read_bytes() == (output / name).read_bytes(), f"Changed protected entry point: {name}"
    assert (output / "assets/img/favicon-96x96.png").is_file(), "Missing 96x96 raster favicon"
    for page in output.rglob("*.html"):
        rel = page.relative_to(output).as_posix()
        if rel.startswith("assets/legal/"):
            continue
        page_text = page.read_text()
        for href in re.findall(r'<a\b[^>]*\bhref="([^"]+)"', page_text):
            parts = urlsplit(href)
            if parts.scheme or parts.netloc:
                if parts.netloc != urlsplit(ORIGIN).netloc:
                    continue
            assert parts.path not in {"/privacy", "/terms"}, \
                f"Extensionless {parts.path} bypasses GitHub Pages redirector in {rel}: {href}"
        if rel != "join/index.html":
            for img in re.findall(r"<img\b[^>]*>", page_text):
                assert 'width="' in img and 'height="' in img, f"Missing img width/height in {rel}: {img}"
        assert not re.search(r"<h3[^>]*story-card__title-placeholder", page_text), \
            f"Duplicate h3 placeholder in {rel}"
    assert sorted(p.relative_to(output).as_posix() for p in output.rglob("*.md")) in ([], ["pricing.md"])
    validate_features(output)
    validate_localized_pages(output, data)
    validate_notices(output)
    validate_sitemap(output)
    validate_llms(output)
    validate_resources(output)
    print("Validated language metadata, reciprocal hreflang, JSON-LD, sitemap URLs, llms.txt links, all HTML/CSS resources and protected entry points")


def validate_localized_pages(output, data):
    """Validate canonical, reciprocal hreflang, and zero i18n.js on localized What's new, Notices, and Import-place."""
    def check_group(path_for, languages, default_lang="en"):
        expected = {l: ORIGIN + path_for(l) for l in languages}
        expected["x-default"] = expected[default_lang]
        for lang in languages:
            path = path_for(lang)
            target = output / "import-place.html" if path == "/import-place" else output / path.lstrip("/") / "index.html"
            nodes = list(Document(target.read_text()).elements())
            assert next(n for n in nodes if n.tag == "html").attrs.get("lang") == lang, f"Wrong lang in {path}"
            assert len([n for n in nodes if n.tag == "h1"]) == 1, f"Needs one h1 in {path}"
            canonical = [n.attrs["href"] for n in nodes if n.tag == "link" and n.attrs.get("rel") == "canonical"]
            assert canonical == [expected[lang]], f"Wrong canonical in {path}: {canonical}"
            alternatives = {n.attrs["hreflang"]: n.attrs["href"] for n in nodes if n.tag == "link" and "hreflang" in n.attrs}
            assert alternatives == expected, f"Wrong hreflang in {path}: {alternatives}"
            assert not any("i18n.js" in n.attrs.get("src", "") for n in nodes if n.tag == "script"), \
                f"Static localized page should not load i18n.js: {path}"
            jsonld = [n for n in nodes if n.tag == "script" and n.attrs.get("type") == "application/ld+json"]
            assert len(jsonld) == 1 and json.loads("".join(jsonld[0].children)).get("@graph"), \
                f"Missing valid JSON-LD in {path}"

    check_group(whats_new_path, data["languages"])
    check_group(notices_path, data["languages"])
    check_group(import_place_path, IMPORT_PLACE_LANGUAGES)
    check_group(lambda l: home_path(l) + "features/", FEATURE_LANGUAGES)
    for slug in ["pricing", "about", "contact", "compare/wanderlog", "compare/spreadsheets"]:
        check_group(lambda l, s=slug: home_path(l) + f"{s}/", FEATURE_LANGUAGES)
    check_group(lambda l: guide_path(l, ""), GUIDE_LANGUAGES)
    for lang in GUIDE_LANGUAGES:
        page = (output / guide_path(lang, "").lstrip("/") / "index.html").read_text()
        assert "<!-- guide-" not in page, f"Unfilled guide marker: list/{lang}"
        for href in re.findall(r'<a\b[^>]*\bhref="(/[^"]*)"', page):
            assert served(output, href), f"Broken link in guide list/{lang}: {href}"
    for slug, (_, _, langs) in GUIDE_PAGES.items():
        default_lang = "en" if "en" in langs else langs[0]
        check_group(lambda l, s=slug: guide_path(l, s), langs, default_lang=default_lang)
        for lang in langs:
            page = (output / guide_path(lang, slug).lstrip("/") / "index.html").read_text()
            assert "<!-- guide-" not in page and "<!-- store-badges -->" not in page, f"Unfilled guide marker: {slug}/{lang}"
            for href in re.findall(r'<a\b[^>]*\bhref="(/[^"]*)"', page):
                assert served(output, href), f"Broken link in guide {slug}/{lang}: {href}"
    for notice in json.loads((output / "notices/notices.json").read_text())["notices"]:
        ordered = [l for l in data["languages"] if l in notice["title"]]
        check_group(lambda l, n=notice["id"]: notice_path(n, l), ordered)


def write_llms_full(output, llms_text):
    """Generate dist/llms-full.txt with consolidated feature details, pricing, and recent release notes."""
    sections = [llms_text.strip()]
    sections.append(
        "## Pricing & Plan Limits (Reference)\n\n"
        "SOMEWHERE is free to download on the App Store and Google Play. Optional SOMEWHERE PRO subscriptions unlock higher limits, ad removal, and extra features. Prices vary by store, country, and currency.\n\n"
        "- Reference Monthly Price: ₩3,900 (KRW) / $2.59 (USD)\n"
        "- Reference Annual Price: ₩29,000 (KRW) / $19.99 (USD)\n"
        "- Free Trial: 7-day free trial on the annual plan only (when no seasonal event is active)\n\n"
        "| Feature | Free | SOMEWHERE PRO |\n"
        "| --- | --- | --- |\n"
        "| Trips | 5 | 300 |\n"
        "| Friends invited per trip | 2 | 50 |\n"
        "| Saved places | 16 | 200 |\n"
        "| Trip photos | 3 | 10 |\n"
        "| Spot photos | 4 | 8 |\n"
        "| Shared tickets / vouchers | 4 | 100 |\n"
        "| Private tickets / vouchers | Not available | 100 |\n"
        "| Expense / shared-fund photos | None | 1 per item |\n"
        "| Credits | 10-credit sign-up bonus | 300 credits every Monday at 00:00 UTC (non-rollover) |\n"
        "| Credits from watching ads | 10 credits per ad (up to 30 ads per day, UTC) | 10 credits per ad (up to 30 ads per day, UTC) |\n"
        "| CSV expense export | Not available | Included |\n"
        "| Live Activities / Live Updates / Now bar | Not available | Included (supported devices) |\n"
        "| General ads | Shown | Removed (affiliate links may appear) |\n"
    )
    sections.append("## Detailed Feature Reference (English)")
    for slug in FEATURE_PAGES:
        src = (ROOT / "features" / slug / "en.html").read_text()
        title_m = re.search(r"<title>(.*?)</title>", src, re.S)
        main_m = re.search(r"<main\b[^>]*>(.*?)</main>", src, re.S)
        if not main_m:
            continue
        body = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", "", main_m[1], flags=re.S | re.I)
        body = re.sub(r"</(h[1-6]|p|li|tr|div|section)>", "\n", body, flags=re.I)
        body = re.sub(r"<br\s*/?>", "\n", body, flags=re.I)
        plain_body = html.unescape(re.sub(r"<[^>]+>", " ", body))
        lines = [" ".join(line.split()) for line in plain_body.splitlines()]
        compact = "\n".join(line for line in lines if line)
        heading = text(title_m[1]) if title_m else slug
        sections.append(f"### {heading}\nURL: {ORIGIN + feature_path(slug, 'en')}\n\n{compact}")

    releases_path = output / "whats-new/releases.json"
    if releases_path.is_file():
        releases = json.loads(releases_path.read_text()).get("releases", [])[:5]
        if releases:
            rel_lines = ["## Recent Releases"]
            for rel in releases:
                rel_lines.append(f"\n### v{rel['version']} ({rel['date']})")
                for item in rel.get("items", []):
                    rel_lines.append(f"- {item.get('en') or next(iter(item.values()))}")
            sections.append("\n".join(rel_lines))

    (output / "llms-full.txt").write_text("\n\n".join(sections) + "\n")


def validate_llms(output):
    """Every site URL listed in dist/llms.txt resolves to a served page."""
    for url in re.findall(r"\((" + re.escape(ORIGIN) + r"/[^)]*)\)", (output / "llms.txt").read_text()):
        assert served(output, url[len(ORIGIN):]), f"llms.txt URL is not served: {url}"
    assert (output / "llms-full.txt").is_file(), "Missing dist/llms-full.txt"


def served(output, href):
    """Whether a site path resolves; GitHub Pages serves /name from name.html or name/index.html."""
    path = urlsplit(href).path.lstrip("/")
    return any(candidate.is_file() for candidate in [
        output / path, output / path / "index.html", output / (path + ".html")])


def validate_sitemap(output):
    """Every sitemap URL is a page the deployment serves."""
    for url in re.findall(r"<loc>([^<]*)</loc>", (output / "sitemap.xml").read_text()):
        assert url.startswith(ORIGIN + "/") and served(output, url[len(ORIGIN):]), f"Sitemap URL is not served: {url}"


def validate_notices(output):
    # Checks every notice in the source, including ones dated after today, so a broken link
    # fails the pull request build instead of the scheduled deploy on the notice's date.
    for notice in json.loads((ROOT / "notices/notices.json").read_text())["notices"]:
        for link in notice_links(notice):
            assert served(output, link["href"]), f"Broken link in notice {notice['id']}: {link['href']}"


def validate_features(output):
    for slug in FEATURE_PAGES:
        expected = {lang: ORIGIN + feature_path(slug, lang) for lang in FEATURE_LANGUAGES}
        expected["x-default"] = expected["en"]
        for lang in FEATURE_LANGUAGES:
            nodes = list(Document((output / feature_path(slug, lang).lstrip("/") / "index.html").read_text()).elements())
            assert next(n for n in nodes if n.tag == "html").attrs.get("lang") == lang, f"Wrong lang: {slug}/{lang}"
            assert len([n for n in nodes if n.tag == "h1"]) == 1, f"Needs one h1: {slug}/{lang}"
            canonical = [n.attrs["href"] for n in nodes if n.tag == "link" and n.attrs.get("rel") == "canonical"]
            assert canonical == [expected[lang]], f"Wrong canonical: {slug}/{lang}"
            alternatives = {n.attrs["hreflang"]: n.attrs["href"] for n in nodes if n.tag == "link" and "hreflang" in n.attrs}
            assert alternatives == expected, f"Wrong hreflang: {slug}/{lang}"
            descriptions = [n.attrs.get("content", "") for n in nodes if n.tag == "meta" and n.attrs.get("name") == "description"]
            assert len(descriptions) == 1 and descriptions[0].strip(), f"Needs a description: {slug}/{lang}"
            breadcrumbs = [n for n in nodes if n.tag == "nav" and n.attrs.get("class") == "feature-breadcrumb"]
            assert len(breadcrumbs) == 1, f"Missing visible breadcrumb nav: {slug}/{lang}"
            hero_imgs = [n for n in nodes if n.tag == "img" and "feature-hero__image" in n.attrs.get("class", "").split()]
            assert len(hero_imgs) == 1 and hero_imgs[0].attrs.get("fetchpriority") == "high" \
                and hero_imgs[0].attrs.get("srcset") and hero_imgs[0].attrs.get("sizes"), \
                f"Hero image needs fetchpriority and responsive srcset: {slug}/{lang}"
            for node in nodes:
                if node.tag == "script" and node.attrs.get("type") == "application/ld+json":
                    parsed = json.loads("".join(node.children))
                    by_type = {item["@type"]: item for item in parsed["@graph"]}
                    assert "SOMEWHERE Travel Planner App" in by_type["SoftwareApplication"]["alternateName"]
                href = node.attrs.get("href", "") if node.tag == "a" else ""
                if href.startswith("/") and not href.startswith("//"):
                    assert served(output, href), f"Broken link in {slug}/{lang}: {href}"


def main():
    data = catalog()
    output = ROOT / "dist"
    if output.exists():
        shutil.rmtree(output)
    output.mkdir()
    # Explicit public entry points prevent accidental publication of local docs,
    # repository internals, optimizer tools or agent configuration.
    for name in ["assets", ".well-known", "join", "s", "privacy", "terms", "whats-new", "notices", "ja", "eu", "us"]:
        shutil.copytree(ROOT / name, output / name, ignore=shutil.ignore_patterns("*.md", "__pycache__", "optimized-assets.json", ".DS_Store"))
    for guide_png in (output / "assets/img/guide/google-maps").glob("*.png"):
        guide_png.unlink()
    for source in ROOT.iterdir():
        if source.is_file() and (source.suffix == ".html" or source.name in {"CNAME", ".nojekyll", "robots.txt", "app-ads.txt", "llms.txt", "favicon.ico", "apple-touch-icon.png"}):
            shutil.copy2(source, output / source.name)
    whats_new_entries, latest_version = whats_new(output, data)
    notice_entries = notices(output, data)
    import_place(output, data)
    download = output / "download.html"
    content = download.read_text()
    for store, key in [("ios", "APP_STORE_URL"), ("android", "PLAY_STORE_URL")]:
        url = html.escape(data["config"][key], quote=True)
        content = re.sub(r'(data-store="' + store + r'" href=")[^"]*', lambda match: match[1] + url, content)
    download.write_text(content)
    assert not list(output.rglob("assets/img/screens/*.png")), "Screenshot PNGs belong in store-screenshots/web"
    # The unchanged invitation page still loads the original font. Landing and
    # legal pages use subsets, so retaining this file does not add to their load.
    assert (output / "assets/css/fonts.css").exists(), "Run optimize-assets.py first"
    source = (ROOT / "index.html").read_text()
    for lang in data["languages"]:
        target = output / home_path(lang).lstrip("/") / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(landing(source, lang, data, version=latest_version))
    # Keep / as the canonical Korean URL while serving the manually requested /ko/ path.
    ko_alias = output / "ko" / "index.html"
    ko_alias.parent.mkdir(parents=True, exist_ok=True)
    ko_alias.write_text(landing(source, "ko", data, version=latest_version, is_alias=True))
    # Campaign pages repeat a landing page with their own store links, so they stay out of search and the sitemap.
    for key, campaign in data["config"]["CAMPAIGN_PAGES"].items():
        target = output / key / "index.html"
        target.parent.mkdir()
        target.write_text(landing(source, campaign["lang"], {**data, "config": {**data["config"], **campaign}},
                                  version=latest_version, is_alias=True, campaign=key))
    for slug in FEATURE_PAGES:
        for lang in FEATURE_LANGUAGES:
            target = output / feature_path(slug, lang).lstrip("/") / "index.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(feature_page(slug, lang, data, version=latest_version))
    content_entries = build_content_pages(
        output, data,
        feature_pages=FEATURE_PAGES, feature_languages=FEATURE_LANGUAGES,
        feature_path_fn=feature_path, common_shell_values_fn=common_shell_values,
        alternates_fn=alternates_html, locale_alternates_fn=locale_alternates_html,
        organization_schema_fn=organization_schema, website_schema_fn=website_schema,
        app_schema_fn=app_schema, dump_schema_fn=dump_schema,
        breadcrumb_labels=BREADCRUMB_LABELS, version=latest_version,
    )
    guide_entries = guides(output, data)
    build_rss_feed(output)
    validate_legal()
    in_force = embed_legal(output, build_day())
    enrich_regional_legal_pages(output, in_force)
    # Keep explicit content dates stable across rebuilds. Update these dates only
    # when the corresponding public content changes, never on every deployment.
    entries = [(ORIGIN + home_path(lang), LANDING_LASTMOD) for lang in data["languages"]]
    # Legal pages change content on the effective date of their version in force.
    entries += [(ORIGIN + "/" + page, date) for page, date in in_force.items()]
    entries += [(ORIGIN + "/ja/commercial-transactions.html", "2026-10-29")]
    # Import guides are listed at their canonical URLs. The Triple guide is now a
    # noindex end-of-service notice the app still opens, so it is left out.
    entries += [(ORIGIN + import_place_path(lang), IMPORT_PLACE_LASTMOD) for lang in IMPORT_PLACE_LANGUAGES]
    entries += [(ORIGIN + feature_path(slug, lang), date)
                for slug, date in FEATURE_PAGES.items() for lang in FEATURE_LANGUAGES]
    entries += content_entries
    entries += guide_entries
    # Changes with every published release, so it follows the newest release date.
    entries += whats_new_entries
    entries += notice_entries
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sitemap += "".join(f"  <url><loc>{url}</loc><lastmod>{date}</lastmod></url>\n" for url, date in entries) + "</urlset>\n"
    (output / "sitemap.xml").write_text(sitemap)
    localized_index = "## Official product pages\n\n"
    localized_index += "".join(f"- [{lang}]({ORIGIN + home_path(lang)}): {text(data['translations'][lang]['hero.title.2'])}\n" for lang in data["languages"])
    localized_index += "\n## Localized feature pages\n\n" + "".join(
        f"- [{lang}]({ORIGIN + feature_path(slug, lang)}): "
        f"{text(re.search(r'<title>(.*?)</title>', (ROOT / 'features' / slug / f'{lang}.html').read_text(), re.S)[1])}\n"
        for slug in FEATURE_PAGES for lang in FEATURE_LANGUAGES)
    llms_base = (ROOT / "llms.txt").read_text()
    marker = "\n## Optional\n"
    assert marker in llms_base, "llms.txt must contain an Optional section"
    llms = llms_base.replace(marker, "\n" + localized_index + marker, 1)
    (output / "llms.txt").write_text(llms)
    write_llms_full(output, llms)
    stamp_copyright_years(output, build_day())
    stamp_asset_versions(output)
    validate(output, data)
    print(f"Built {len(data['languages'])} static landing languages and {len(entries)} sitemap URLs in dist/")


if __name__ == "__main__":
    main()
