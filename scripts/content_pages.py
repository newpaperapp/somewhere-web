"""Structured hub, trust, pricing, and RSS builders for SOMEWHERE static site."""
import html
import json
import re
from datetime import datetime, timezone
from email.utils import format_datetime

from site_common import ORIGIN, ROOT, home_path
from content_i18n import (
    ABOUT_COPY,
    ALL_LANGS,
    COMPARE_SHEETS_COPY,
    COMPARE_WANDERLOG_COPY,
    CONTACT_COPY,
    PRICING_COPY,
    UI_LABELS,
)

CONTENT_LASTMOD = "2026-12-22"

FEATURE_HUB_COPY = {
    "ko": ("기능 전체 보기 — SOMEWHERE", "AI 여행 일정, 동선 지도, 경비 정산, 공동 편집, 준비물, 바우처·티켓까지 SOMEWHERE의 핵심 기능을 한눈에 살펴보세요", "기능 전체 보기", "SOMEWHERE 여행 계획 앱이 제공하는 여섯 가지 핵심 기능을 소개해요. 일정 생성부터 여행 당일 동선과 정산까지 한곳에서 관리해 보세요."),
    "en": ("All Features — SOMEWHERE Travel Planner App", "Explore AI itineraries, day-by-day route maps, 50-currency expense splitting, real-time collaboration, packing lists, and offline vouchers in SOMEWHERE.", "All Features", "Explore the six core workflows inside the SOMEWHERE travel planner app, from AI itinerary drafts to on-trip route maps and group expense settlement."),
    "ja": ("機能一覧 — SOMEWHERE", "AI旅行プラン作成、ルートマップ、割り勘精算、共同編集、持ち物リスト、バウチャー管理までSOMEWHEREの主な機能をまとめて紹介します", "機能一覧", "SOMEWHERE旅行計画アプリに備わっている6つの主要機能をご紹介します。出発前の計画から旅先の精算まで1つのアプリで完結します。"),
    "zh-CN": ("全部功能 — SOMEWHERE 旅行规划应用", "一站了解 SOMEWHERE 的 AI 行程生成、路线地图、AA 分账、多人协作、行李清单与离线票券功能", "全部功能", "浏览 SOMEWHERE 旅行规划应用的六大核心功能，从行前规划到旅途记账与结算都在一处完成。"),
    "zh-TW": ("全部功能 — SOMEWHERE 旅遊規劃 App", "一次掌握 SOMEWHERE 的 AI 行程規劃、路線地圖、分帳結算、多人協作、行李清單與離線票券功能", "全部功能", "瀏覽 SOMEWHERE 旅遊規劃 App 的六大核心功能，從行前排行程到旅途記帳結算都能在同一個 App 完成。"),
    "fr": ("Toutes les fonctionnalités — SOMEWHERE", "Découvrez les itinéraires IA, la carte des trajets, le partage des frais, la collaboration, les bagages et les billets hors ligne dans SOMEWHERE.", "Toutes les fonctionnalités", "Parcourez les six fonctionnalités principales de l’application SOMEWHERE, de la création d’itinéraire au partage des dépenses de groupe."),
    "de": ("Alle Funktionen — SOMEWHERE", "Entdecke KI-Reisepläne, Routenkarte, Ausgabenaufteilung, gemeinsames Planen, Packlisten und Offline-Tickets in SOMEWHERE.", "Alle Funktionen", "Sieh dir die sechs Kernfunktionen der SOMEWHERE-Reiseplaner-App an – von der KI-Planung bis zur gemeinsamen Abrechnung."),
    "es": ("Todas las funciones — SOMEWHERE", "Descubre itinerarios con IA, mapas de ruta, división de gastos, planificación en grupo, listas de equipaje y billetes sin conexión en SOMEWHERE.", "Todas las funciones", "Explora las seis funciones principales de la app SOMEWHERE, desde la creación del itinerario hasta el reparto de gastos del grupo."),
}

SITE_PAGE_LABELS = {
    "features": {l: UI_LABELS[l]["all_features"] for l in ALL_LANGS},
    "pricing": {l: UI_LABELS[l]["pricing"] for l in ALL_LANGS},
    "about": {l: UI_LABELS[l]["about"] for l in ALL_LANGS},
    "contact": {l: UI_LABELS[l]["contact"] for l in ALL_LANGS},
}

PRICING_MD = """# SOMEWHERE Pricing & Plan Limits

> SOMEWHERE is free to download on iOS, iPadOS, Android, macOS, and visionOS. Optional **SOMEWHERE PRO** subscriptions unlock higher limits, ad removal, and extra features.

## Reference Subscription Prices

- **Monthly**: ₩3,900 (KRW) / $2.59 (USD)
- **Annual**: ₩29,000 (KRW) / $19.99 (USD)
- **Free trial**: 7-day free trial (when no seasonal event is active)

Prices may vary by app store (Apple App Store / Google Play), country, currency, and local taxes. Check the in-app subscription screen before confirming a purchase.

## Free vs SOMEWHERE PRO Comparison

| Feature | Free | SOMEWHERE PRO |
| --- | --- | --- |
| Trips | 5 | 300 |
| Friends invited per trip | 2 | 50 |
| Saved places | 16 | 200 |
| Trip photos | 3 | 10 |
| Spot photos | 4 | 8 |
| Shared tickets & vouchers | 4 | 100 |
| Private tickets & vouchers | Not available | 100 |
| Expense & shared-fund photos | None | 1 per item |
| AI credits | 10 sign-up bonus + 10 per rewarded ad (up to 30/day UTC) | 300 every Monday at 00:00 UTC (non-rollover) |
| CSV expense export | Not available | Included |
| Live Activities / Live Updates / Now bar | Not available | Included (supported devices) |
| General ads | Shown (banner / rewarded) | Removed (affiliate links may appear) |

## AI Credit Usage

- Create a trip itinerary with AI: 5 credits
- AI itinerary edit/chat reply: 2 credits
- Fill with AI (single receipt or voucher photo): 3 credits
- Add multiple expenses with AI (up to 10 photos): 3 credits for the first recognized photo, 2 credits for each additional recognized photo (unrecognized or failed photos are not charged)

## Official Links

- Download (App Store): https://apps.apple.com/app/id6780403625
- Download (Google Play): https://play.google.com/store/apps/details?id=com.newpaperapp.somewhere
- Pricing page (EN): https://npsomewhere.com/en/pricing/
- Pricing page (KO): https://npsomewhere.com/pricing/
- Support: contact@npsomewhere.com
- Last updated: 2026-12-22
"""


def _breadcrumb_nav(home_href, label, current):
    return (
        f'<nav class="feature-breadcrumb" aria-label="{html.escape(label)}">'
        f'<ol><li><a href="{home_href}">SOMEWHERE</a></li>'
        f'<li aria-current="page">{html.escape(current)}</li></ol></nav>'
    )


def _pricing_table_html(lang):
    if lang == "ko":
        rows = [
            ("여행 개수", "5개", "300개"),
            ("여행당 초대 가능한 친구", "2명", "50명"),
            ("저장 장소", "16곳", "200곳"),
            ("여행 대표 사진", "3장", "10장"),
            ("장소별 사진", "4장", "8장"),
            ("공유 티켓·바우처", "4개", "100개"),
            ("비공개 티켓·바우처", "미지원 (PRO 전용)", "100개"),
            ("지출·공동 경비 영수증 사진", "미지원", "항목당 1장"),
            ("AI 크레딧", "가입 보너스 10 + 보상형 광고 회당 10 (UTC 일 최대 30회)", "매주 월요일 00:00 UTC 300 지급 (이월 없음)"),
            ("지출 CSV 내보내기", "미지원 (PRO 전용)", "지원"),
            ("실시간 현황 (Live Activities / Now bar)", "미지원 (PRO 전용)", "지원 (지원 기기)"),
            ("일반 광고", "배너·보상형 광고 표시", "제거 (제휴 링크는 표시될 수 있음)"),
        ]
        headers = ("항목", "무료", "SOMEWHERE PRO")
    else:
        rows = [
            ("Trips", "5", "300"),
            ("Friends invited per trip", "2", "50"),
            ("Saved places", "16", "200"),
            ("Trip photos", "3", "10"),
            ("Spot photos", "4", "8"),
            ("Shared tickets & vouchers", "4", "100"),
            ("Private tickets & vouchers", "Not available (PRO only)", "100"),
            ("Expense & shared-fund photos", "None", "1 per item"),
            ("AI credits", "10 sign-up bonus + 10 per rewarded ad (up to 30/day UTC)", "300 every Monday at 00:00 UTC (non-rollover)"),
            ("CSV expense export", "Not available (PRO only)", "Included"),
            ("Live Activities / Live Updates / Now bar", "Not available (PRO only)", "Included (supported devices)"),
            ("General ads", "Shown (banner / rewarded)", "Removed (affiliate links may appear)"),
        ]
        headers = ("Feature", "Free", "SOMEWHERE PRO")
    head = "".join(f"<th>{html.escape(h)}</th>" for h in headers)
    body = "".join(
        f"<tr><td>{html.escape(a)}</td><td>{html.escape(b)}</td><td>{html.escape(c)}</td></tr>"
        for a, b, c in rows
    )
    return f'<div class="content-table-wrap"><table class="content-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def _build_features_hub_body(lang, feature_pages, feature_path_fn, breadcrumb_label):
    _, _, heading, lead = FEATURE_HUB_COPY[lang]
    cards = []
    for slug in feature_pages:
        src = (ROOT / "features" / slug / f"{lang}.html").read_text()
        title = re.search(r"<title>(.*?)</title>", src, re.S)
        desc = re.search(r'<meta name="description" content="([^"]*)"', src)
        t_text = html.unescape(re.sub(r"\s*[—–|·]\s*SOMEWHERE.*$", "", title[1]).strip()) if title else slug
        d_text = html.unescape(desc[1]) if desc else ""
        cards.append(
            f'<a class="content-card" href="{feature_path_fn(slug, lang)}">'
            f'<h2 class="content-card__title">{html.escape(t_text)}</h2>'
            f'<p class="content-card__desc">{html.escape(d_text)}</p></a>'
        )
    u = UI_LABELS[lang]
    hp = home_path(lang)
    extra_links = (
        f'<div class="content-inline-links">'
        f'<a href="{hp}pricing/">{html.escape(u["pricing"])} →</a>'
        f'<a href="{hp}compare/wanderlog/">{html.escape(u["wanderlog_link"])} →</a>'
        f'<a href="{hp}compare/spreadsheets/">{html.escape(u["sheets_link"])} →</a>'
        f'<a href="{hp}about/">{html.escape(u["about"])} →</a>'
        f'<a href="{hp}contact/">{html.escape(u["contact"])} →</a>'
        f'</div>'
    )
    return (
        f'<main id="main-content" class="container"><div class="content-page">'
        f'{_breadcrumb_nav(home_path(lang), breadcrumb_label, heading)}'
        f'<h1>{html.escape(heading)}</h1>'
        f'<p class="content-lead">{html.escape(lead)}</p>'
        f'<div class="content-card-grid">{"".join(cards)}</div>'
        f'{extra_links}'
        f'<p class="content-meta">Last updated: {CONTENT_LASTMOD}</p>'
        f'</div></main>'
    )


def _build_pricing_body(lang, breadcrumb_label):
    if lang in PRICING_COPY:
        c = PRICING_COPY[lang]
        u = UI_LABELS[lang]
        hp = home_path(lang)
        credits_html = "".join(f"<li>{html.escape(item)}</li>" for item in c["credits"])
        return (
            f'<main id="main-content" class="container"><div class="content-page">'
            f'{_breadcrumb_nav(hp, breadcrumb_label, c["heading"])}'
            f'<h1>{html.escape(c["heading"])}</h1>'
            f'<p class="content-lead">{html.escape(c["lead"])}</p>'
            f'<div class="content-summary"><strong>{html.escape(c["summary_label"])}</strong>'
            f'<p>{c["summary_html"]}</p></div>'
            f'<h2>{html.escape(c["table_heading"])}</h2>'
            + _compare_table(c["headers"], c["rows"])
            + f'<h2>{html.escape(c["credit_heading"])}</h2><ul>{credits_html}</ul>'
            f'<p class="content-note">{c["note_html"]}</p>'
            f'<div class="content-inline-links"><a href="{hp}features/">{html.escape(u["all_features"])} →</a><a href="{hp}about/">{html.escape(u["about"])} →</a><a href="{hp}contact/">{html.escape(u["contact"])} →</a></div>'
            f'<p class="content-meta">{html.escape(u["updated"])}: {CONTENT_LASTMOD}</p>'
            f'</div></main>'
        )
    if lang == "ko":
        heading = "요금 및 SOMEWHERE PRO"
        return (
            f'<main id="main-content" class="container"><div class="content-page">'
            f'{_breadcrumb_nav(home_path(lang), breadcrumb_label, heading)}'
            f'<h1>{html.escape(heading)}</h1>'
            f'<p class="content-lead">SOMEWHERE는 App Store와 Google Play에서 무료로 내려받을 수 있어요. 더 넉넉한 한도와 추가 기능이 필요할 때 SOMEWHERE PRO를 선택해 구독할 수 있어요.</p>'
            f'<div class="content-summary"><strong>핵심 요약</strong>'
            f'<p>기준 요금은 <strong>월 ₩3,900 ($2.59)</strong>, <strong>연 ₩29,000 ($19.99)</strong>예요. 별도 시즌 이벤트가 없을 때는 7일 무료 체험을 제공해요. 실제 결제 금액은 스토어·국가·통화·세금에 따라 달라질 수 있어요.</p></div>'
            f'<h2>무료 vs SOMEWHERE PRO 비교</h2>'
            f'{_pricing_table_html("ko")}'
            f'<h2>AI 크레딧 사용 기준</h2>'
            f'<ul>'
            f'<li>AI 여행 일정 생성: 5 크레딧</li>'
            f'<li>AI 일정 대화형 수정 응답: 2 크레딧</li>'
            f'<li>사진 1장으로 티켓·지출 채우기 (AI로 채우기): 3 크레딧</li>'
            f'<li>영수증 여러 장(최대 10장)으로 지출 한 번에 추가: 첫 인식 사진 3 크레딧, 추가 인식 사진당 2 크레딧 (인식 실패·미인식 사진은 차감되지 않아요)</li>'
            f'</ul>'
            f'<p class="content-note">실제 구독 가격과 갱신·취소 조건은 결제 전 앱 내 구독 화면에서 다시 확인해 주세요. 에이전트·LLM용 마크다운 요약은 <a href="/pricing.md">/pricing.md</a>에서 확인할 수 있어요.</p>'
            f'<div class="content-inline-links"><a href="/features/">기능 전체 보기 →</a><a href="/about/">SOMEWHERE 소개 →</a><a href="/contact/">문의하기 →</a></div>'
            f'<p class="content-meta">최종 업데이트: {CONTENT_LASTMOD}</p>'
            f'</div></main>'
        )
    heading = "Pricing & SOMEWHERE PRO"
    return (
        f'<main id="main-content" class="container"><div class="content-page">'
        f'{_breadcrumb_nav(home_path(lang), breadcrumb_label, heading)}'
        f'<h1>{html.escape(heading)}</h1>'
        f'<p class="content-lead">SOMEWHERE is free to download on the App Store and Google Play. Upgrade to SOMEWHERE PRO whenever you need higher limits, ad removal, and extra trip tools.</p>'
        f'<div class="content-summary"><strong>Quick answer</strong>'
        f'<p>Reference pricing for SOMEWHERE PRO is <strong>$2.59/month (₩3,900)</strong> or <strong>$19.99/year (₩29,000)</strong>, with a 7-day free trial when no seasonal promotion is running. Actual prices vary by store, country, currency, and local taxes.</p></div>'
        f'<h2>Free vs SOMEWHERE PRO</h2>'
        f'{_pricing_table_html("en")}'
        f'<h2>AI Credit Usage</h2>'
        f'<ul>'
        f'<li>Create a trip itinerary with AI: 5 credits</li>'
        f'<li>AI itinerary edit/chat reply: 2 credits</li>'
        f'<li>Fill with AI (single receipt or voucher photo): 3 credits</li>'
        f'<li>Add multiple expenses with AI (up to 10 photos): 3 credits for the first recognized photo and 2 credits for each additional recognized photo (unrecognized or failed photos are not charged)</li>'
        f'</ul>'
        f'<p class="content-note">Always verify the final price, billing period, and renewal terms in the in-app subscription screen before purchasing. A machine-readable Markdown version is available at <a href="/pricing.md">/pricing.md</a>.</p>'
        f'<div class="content-inline-links"><a href="/en/features/">All features →</a><a href="/en/about/">About SOMEWHERE →</a><a href="/en/contact/">Contact →</a></div>'
        f'<p class="content-meta">Last updated: {CONTENT_LASTMOD}</p>'
        f'</div></main>'
    )


def _build_about_body(lang, breadcrumb_label):
    if lang in ABOUT_COPY:
        c = ABOUT_COPY[lang]
        u = UI_LABELS[lang]
        hp = home_path(lang)
        principles_html = "".join(f"<li>{html.escape(p)}</li>" for p in c["principles"])
        company_rows = "".join(f"<tr><th>{html.escape(k)}</th><td>{html.escape(v)}</td></tr>" for k, v in c["company_rows"])
        company_rows += f'<tr><th>{html.escape(u["email_label"])}</th><td><a href="mailto:contact@npsomewhere.com">contact@npsomewhere.com</a></td></tr>'
        return (
            f'<main id="main-content" class="container"><div class="content-page">'
            f'{_breadcrumb_nav(hp, breadcrumb_label, c["heading"])}'
            f'<h1>{html.escape(c["heading"])}</h1>'
            f'<p class="content-lead">{html.escape(c["lead"])}</p>'
            f'<div class="content-summary"><strong>{html.escape(c["summary_label"])}</strong>'
            f'<p>{c["summary_html"]}</p></div>'
            f'<h2>{html.escape(c["principles_heading"])}</h2><ul>{principles_html}</ul>'
            f'<h2>{html.escape(c["privacy_heading"])}</h2><p>{html.escape(c["privacy_text"])}</p>'
            f'<div class="content-inline-links">'
            f'<a href="/us/privacy.html">{html.escape(u["privacy_us"])}</a>'
            f'<a href="/eu/privacy.html">{html.escape(u["privacy_eu"])}</a>'
            f'<a href="/eu/terms.html">{html.escape(u["terms_eu"])}</a>'
            f'<a href="/ja/privacy.html">{html.escape(u["privacy_ja"])}</a>'
            f'<a href="/privacy.html">{html.escape(u["privacy_kr"])}</a>'
            f'</div>'
            f'<h2>{html.escape(c["company_heading"])}</h2>'
            f'<div class="content-table-wrap"><table class="content-table"><tbody>{company_rows}</tbody></table></div>'
            f'<div class="content-inline-links"><a href="{hp}features/">{html.escape(u["all_features"])} →</a><a href="{hp}pricing/">{html.escape(u["pricing"])} →</a><a href="{hp}contact/">{html.escape(u["contact"])} →</a></div>'
            f'<p class="content-meta">{html.escape(u["updated"])}: {CONTENT_LASTMOD}</p>'
            f'</div></main>'
        )
    if lang == "ko":
        heading = "SOMEWHERE 소개"
        return (
            f'<main id="main-content" class="container"><div class="content-page">'
            f'{_breadcrumb_nav(home_path(lang), breadcrumb_label, heading)}'
            f'<h1>{html.escape(heading)}</h1>'
            f'<p class="content-lead">SOMEWHERE는 NP(엔피)가 만드는 여행 계획 앱이에요. 흩어지기 쉬운 일정, 지도 동선, 경비 정산, 준비물, 바우처·티켓을 한곳에 모아 여행 준비의 번거로움을 줄여줘요.</p>'
            f'<div class="content-summary"><strong>한눈에 보기</strong>'
            f'<p>SOMEWHERE는 항공·숙소 예약 대행 사이트가 아니라, 실제 여행 일정을 함께 계획하고 기록하는 모바일·태블릿 앱이에요. iOS, iPadOS, Android, macOS, visionOS에서 8개 언어로 사용할 수 있어요.</p></div>'
            f'<h2>우리가 만드는 경험</h2>'
            f'<ul>'
            f'<li>AI로 여행 일정 초안을 만들고 대화하듯 자연스럽게 다듬을 수 있어요.</li>'
            f'<li>날짜별 장소를 구글 지도에 번호와 동선으로 연결해 이동 흐름을 한눈에 보여줘요.</li>'
            f'<li>50개 통화 지출 기록, 영수증 여러 장 AI 자동 입력, 개인 지출 분리, 정산 요약까지 한 흐름으로 처리해요.</li>'
            f'<li>iPhone과 Android를 쓰는 친구끼리도 24시간 링크나 QR 코드로 함께 여행을 편집할 수 있어요.</li>'
            f'</ul>'
            f'<h2>AI와 개인정보 보호 원칙</h2>'
            f'<p>여행 계획, 티켓, 영수증 등 사용자가 입력한 정보의 처리 목적과 보관 기준은 지역별 개인정보처리방침에 투명하게 안내하고 있어요.</p>'
            f'<div class="content-inline-links">'
            f'<a href="/privacy.html">대한민국 개인정보처리방침</a>'
            f'<a href="/terms.html">대한민국 이용약관</a>'
            f'<a href="/eu/privacy.html">EU Privacy Policy</a>'
            f'<a href="/eu/terms.html">EU Terms of Service</a>'
            f'</div>'
            f'<h2>사업자 정보</h2>'
            f'<div class="content-table-wrap"><table class="content-table"><tbody>'
            f'<tr><th>상호</th><td>엔피 (NP)</td></tr>'
            f'<tr><th>대표자</th><td>이세종 (Sejong Lee)</td></tr>'
            f'<tr><th>사업자등록번호</th><td>545-01-04035</td></tr>'
            f'<tr><th>통신판매업 신고번호</th><td>제 2026-서울양천-0818 호</td></tr>'
            f'<tr><th>주소</th><td>서울특별시 양천구 중앙로45길 25-22, 402호 (신정동, 신정빌라)</td></tr>'
            f'<tr><th>이메일</th><td><a href="mailto:contact@npsomewhere.com">contact@npsomewhere.com</a></td></tr>'
            f'</tbody></table></div>'
            f'<div class="content-inline-links"><a href="/features/">기능 전체 보기 →</a><a href="/pricing/">요금 및 PRO →</a><a href="/contact/">문의하기 →</a></div>'
            f'<p class="content-meta">최종 업데이트: {CONTENT_LASTMOD}</p>'
            f'</div></main>'
        )
    heading = "About SOMEWHERE"
    return (
        f'<main id="main-content" class="container"><div class="content-page">'
        f'{_breadcrumb_nav(home_path(lang), breadcrumb_label, heading)}'
        f'<h1>{html.escape(heading)}</h1>'
        f'<p class="content-lead">SOMEWHERE is a travel planner app built by NP in Seoul, Republic of Korea. It brings AI itineraries, day-by-day route maps, multi-currency expense splitting, packing lists, and offline vouchers into a single calm workflow.</p>'
        f'<div class="content-summary"><strong>What SOMEWHERE is (and is not)</strong>'
        f'<p>SOMEWHERE is a trip planning app for iOS, iPadOS, Android, macOS, and visionOS available in 8 languages. It is not a travel agency or a flight and hotel booking platform.</p></div>'
        f'<h2>Core Product Principles</h2>'
        f'<ul>'
        f'<li>Draft a day-by-day itinerary with AI and refine stops naturally through chat.</li>'
        f'<li>See every stop numbered and connected on Google Maps, including imported Google Maps places and public lists.</li>'
        f'<li>Track shared and private expenses in 50 currencies, scan up to 10 receipts at once with AI, and settle balances clearly.</li>'
        f'<li>Collaborate across iPhone, iPad, and Android with per-member itinerary and expense permissions.</li>'
        f'</ul>'
        f'<h2>Privacy &amp; Transparency</h2>'
        f'<p>How your trips, tickets, receipts, and account data are processed and retained is documented transparently in our regional privacy policies.</p>'
        f'<div class="content-inline-links">'
        f'<a href="/us/privacy.html">U.S. Privacy Notice</a>'
        f'<a href="/eu/privacy.html">EU Privacy Policy</a>'
        f'<a href="/eu/terms.html">EU Terms of Service</a>'
        f'<a href="/ja/privacy.html">Japan Privacy Policy</a>'
        f'<a href="/privacy.html">Korea Privacy Policy</a>'
        f'</div>'
        f'<h2>Company Information</h2>'
        f'<div class="content-table-wrap"><table class="content-table"><tbody>'
        f'<tr><th>Company</th><td>NP (NP SOMEWHERE)</td></tr>'
        f'<tr><th>Representative</th><td>Sejong Lee</td></tr>'
        f'<tr><th>Business Registration</th><td>545-01-04035</td></tr>'
        f'<tr><th>Mail-order Registration</th><td>2026-Seoul Yangcheon-0818</td></tr>'
        f'<tr><th>Address</th><td>Room 402, Sinjeong Villa, 25-22 Jungang-ro 45-gil, Yangcheon-gu, Seoul 08060, Republic of Korea</td></tr>'
        f'<tr><th>Email</th><td><a href="mailto:contact@npsomewhere.com">contact@npsomewhere.com</a></td></tr>'
        f'</tbody></table></div>'
        f'<div class="content-inline-links"><a href="/en/features/">All features →</a><a href="/en/pricing/">Pricing &amp; PRO →</a><a href="/en/contact/">Contact →</a></div>'
        f'<p class="content-meta">Last updated: {CONTENT_LASTMOD}</p>'
        f'</div></main>'
    )


def _build_contact_body(lang, breadcrumb_label):
    if lang in CONTACT_COPY:
        c = CONTACT_COPY[lang]
        u = UI_LABELS[lang]
        hp = home_path(lang)
        lh = c["legal_headers"]
        return (
            f'<main id="main-content" class="container"><div class="content-page">'
            f'{_breadcrumb_nav(hp, breadcrumb_label, c["heading"])}'
            f'<h1>{html.escape(c["heading"])}</h1>'
            f'<p class="content-lead">{html.escape(c["lead"])}</p>'
            f'<div class="content-card-grid">'
            f'<div class="content-card"><h2 class="content-card__title">{html.escape(c["support_title"])}</h2>'
            f'<p class="content-card__desc"><a href="mailto:contact@npsomewhere.com">contact@npsomewhere.com</a><br />{html.escape(c["support_desc"])}</p></div>'
            f'<div class="content-card"><h2 class="content-card__title">{html.escape(c["biz_title"])}</h2>'
            f'<p class="content-card__desc"><a href="mailto:contact@npsomewhere.com">contact@npsomewhere.com</a><br />{html.escape(c["biz_desc"])}</p></div>'
            f'</div>'
            f'<h2>{html.escape(c["dsa_heading"])}</h2><p>{c["dsa_html"]}</p>'
            f'<h2>{html.escape(c["legal_heading"])}</h2>'
            f'<div class="content-table-wrap"><table class="content-table"><thead><tr><th>{html.escape(lh[0])}</th><th>{html.escape(lh[1])}</th><th>{html.escape(lh[2])}</th></tr></thead><tbody>'
            f'<tr><td>Republic of Korea</td><td><a href="/privacy.html">Privacy Policy</a></td><td><a href="/terms.html">Terms of Service</a></td></tr>'
            f'<tr><td>United States</td><td><a href="/us/privacy.html">U.S. Privacy Notice</a></td><td><a href="/us/terms.html">U.S. Terms of Service</a></td></tr>'
            f'<tr><td>Japan</td><td><a href="/ja/privacy.html">Privacy Policy</a></td><td><a href="/ja/terms.html">Terms of Service</a> · <a href="/ja/commercial-transactions.html">Commercial Transactions Disclosure</a></td></tr>'
            f'<tr><td>European Union (EN)</td><td><a href="/eu/privacy.html">EU Privacy Policy</a></td><td><a href="/eu/terms.html">EU Terms of Service</a></td></tr>'
            f'<tr><td>EU (FR / DE / ES)</td><td><a href="/eu/fr/privacy.html">FR</a> · <a href="/eu/de/privacy.html">DE</a> · <a href="/eu/es/privacy.html">ES</a></td><td><a href="/eu/fr/terms.html">FR</a> · <a href="/eu/de/terms.html">DE</a> · <a href="/eu/es/terms.html">ES</a></td></tr>'
            f'</tbody></table></div>'
            f'<div class="content-inline-links"><a href="{hp}features/">{html.escape(u["all_features"])} →</a><a href="{hp}pricing/">{html.escape(u["pricing"])} →</a><a href="{hp}about/">{html.escape(u["about"])} →</a></div>'
            f'<p class="content-meta">{html.escape(u["updated"])}: {CONTENT_LASTMOD}</p>'
            f'</div></main>'
        )
    if lang == "ko":
        heading = "문의하기"
        return (
            f'<main id="main-content" class="container"><div class="content-page">'
            f'{_breadcrumb_nav(home_path(lang), breadcrumb_label, heading)}'
            f'<h1>{html.escape(heading)}</h1>'
            f'<p class="content-lead">SOMEWHERE 이용 중 궁금한 점, 오류 제보, 구독·개인정보 관련 문의가 있다면 편하게 연락해 주세요</p>'
            f'<div class="content-card-grid">'
            f'<div class="content-card"><h2 class="content-card__title">고객 지원 이메일</h2>'
            f'<p class="content-card__desc"><a href="mailto:contact@npsomewhere.com">contact@npsomewhere.com</a><br />앱 사용 문의, 오류 제보, 개인정보 및 계정 삭제 요청을 받아요</p></div>'
            f'<div class="content-card"><h2 class="content-card__title">사업자·제휴 문의</h2>'
            f'<p class="content-card__desc"><a href="mailto:contact@npsomewhere.com">contact@npsomewhere.com</a><br />협업, 언론 문의, 공식 서신 연락처예요</p></div>'
            f'</div>'
            f'<h2>EU 콘텐츠 신고</h2>'
            f'<p>유럽연합(EU) 디지털 서비스법(DSA)과 관련한 불법 콘텐츠·행위 신고는 <a href="/eu/content-report.html">EU 콘텐츠 신고 양식</a>에서 접수할 수 있어요</p>'
            f'<h2>지역별 약관 및 개인정보처리방침</h2>'
            f'<div class="content-table-wrap"><table class="content-table"><thead><tr><th>지역</th><th>개인정보처리방침</th><th>이용약관</th></tr></thead><tbody>'
            f'<tr><td>대한민국</td><td><a href="/privacy.html">개인정보처리방침</a></td><td><a href="/terms.html">이용약관</a></td></tr>'
            f'<tr><td>United States</td><td><a href="/us/privacy.html">U.S. Privacy Notice</a></td><td><a href="/us/terms.html">U.S. Terms of Service</a></td></tr>'
            f'<tr><td>日本</td><td><a href="/ja/privacy.html">プライバシーポリシー</a></td><td><a href="/ja/terms.html">利用規約</a> · <a href="/ja/commercial-transactions.html">特定商取引法に基づく表記</a></td></tr>'
            f'<tr><td>European Union (EN)</td><td><a href="/eu/privacy.html">EU Privacy Policy</a></td><td><a href="/eu/terms.html">EU Terms of Service</a></td></tr>'
            f'<tr><td>EU (FR / DE / ES)</td><td><a href="/eu/fr/privacy.html">FR</a> · <a href="/eu/de/privacy.html">DE</a> · <a href="/eu/es/privacy.html">ES</a></td><td><a href="/eu/fr/terms.html">FR</a> · <a href="/eu/de/terms.html">DE</a> · <a href="/eu/es/terms.html">ES</a></td></tr>'
            f'</tbody></table></div>'
            f'<div class="content-inline-links"><a href="/features/">기능 전체 보기 →</a><a href="/pricing/">요금 및 PRO →</a><a href="/about/">SOMEWHERE 소개 →</a></div>'
            f'<p class="content-meta">최종 업데이트: {CONTENT_LASTMOD}</p>'
            f'</div></main>'
        )
    heading = "Contact SOMEWHERE"
    return (
        f'<main id="main-content" class="container"><div class="content-page">'
        f'{_breadcrumb_nav(home_path(lang), breadcrumb_label, heading)}'
        f'<h1>{html.escape(heading)}</h1>'
        f'<p class="content-lead">Need help with your trip, found a bug, or have a billing or privacy question? Reach the SOMEWHERE team directly through the channels below.</p>'
        f'<div class="content-card-grid">'
        f'<div class="content-card"><h2 class="content-card__title">Customer Support</h2>'
        f'<p class="content-card__desc"><a href="mailto:contact@npsomewhere.com">contact@npsomewhere.com</a><br />App support, bug reports, subscription questions, and privacy or account deletion requests</p></div>'
        f'<div class="content-card"><h2 class="content-card__title">Business &amp; Press</h2>'
        f'<p class="content-card__desc"><a href="mailto:contact@npsomewhere.com">contact@npsomewhere.com</a><br />Partnerships, media inquiries, and official business correspondence</p></div>'
        f'</div>'
        f'<h2>EU Content Reporting</h2>'
        f'<p>To report illegal content or conduct under the European Union Digital Services Act (DSA), use our <a href="/eu/content-report.html">structured EU content report form</a>.</p>'
        f'<h2>Regional Legal Documents</h2>'
        f'<div class="content-table-wrap"><table class="content-table"><thead><tr><th>Region</th><th>Privacy Policy</th><th>Terms of Service</th></tr></thead><tbody>'
        f'<tr><td>Republic of Korea</td><td><a href="/privacy.html">Privacy Policy</a></td><td><a href="/terms.html">Terms of Service</a></td></tr>'
        f'<tr><td>United States</td><td><a href="/us/privacy.html">U.S. Privacy Notice</a></td><td><a href="/us/terms.html">U.S. Terms of Service</a></td></tr>'
        f'<tr><td>Japan</td><td><a href="/ja/privacy.html">Privacy Policy</a></td><td><a href="/ja/terms.html">Terms of Service</a> · <a href="/ja/commercial-transactions.html">Commercial Transactions Disclosure</a></td></tr>'
        f'<tr><td>European Union (EN)</td><td><a href="/eu/privacy.html">EU Privacy Policy</a></td><td><a href="/eu/terms.html">EU Terms of Service</a></td></tr>'
        f'<tr><td>EU (FR / DE / ES)</td><td><a href="/eu/fr/privacy.html">FR</a> · <a href="/eu/de/privacy.html">DE</a> · <a href="/eu/es/privacy.html">ES</a></td><td><a href="/eu/fr/terms.html">FR</a> · <a href="/eu/de/terms.html">DE</a> · <a href="/eu/es/terms.html">ES</a></td></tr>'
        f'</tbody></table></div>'
        f'<div class="content-inline-links"><a href="/en/features/">All features →</a><a href="/en/pricing/">Pricing &amp; PRO →</a><a href="/en/about/">About SOMEWHERE →</a></div>'
        f'<p class="content-meta">Last updated: {CONTENT_LASTMOD}</p>'
        f'</div></main>'
    )


def render_shell_page(shell, common_values, *, lang, path, title, description, main_html,
                      languages, path_for, schema_json, alternates_fn, locale_alternates_fn, translate_fn):
    url = ORIGIN + path
    values = common_values | {
        "title": html.escape(title),
        "description": html.escape(description, quote=True),
        "url": url,
        "alternates": alternates_fn(path_for, languages),
        "locale_alternates": locale_alternates_fn(lang, languages),
        "schema": schema_json,
        "language_options": "\n              ".join(
            f'<option value="{option}" data-href="{path_for(option)}"{" selected" if option == lang else ""}>'
            f'{html.escape(translate_fn(lang, "lang.option." + option))}</option>'
            for option in languages
        ),
        "main": main_html,
    }
    return re.sub(r"\{\{(\w+)\}\}", lambda match: values[match[1]], shell)


def _compare_table(headers, rows):
    thead = "".join(f"<th>{html.escape(h)}</th>" for h in headers)
    tbody = "".join(
        "<tr>" + "".join(f"<td>{html.escape(cell)}</td>" for cell in row) + "</tr>"
        for row in rows
    )
    return f'<div class="content-table-wrap"><table class="content-table"><thead><tr>{thead}</tr></thead><tbody>{tbody}</tbody></table></div>'


def _build_compare_wanderlog(lang, breadcrumb_label):
    if lang in COMPARE_WANDERLOG_COPY:
        c = COMPARE_WANDERLOG_COPY[lang]
        u = UI_LABELS[lang]
        hp = home_path(lang)
        return (
            f'<main id="main-content" class="container"><div class="content-page">'
            f'{_breadcrumb_nav(hp, breadcrumb_label, c["heading"])}'
            f'<h1>{html.escape(c["heading"])}</h1>'
            f'<p class="content-lead">{html.escape(c["lead"])}</p>'
            f'<div class="content-summary"><strong>{html.escape(c["summary_label"])}</strong>'
            f'<p>{c["summary_html"]}</p></div>'
            f'<h2>{html.escape(c["table_heading"])}</h2>'
            + _compare_table(c["headers"], c["rows"])
            + f'<div class="content-inline-links"><a href="{hp}features/">{html.escape(u["all_features"])} →</a><a href="{hp}pricing/">{html.escape(u["pricing"])} →</a><a href="{hp}features/expense/">{html.escape(u["expense"])} →</a><a href="{hp}features/map/">{html.escape(u["map"])} →</a></div>'
            f'<p class="content-meta">{html.escape(u["updated"])}: {CONTENT_LASTMOD}</p>'
            f'</div></main>'
        )
    if lang == "ko":
        heading = "SOMEWHERE vs Wanderlog 비교"
        return (
            f'<main id="main-content" class="container"><div class="content-page">'
            f'{_breadcrumb_nav(home_path(lang), breadcrumb_label, heading)}'
            f'<h1>{html.escape(heading)}</h1>'
            f'<p class="content-lead">두 앱 모두 여행 일정과 지도 동선을 함께 관리하는 훌륭한 여행 플래너예요. 어떤 여행 스타일에 어느 앱이 더 잘 맞는지 사실 기준으로 비교해 드려요.</p>'
            f'<div class="content-summary"><strong>한 줄 요약</strong>'
            f'<p>데스크톱 웹에서 긴 로드트립을 편집하고 이메일 자동 연동을 원한다면 <strong>Wanderlog</strong>가 유리해요. 모바일·태블릿 중심으로 AI 일정 편집, 영수증 최대 10장 자동 입력, 50개 통화 정산, 한국어 UX와 비공개 바우처 관리를 한곳에 모으고 싶다면 <strong>SOMEWHERE</strong>가 잘 맞아요.</p></div>'
            f'<h2>기능 비교</h2>'
            + _compare_table(
                ("항목", "SOMEWHERE", "Wanderlog"),
                [
                    ("플랫폼", "iOS, iPadOS, Android, macOS, visionOS", "iOS, Android, Web"),
                    ("한국어 및 다국어", "한국어 포함 8개 언어 기본 지원", "영어 중심"),
                    ("AI 일정 생성 및 수정", "AI 일정 생성 + 대화형 수정 (동선 정리·실내 교체)", "AI 어시스턴트 제공"),
                    ("지도 및 동선", "구글 지도 기반 날짜별 동선, 장소·공개 목록 가져오기", "구글 지도 기반 동선, 경로 최적화 (유료)"),
                    ("경비 기록 및 정산", "50개 통화(여행당 최대 3개), 영수증 최대 10장 AI 스캔, 개인 지출 분리, 공동 경비", "예산·비용 분할 지원"),
                    ("준비물 및 바우처", "공유·개인 준비물, 바우처 사진·PDF 오프라인 저장, 비공개 티켓(PRO)", "체크리스트 및 예약 첨부"),
                    ("기준 유료 요금", "월 ₩3,900 ($2.59) / 연 ₩29,000 ($19.99) — 스토어별 상이", "Pro 구독 별도 제공 (스토어별 상이)"),
                ],
            )
            + '<h2>언제 SOMEWHERE를 고르면 좋을까요?</h2>'
            '<ul>'
            '<li>한국어 환경에서 친구와 iPhone·Android 상관없이 함께 여행을 계획하고 정산하고 싶을 때</li>'
            '<li>영수증 여러 장을 한 번에 AI로 입력하고 개인 지출과 공동 경비를 분리해 정산하고 싶을 때</li>'
            '<li>항공권·호텔·입장권 PDF를 오프라인으로 저장하거나 나만 보는 비공개 바우처를 관리하고 싶을 때</li>'
            '</ul>'
            '<h2>언제 Wanderlog를 고르면 좋을까요?</h2>'
            '<ul>'
            '<li>PC 웹 브라우저에서 넓은 화면으로 장거리 로드트립을 중심으로 편집하고 싶을 때</li>'
            '<li>영어 중심의 여행 커뮤니티 가이드와 웹 기반 예약 연동 워크플로우가 필요할 때</li>'
            '</ul>'
            '<div class="content-inline-links"><a href="/features/">기능 전체 보기 →</a><a href="/pricing/">요금 및 PRO →</a><a href="/features/expense/">경비 정산 자세히 →</a><a href="/features/map/">동선 지도 자세히 →</a></div>'
            f'<p class="content-meta">최종 업데이트: {CONTENT_LASTMOD}</p>'
            '</div></main>'
        )
    heading = "SOMEWHERE vs Wanderlog"
    return (
        f'<main id="main-content" class="container"><div class="content-page">'
        f'{_breadcrumb_nav(home_path(lang), breadcrumb_label, heading)}'
        f'<h1>{html.escape(heading)}</h1>'
        f'<p class="content-lead">Both SOMEWHERE and Wanderlog help travelers organize itineraries and maps in one place. Here is a practical, side-by-side comparison so you can pick the workflow that fits your trip.</p>'
        f'<div class="content-summary"><strong>Quick take</strong>'
        f'<p>Choose <strong>Wanderlog</strong> if you prefer editing trips primarily in a desktop web browser. Choose <strong>SOMEWHERE</strong> if you want a mobile- and tablet-first planner with chat-based AI itinerary editing, multi-receipt AI expense scanning (up to 10 photos at once), 50-currency settlement with private expenses, 8 built-in languages, and offline voucher PDFs.</p></div>'
        f'<h2>Feature Comparison</h2>'
        + _compare_table(
            ("Feature", "SOMEWHERE", "Wanderlog"),
            [
                ("Platforms", "iOS, iPadOS, Android, macOS, visionOS", "iOS, Android, Web"),
                ("Languages", "8 languages including English, Korean, Japanese, Chinese, French, German, Spanish", "English-first"),
                ("AI planning & editing", "AI itinerary creation + conversational edits (indoor swaps, route cleanup)", "AI trip assistant"),
                ("Maps & routes", "Day-by-day Google Maps routes, Google Maps place & public list import", "Google Maps routes & optimization (paid)"),
                ("Expense splitting", "50 currencies (3 per trip), AI scan up to 10 receipts at once, private expenses, shared fund", "Budgeting & expense splitting"),
                ("Packing & vouchers", "Shared & private packing lists, offline voucher PDFs/photos, private tickets (PRO)", "Checklists & reservation attachments"),
                ("Reference Pro pricing", "$2.59/mo or $19.99/yr (₩3,900 / ₩29,000) — varies by store/region", "Pro tier offered separately (varies by region)"),
            ],
        )
        + '<h2>When to choose SOMEWHERE</h2>'
        '<ul>'
        '<li>You plan trips on iPhone, iPad, or Android and want native side-by-side tablet/foldable layouts.</li>'
        '<li>You split multi-currency group expenses and want batch AI receipt scanning plus private personal spending in the same trip.</li>'
        '<li>You travel in multilingual groups across Korean, English, Japanese, Chinese, French, German, or Spanish.</li>'
        '</ul>'
        '<h2>When to choose Wanderlog</h2>'
        '<ul>'
        '<li>You want a full desktop web browser editor as your primary trip workspace.</li>'
        '<li>You rely on English web guides and desktop-first road-trip planning workflows.</li>'
        '</ul>'
        '<div class="content-inline-links"><a href="/en/features/">All features →</a><a href="/en/pricing/">Pricing &amp; PRO →</a><a href="/en/features/expense/">Expense splitting →</a><a href="/en/features/map/">Route maps →</a></div>'
        f'<p class="content-meta">Last updated: {CONTENT_LASTMOD}</p>'
        '</div></main>'
    )


def _build_compare_spreadsheets(lang, breadcrumb_label):
    if lang in COMPARE_SHEETS_COPY:
        c = COMPARE_SHEETS_COPY[lang]
        u = UI_LABELS[lang]
        hp = home_path(lang)
        return (
            f'<main id="main-content" class="container"><div class="content-page">'
            f'{_breadcrumb_nav(hp, breadcrumb_label, c["heading"])}'
            f'<h1>{html.escape(c["heading"])}</h1>'
            f'<p class="content-lead">{html.escape(c["lead"])}</p>'
            f'<div class="content-summary"><strong>{html.escape(c["summary_label"])}</strong>'
            f'<p>{c["summary_html"]}</p></div>'
            f'<h2>{html.escape(c["table_heading"])}</h2>'
            + _compare_table(c["headers"], c["rows"])
            + f'<div class="content-inline-links"><a href="{hp}features/">{html.escape(u["all_features"])} →</a><a href="{hp}pricing/">{html.escape(u["pricing"])} →</a><a href="{hp}features/expense/">{html.escape(u["expense"])} →</a><a href="{hp}features/vouchers/">{html.escape(u["vouchers"])} →</a></div>'
            f'<p class="content-meta">{html.escape(u["updated"])}: {CONTENT_LASTMOD}</p>'
            f'</div></main>'
        )
    if lang == "ko":
        heading = "SOMEWHERE vs 구글 지도 + 엑셀 + 정산 앱 조합"
        return (
            f'<main id="main-content" class="container"><div class="content-page">'
            f'{_breadcrumb_nav(home_path(lang), breadcrumb_label, heading)}'
            f'<h1>{html.escape(heading)}</h1>'
            f'<p class="content-lead">여행을 준비할 때 구글 지도, 엑셀·노션, 메모장, 정산 앱을 각각 열어두고 관리하는 분들이 많아요. 두 방식의 장단점을 정리해 드려요.</p>'
            f'<div class="content-summary"><strong>한 줄 요약</strong>'
            f'<p>완전히 자유로운 표 계산과 문서 레이아웃이 필요하다면 스프레드시트 조합이 유리해요. 여행 중 스마트폰에서 일정·지도·영수증 정산·준비물·티켓을 오프라인까지 한 번에 이어서 쓰고 싶다면 <strong>SOMEWHERE</strong>가 시간을 크게 아껴줘요.</p></div>'
            f'<h2>방식 비교</h2>'
            + _compare_table(
                ("작업", "SOMEWHERE (단일 앱)", "지도 + 엑셀 + 정산 앱 조합"),
                [
                    ("일정 + 지도 동선", "일정에 넣으면 날짜별 번호·동선이 구글 지도에 즉시 표시", "엑셀에 적고 지도에 다시 핀을 찍어 관리"),
                    ("구글 지도 저장 장소", "장소 링크·공개 목록을 여행으로 가져오기 지원", "직접 복사·붙여넣기"),
                    ("다통화 경비 정산", "50개 통화 자동 환산 + 영수증 10장 AI 스캔 + 정산 결과 즉시 계산", "환율 수식 입력 + Splitwise 등에 중복 입력"),
                    ("오프라인 티켓·준비물", "바우처 PDF/사진 오프라인 저장, 공유·개인 준비물 체크", "드라이브·카톡·메모장에 흩어져 검색 불편"),
                    ("권한 관리", "친구별 일정·지출 편집 권한 개별 설정", "문서·폴더마다 각각 공유 설정"),
                ],
            )
            + '<div class="content-inline-links"><a href="/features/">기능 전체 보기 →</a><a href="/pricing/">요금 및 PRO →</a><a href="/features/expense/">경비 정산 자세히 →</a><a href="/features/vouchers/">바우처 보관 자세히 →</a></div>'
            f'<p class="content-meta">최종 업데이트: {CONTENT_LASTMOD}</p>'
            '</div></main>'
        )
    heading = "SOMEWHERE vs Google Maps + Spreadsheets + Splitwise"
    return (
        f'<main id="main-content" class="container"><div class="content-page">'
        f'{_breadcrumb_nav(home_path(lang), breadcrumb_label, heading)}'
        f'<h1>{html.escape(heading)}</h1>'
        f'<p class="content-lead">Many travelers still stitch together Google Maps lists, spreadsheets, Notes, and a separate expense splitter. Here is how that stack compares to keeping everything in SOMEWHERE.</p>'
        f'<div class="content-summary"><strong>Quick take</strong>'
        f'<p>Stick with spreadsheets if you need custom formulas and free-form document layouts. Switch to <strong>SOMEWHERE</strong> when you want your itinerary, daily route map, multi-currency expenses, packing lists, and offline vouchers synced in one mobile-friendly trip.</p></div>'
        f'<h2>Workflow Comparison</h2>'
        + _compare_table(
            ("Task", "SOMEWHERE (one app)", "Maps + Spreadsheets + Splitwise"),
            [
                ("Itinerary & route map", "Stops appear numbered and connected on Google Maps automatically", "Maintain the schedule in a sheet and re-pin spots on a map"),
                ("Google Maps lists", "Import places and public Google Maps lists into a trip", "Copy and paste links manually"),
                ("Multi-currency expenses", "50 currencies, AI scan up to 10 receipts, instant settlement", "Manual FX formulas plus duplicate entry across apps"),
                ("Vouchers & packing", "Offline PDFs/photos linked to itinerary stops; shared & private lists", "Scattered across Drive, email, chat, and Notes"),
                ("Member permissions", "Per-friend itinerary and expense edit permissions", "Separate sharing settings in every tool"),
            ],
        )
        + '<div class="content-inline-links"><a href="/en/features/">All features →</a><a href="/en/pricing/">Pricing &amp; PRO →</a><a href="/en/features/expense/">Expense splitting →</a><a href="/en/features/vouchers/">Vouchers &amp; tickets →</a></div>'
        f'<p class="content-meta">Last updated: {CONTENT_LASTMOD}</p>'
        '</div></main>'
    )


def build_content_pages(output, data, *, feature_pages, feature_languages, feature_path_fn,
                        common_shell_values_fn, alternates_fn, locale_alternates_fn,
                        organization_schema_fn, website_schema_fn, app_schema_fn, dump_schema_fn,
                        breadcrumb_labels, version=None):
    """Generate features hub (8 langs), pricing/about/contact (ko/en), pricing.md, and return sitemap entries."""
    shell = re.sub(r"<!--.*?-->\n", "", (ROOT / "features/_shell.html").read_text(), count=1, flags=re.S)
    sitemap = []

    def translate(current_lang, key):
        d, en = data["translations"][current_lang], data["translations"]["en"]
        return d.get(key, en.get(key))

    def write_page(path, lang, title, description, main_html, langs, path_for, include_app=False):
        url = ORIGIN + path
        graph = [
            organization_schema_fn(),
            website_schema_fn(data),
            {
                "@type": "WebPage", "@id": url + "#webpage", "url": url,
                "name": title, "description": description, "inLanguage": lang,
                "dateModified": CONTENT_LASTMOD,
                "isPartOf": {"@id": ORIGIN + "/#website"},
                "breadcrumb": {"@id": url + "#breadcrumb"},
            },
            {
                "@type": "BreadcrumbList", "@id": url + "#breadcrumb",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "SOMEWHERE", "item": ORIGIN + home_path(lang)},
                    {"@type": "ListItem", "position": 2, "name": title.split(" — ")[0], "item": url},
                ],
            },
        ]
        if include_app:
            graph.append(app_schema_fn(lang, data, version=version))
        rendered = render_shell_page(
            shell, common_shell_values_fn(lang, data),
            lang=lang, path=path, title=title, description=description, main_html=main_html,
            languages=langs, path_for=path_for, schema_json=dump_schema_fn(graph),
            alternates_fn=alternates_fn, locale_alternates_fn=locale_alternates_fn,
            translate_fn=translate,
        )
        target = output / path.lstrip("/") / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rendered)
        sitemap.append((url, CONTENT_LASTMOD))

    # 1. Features hub (all 8 languages)
    hub_path = lambda l: home_path(l) + "features/"
    for lang in feature_languages:
        title, desc, _, _ = FEATURE_HUB_COPY[lang]
        body = _build_features_hub_body(lang, feature_pages, feature_path_fn, breadcrumb_labels[lang])
        write_page(hub_path(lang), lang, title, desc, body, feature_languages, hub_path, include_app=True)

    # 2. Pricing, About, Contact (all 8 languages)
    for slug, builder, meta, inc_app in [
        ("pricing", _build_pricing_body, {
            "ko": ("요금 및 SOMEWHERE PRO", "SOMEWHERE 무료 플랜과 SOMEWHERE PRO의 기준 요금(월 ₩3,900 · 연 ₩29,000), 7일 무료 체험, 기능별 한도 비교와 AI 크레딧 기준을 확인해 보세요"),
            "en": ("Pricing & SOMEWHERE PRO", "Compare SOMEWHERE Free vs SOMEWHERE PRO limits, reference prices ($2.59/mo, $19.99/yr, ₩3,900/mo, ₩29,000/yr), 7-day trial, and AI credit usage."),
            **{l: (PRICING_COPY[l]["title"], PRICING_COPY[l]["desc"]) for l in PRICING_COPY},
        }, True),
        ("about", _build_about_body, {
            "ko": ("SOMEWHERE 소개 — NP", "여행 계획 앱 SOMEWHERE를 만드는 NP(엔피)의 소개, 핵심 원칙, 개인정보 보호 안내 및 사업자 정보를 확인해 보세요"),
            "en": ("About SOMEWHERE — NP", "Learn about NP, the team behind the SOMEWHERE travel planner app, our product principles, privacy transparency, and company details."),
            **{l: (ABOUT_COPY[l]["title"], ABOUT_COPY[l]["desc"]) for l in ABOUT_COPY},
        }, False),
        ("contact", _build_contact_body, {
            "ko": ("문의하기 — SOMEWHERE", "SOMEWHERE 고객 지원 이메일, 사업자·제휴 문의, EU 콘텐츠 신고 양식 및 지역별 약관·개인정보처리방침 안내"),
            "en": ("Contact SOMEWHERE", "Contact SOMEWHERE customer support or business inquiries, submit EU DSA content reports, and browse regional privacy policies and terms."),
            **{l: (CONTACT_COPY[l]["title"], CONTACT_COPY[l]["desc"]) for l in CONTACT_COPY},
        }, False),
    ]:
        p_for = lambda l, s=slug: home_path(l) + f"{s}/"
        for lang in ALL_LANGS:
            title, desc = meta[lang]
            write_page(p_for(lang), lang, title, desc, builder(lang, breadcrumb_labels[lang]), ALL_LANGS, p_for, include_app=inc_app)

    # 3. Comparison pages (all 8 languages, balanced, table-first)
    for slug, builder, meta in [
        ("compare/wanderlog", _build_compare_wanderlog, {
            "ko": ("SOMEWHERE vs Wanderlog 비교", "SOMEWHERE와 Wanderlog의 플랫폼, 다국어, AI 일정 편집, 지도 동선, 경비 정산, 바우처 기능을 사실 기준으로 비교해 보세요"),
            "en": ("SOMEWHERE vs Wanderlog — Honest Feature Comparison", "Compare SOMEWHERE and Wanderlog side by side across platforms, AI planning, Google Maps routes, batch AI receipt scanning, and pricing."),
            **{l: (COMPARE_WANDERLOG_COPY[l]["title"], COMPARE_WANDERLOG_COPY[l]["desc"]) for l in COMPARE_WANDERLOG_COPY},
        }),
        ("compare/spreadsheets", _build_compare_spreadsheets, {
            "ko": ("SOMEWHERE vs 구글 지도·엑셀·정산 앱 조합", "구글 지도, 엑셀, 정산 앱을 따로 쓰는 방식과 SOMEWHERE 하나로 여행을 관리하는 방식을 한눈에 비교해 보세요"),
            "en": ("SOMEWHERE vs Google Maps, Spreadsheets & Splitwise", "Compare juggling Google Maps lists, spreadsheets, and Splitwise against managing itineraries, routes, expenses, and vouchers in SOMEWHERE."),
            **{l: (COMPARE_SHEETS_COPY[l]["title"], COMPARE_SHEETS_COPY[l]["desc"]) for l in COMPARE_SHEETS_COPY},
        }),
    ]:
        p_for = lambda l, s=slug: home_path(l) + f"{s}/"
        for lang in ALL_LANGS:
            title, desc = meta[lang]
            write_page(p_for(lang), lang, title, desc, builder(lang, breadcrumb_labels[lang]), ALL_LANGS, p_for, include_app=False)

    # 4. Markdown pricing endpoint for AI agents
    (output / "pricing.md").write_text(PRICING_MD)
    return sitemap


def build_rss_feed(output):
    """Generate RSS 2.0 /feed.xml from published releases and notices."""
    items = []
    releases_file = output / "whats-new/releases.json"
    if releases_file.is_file():
        for rel in json.loads(releases_file.read_text()).get("releases", [])[:10]:
            iso = rel["date"].replace(".", "-")
            dt = datetime.fromisoformat(iso).replace(tzinfo=timezone.utc)
            desc = "; ".join(item.get("en") or next(iter(item.values())) for item in rel.get("items", []))
            items.append((dt, f"SOMEWHERE v{rel['version']}", f"{ORIGIN}/en/whats-new/", f"release-v{rel['version']}", desc))

    notices_file = output / "notices/notices.json"
    if notices_file.is_file():
        for notice in json.loads(notices_file.read_text()).get("notices", [])[:10]:
            iso = notice["date"].replace(".", "-")
            dt = datetime.fromisoformat(iso).replace(tzinfo=timezone.utc)
            title = notice["title"].get("en") or next(iter(notice["title"].values()))
            body = notice["body"].get("en") or next(iter(notice["body"].values()))
            desc = next((b for b in body if isinstance(b, str)), title)
            link = f"{ORIGIN}/en/notices/{notice['id']}/"
            items.append((dt, title, link, f"notice-{notice['id']}", desc))

    items.sort(key=lambda x: x[0], reverse=True)
    xml_items = "".join(
        f"    <item>\n"
        f"      <title>{html.escape(title)}</title>\n"
        f"      <link>{html.escape(link)}</link>\n"
        f"      <guid isPermaLink=\"false\">{html.escape(guid)}</guid>\n"
        f"      <pubDate>{format_datetime(dt)}</pubDate>\n"
        f"      <description>{html.escape(desc)}</description>\n"
        f"    </item>\n"
        for dt, title, link, guid, desc in items
    )
    feed = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n'
        '  <channel>\n'
        '    <title>SOMEWHERE — Updates &amp; Notices</title>\n'
        f'    <link>{ORIGIN}/en/</link>\n'
        '    <description>Latest releases, new features, and service notices from the SOMEWHERE travel planner app.</description>\n'
        '    <language>en</language>\n'
        f'    <atom:link href="{ORIGIN}/feed.xml" rel="self" type="application/rss+xml" />\n'
        f'{xml_items}'
        '  </channel>\n'
        '</rss>\n'
    )
    (output / "feed.xml").write_text(feed)
