#!/usr/bin/env python3
"""대구횟집 정적 웹사이트 빌드 스크립트
=====================================

`data/site-data.json` 하나를 읽어 아래 파일을 다시 만듭니다.

    index.html        한국어   /
    en/index.html     영어     /en/
    ja/index.html     일본어   /ja/
    zh-cn/index.html  중국어 간체  /zh-cn/
    zh-tw/index.html  중국어 번체  /zh-tw/
    sitemap.xml
    llms.txt
    robots.txt

Python 3.8 이상 표준 라이브러리만 사용합니다. (설치할 패키지 없음)

사용법
    cd site/daeguseafood
    python3 build.py                                  # site-data.json 기준 전체 재생성
    python3 build.py --base https://daeguseafood.com  # 도메인만 바꿔서 빌드
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
from pathlib import Path
from string import Template

HERE = Path(__file__).resolve().parent
DATA_FILE = HERE / "data" / "site-data.json"

CSS_HREF = "assets/css/style.css"
JS_HREF = "assets/js/main.js"


# --------------------------------------------------------------------------- #
# 도우미
# --------------------------------------------------------------------------- #
def esc(value) -> str:
    return html.escape(str(value), quote=True)


def price_text(lang_code: str, amount: int) -> str:
    return "{:,}원".format(amount) if lang_code == "ko" else "₩{:,}".format(amount)


def lang_order(data: dict) -> list:
    return data["site"].get("langOrder") or list(data["languages"].keys())


def page_url(base: str, path: str) -> str:
    return base + path


def fill_placeholder(text: str, anchor: str) -> str:
    """`{mufko}` 자리를 링크로 바꾸면서 나머지는 안전하게 이스케이프."""
    parts = text.split("{mufko}")
    return anchor.join(esc(part) for part in parts)


# --------------------------------------------------------------------------- #
# 페이지 템플릿 ($이름 자리에 값이 들어갑니다)
# --------------------------------------------------------------------------- #
PAGE_TEMPLATE = Template("""<!DOCTYPE html>
<html lang="$html_lang">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>$title</title>

<!-- 기본 SEO -->
<meta name="description" content="$description">
<meta name="keywords" content="$keywords">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
<meta name="googlebot" content="index, follow, max-image-preview:large">

<!-- 네이버 서치어드바이저 사이트 소유확인 -->
<meta name="naver-site-verification" content="0075f22416822bd87652b54c26b843a3e7e4c7b5" />

<link rel="canonical" href="$canonical">
$alternates
<meta name="author" content="Daegu Seafood Restaurant (대구횟집)">
<meta name="theme-color" content="#0f2c42">
<meta name="format-detection" content="telephone=yes">

<!-- 지역 SEO -->
<meta name="geo.region" content="KR-26">
<meta name="geo.placename" content="$geo_placename">
<meta name="geo.position" content="$geo_position">
<meta name="ICBM" content="$geo_icbm">

<!-- Open Graph -->
<meta property="og:type" content="website">
<meta property="og:site_name" content="Daegu Seafood Restaurant (대구횟집)">
<meta property="og:title" content="$og_title">
<meta property="og:description" content="$og_description">
<meta property="og:url" content="$canonical">
<meta property="og:image" content="$exterior_url">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="$exterior_width">
<meta property="og:image:height" content="$exterior_height">
<meta property="og:image:alt" content="$og_image_alt">
<meta property="og:locale" content="$og_locale">
$og_locale_alternates

<!-- Twitter Card -->
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="$og_title">
<meta name="twitter:description" content="$og_description">
<meta name="twitter:image" content="$exterior_url">
<meta name="twitter:image:alt" content="$og_image_alt">

<!-- 아이콘 · 글꼴 · 스타일 -->
<link rel="icon" href="$favicon_href" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="preload" as="image" href="$exterior_src" fetchpriority="high">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400..900;1,6..96,400..900&amp;family=Hahmlet:wght@300..700&amp;family=JetBrains+Mono:wght@400..700&amp;display=swap">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="$css_href">

<!-- 구조화 데이터: 음식점 · 메뉴 -->
$jsonld_restaurant

<!-- 구조화 데이터: 자주 묻는 질문 -->
$jsonld_faq
</head>
<body>
<a class="skip-link" href="#main">$skip</a>

<nav class="nav">
  <div class="nav-inner">
    <a class="brand" href="./"><span class="brand-seal">$founded</span><span>$brand_name</span></a>
    <div class="nav-links">$nav_items</div>
    <div class="nav-right">
      $lang_bar
      <a class="btn-nav-book" href="$booking_url" target="_blank" rel="noopener">$book_label</a>
    </div>
  </div>
</nav>

<header class="hero" id="top">
  <div>
    <p class="hero-kicker">$hero_kicker</p>
    <h1 class="hero-lockup">
      <span class="lockup-line">$brand_line1</span>
      <span class="lockup-line lockup-line-sub">$brand_line2</span>
      <span class="lockup-since">$brand_since</span>
      <span class="lockup-local">$hero_title</span>
    </h1>
    <p class="hero-lead">$hero_span</p>
    <p class="hero-sub">$hero_sub</p>
    <div class="hero-cta">
      <a class="pill-cta pill-sea" href="tel:$phone_tel">$cta_call</a>
      <a class="pill-cta pill-naver" href="$booking_url" target="_blank" rel="noopener">$cta_book</a>
      <a class="pill-cta pill-line" href="$google_maps" target="_blank" rel="noopener">$cta_map</a>
    </div>
  </div>
  <div class="hero-diptych">
    <div class="diptych-frame"><img src="$hero_src" alt="$hero_alt" width="$hero_width" height="$hero_height" decoding="async" fetchpriority="high"></div>
    <div class="diptych-frame"><img src="$exterior_src" alt="$exterior_alt" width="$exterior_width" height="$exterior_height" decoding="async"></div>
  </div>
</header>

<main class="container" id="main">
  <div class="stats">
        $stats
  </div>

  <section id="story">
    <div class="sec-head">
      <div>
        <p class="sec-kicker">$story_kicker</p>
        <h2 class="sec-title">$story_title</h2>
      </div>
    </div>
    <p class="sec-desc">$story_description</p>
    <div class="gallery-grid">
        $gallery
    </div>
  </section>

  <section id="menu">
    <div class="sec-head">
      <div>
        <p class="sec-kicker">$menu_kicker</p>
        <h2 class="sec-title">$menu_title</h2>
      </div>
      <p class="sec-desc">$menu_description</p>
    </div>
    <div class="cat-tabs" role="group">
        $tabs
    </div>
    <div class="menu-grid" id="menuGrid">
        $menu_items
    </div>
  </section>

  <section id="visit">
    <div class="sec-head">
      <div>
        <p class="sec-kicker">$visit_kicker</p>
        <h2 class="sec-title">$visit_title</h2>
      </div>
    </div>
    <div class="info-card">
        $info
    </div>
  </section>

  <section id="faq">
    <div class="sec-head">
      <div>
        <p class="sec-kicker">$faq_kicker</p>
        <h2 class="sec-title">$faq_title</h2>
      </div>
    </div>
    <div class="faq-list">
        $faqs
    </div>
  </section>
</main>

<footer>
  <p>$footer</p>
  <div class="footer-links">$footer_links</div>
  <p class="copyright">$copyright</p>
</footer>

<script src="$js_href" defer></script>
</body>
</html>
""")


# --------------------------------------------------------------------------- #
# 페이지 생성
# --------------------------------------------------------------------------- #
def render_page(data: dict, code: str, base: str) -> str:
    site = data["site"]
    lang = data["languages"][code]
    ui = lang["ui"]
    meta = lang["meta"]
    links = site["links"]
    order = lang_order(data)

    prefix = "" if lang["path"] == "/" else "../"
    self_url = page_url(base, lang["path"])
    images = site["images"]
    exterior = images[0]
    hero = images[1]

    # ----- 언어 전환 (진짜 <a> 링크 → 크롤러가 5개 언어를 모두 따라감)
    switches = []
    for other in order:
        item = data["languages"][other]
        if other == code:
            href = "./"
        else:
            href = prefix + item["path"].lstrip("/")
        css_class = "lang-btn active" if other == code else "lang-btn"
        current = ' aria-current="page"' if other == code else ""
        switches.append(
            '<a class="{}" href="{}" hreflang="{}" lang="{}"{}>{}</a>'.format(
                css_class, href, item["hreflang"], item["htmlLang"], current, esc(item["short"])))
    lang_bar = '<div class="lang-bar" role="navigation" aria-label="{}">{}</div>'.format(
        esc(ui["langAria"]), "".join(switches))

    # ----- hreflang
    alternates = "\n".join(
        '<link rel="alternate" hreflang="{}" href="{}">'.format(
            data["languages"][other]["hreflang"], page_url(base, data["languages"][other]["path"]))
        for other in order)
    alternates += '\n<link rel="alternate" hreflang="x-default" href="{}">'.format(base + "/")

    # ----- 통계
    stats_html = "\n        ".join(
        '<div class="stat"><div class="stat-num">{}</div><div class="stat-lbl">{}</div></div>'.format(
            esc(number), esc(label)) for number, label in ui["stats"])

    # ----- 사진
    gallery_html = "\n        ".join(
        ('<figure class="gallery-card">'
         '<a class="gallery-link" href="{src}">'
         '<img src="{src}" alt="{alt}" width="{w}" height="{h}" loading="lazy" decoding="async">'
         '</a>'
         '<figcaption class="gallery-cap">{alt}</figcaption>'
         '</figure>').format(
            src=esc(prefix + "images/" + image["file"]), alt=esc(caption),
            w=image["width"], h=image["height"])
        for image, caption in zip(images, data["gallery"][code]))

    # ----- 메뉴 카테고리 탭
    tabs = [("all", ui["catAll"])] + [(item["key"], item["labels"][code])
                                      for item in data["categories"]]
    tabs_html = "\n        ".join(
        '<button class="cat-tab{active}" type="button" data-cat="{key}" aria-pressed="{pressed}">{label}</button>'.format(
            active=" active" if key == "all" else "", key=esc(key),
            pressed="true" if key == "all" else "false", label=esc(label))
        for key, label in tabs)

    # ----- 34개 메뉴
    menu_html = "\n        ".join(
        ('<div class="menu-item" data-cat="{cat}"><div class="menu-name">{name}'
         '{badge}</div><div class="menu-price">{price}</div></div>').format(
            cat=esc(item["category"]),
            name=esc(item["names"][code]),
            badge='<span class="menu-badge">' + esc(ui["repBadge"]) + "</span>"
            if item.get("representative") else "",
            price=price_text(code, item["price"]))
        for item in data["menu"])

    # ----- 오시는 길
    mufko_anchor = '<a href="{}" target="_blank" rel="noopener">{}</a>'.format(
        esc(links["mufko"]), esc(ui["mufkoLinkLabel"]))
    info_html = "\n        ".join(
        '<div class="info-row"><div class="info-lbl">{}</div><div>{}</div></div>'.format(
            esc(key), fill_placeholder(value, mufko_anchor))
        for key, value in ui["info"])

    # ----- FAQ (details/summary → JS 없이 열고 닫힘)
    faq_html = "\n        ".join(
        ('<details class="faq-item"{open}><summary class="faq-q">{question}'
         '<span class="faq-mark" aria-hidden="true"></span></summary>'
         '<div class="faq-a">{answer}</div></details>').format(
            open=" open" if index == 0 else "", question=esc(question), answer=esc(answer))
        for index, (question, answer) in enumerate(ui["faqs"]))

    footer_links = "".join(
        '<a href="{}" target="_blank" rel="noopener">{}</a>'.format(esc(links[key]), esc(label))
        for label, key in ui["footerLinks"])

    nav_items = "".join(
        '<a href="#{}">{}</a>'.format(anchor, esc(label))
        for anchor, label in zip(("story", "menu", "visit", "faq"), ui["nav"]))

    # ----- 구조화 데이터
    sections = []
    for category in data["categories"]:
        items = [{
            "@type": "MenuItem",
            "name": item["names"][code],
            "offers": {"@type": "Offer", "price": str(item["price"]), "priceCurrency": "KRW"},
        } for item in data["menu"] if item["category"] == category["key"]]
        sections.append({
            "@type": "MenuSection",
            "name": lang["sectionNames"][category["key"]],
            "hasMenuItem": items,
        })

    restaurant = {
        "@context": "https://schema.org",
        "@type": "Restaurant",
        "@id": base + "/#restaurant",
        "name": meta["ldName"],
        "alternateName": meta["ldAlternateName"],
        "url": self_url,
        "inLanguage": lang["hreflang"],
        "description": meta["ldDescription"],
        "image": ["{}/images/{}".format(base, image["file"]) for image in images],
        "telephone": site["phone"]["schema"],
        "priceRange": site["priceRange"],
        "currenciesAccepted": "KRW",
        "paymentAccepted": "현금, 신용카드, 간편결제 (cash, card, mobile pay)",
        "foundingDate": site["founded"],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": site["address"]["street"],
            "addressLocality": site["address"]["locality"],
            "addressRegion": site["address"]["region"],
            "postalCode": site["address"]["postalCode"],
            "addressCountry": site["address"]["country"],
        },
        "geo": {"@type": "GeoCoordinates",
                "latitude": site["geo"]["latitude"], "longitude": site["geo"]["longitude"]},
        "hasMap": links["googleCid"],
        "openingHoursSpecification": [{
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday",
                          "Friday", "Saturday", "Sunday"],
            "opens": site["hours"]["opens"],
            "closes": site["hours"]["closes"],
        }],
        "servesCuisine": ["Korean", "Seafood", "Sashimi", "Busan Jagalchi"],
        "acceptsReservations": links["naverBooking"],
        "menu": self_url + "#menu",
        "hasMenu": {
            "@type": "Menu",
            "name": meta["menuName"],
            "inLanguage": lang["hreflang"],
            "hasMenuSection": sections,
        },
        "knowsLanguage": ["ko", "en", "ja", "zh"],
        "publicAccess": True,
        "smokingAllowed": False,
        "amenityFeature": [
            {"@type": "LocationFeatureSpecification", "name": amenity["name_en"], "value": True}
            for amenity in site["amenities"]
        ],
        "sameAs": [links["naverPlace"], links["googleMaps"], links["googleCid"],
                   links["mufko"], links["kakaoMap"]],
    }

    faq_page = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "@id": self_url + "#faq",
        "inLanguage": lang["hreflang"],
        "mainEntity": [{
            "@type": "Question",
            "name": question,
            "acceptedAnswer": {"@type": "Answer", "text": answer},
        } for question, answer in ui["faqs"]],
    }

    def ld_block(obj: dict) -> str:
        body = json.dumps(obj, ensure_ascii=False, indent=2)
        return '<script type="application/ld+json">\n' + body + "\n</script>"

    return PAGE_TEMPLATE.substitute(
        html_lang=lang["htmlLang"],
        title=esc(meta["title"]),
        description=esc(meta["description"]),
        keywords=esc(meta["keywords"]),
        canonical=self_url,
        alternates=alternates,
        geo_placename=esc(site["address"]["full_ko"] + " (남포동4가, 자갈치시장)"),
        geo_position="{};{}".format(site["geo"]["latitude"], site["geo"]["longitude"]),
        geo_icbm="{}, {}".format(site["geo"]["latitude"], site["geo"]["longitude"]),
        og_title=esc(meta["ogTitle"]),
        og_description=esc(meta["ogDescription"]),
        og_image_alt=esc(meta["ogImageAlt"]),
        og_locale=lang["ogLocale"],
        og_locale_alternates="\n".join(
            '<meta property="og:locale:alternate" content="{}">'.format(
                data["languages"][other]["ogLocale"])
            for other in order if other != code),
        exterior_url="{}/images/{}".format(base, exterior["file"]),
        exterior_src=esc(prefix + "images/" + exterior["file"]),
        exterior_width=exterior["width"],
        exterior_height=exterior["height"],
        exterior_alt=esc(data["gallery"][code][0]),
        hero_src=esc(prefix + "images/" + hero["file"]),
        hero_width=hero["width"],
        hero_height=hero["height"],
        hero_alt=esc(data["gallery"][code][1]),
        favicon_href=esc(prefix + "favicon.svg"),
        css_href=esc(prefix + CSS_HREF),
        js_href=esc(prefix + JS_HREF),
        jsonld_restaurant=ld_block(restaurant),
        jsonld_faq=ld_block(faq_page),
        skip=esc(ui["skip"]),
        founded=esc(site["founded"]),
        brand_name=esc(site["brand"]["name"]),
        brand_line1=esc(site["brand"]["line1"]),
        brand_line2=esc(site["brand"]["line2"]),
        brand_since=esc(site["brand"]["since"]),
        nav_items=nav_items,
        lang_bar=lang_bar,
        booking_url=esc(links["naverBooking"]),
        book_label=esc(ui["book"]),
        hero_kicker=esc(ui["heroKicker"]),
        hero_title=esc(ui["heroTitle"]),
        hero_span=esc(ui["heroSpan"]),
        hero_sub=esc(ui["heroSub"]),
        phone_tel=esc(site["phone"]["tel"]),
        cta_call=esc(ui["ctaCall"]),
        cta_book=esc(ui["ctaBook"]),
        cta_map=esc(ui["ctaMap"]),
        google_maps=esc(links["googleMaps"]),
        stats=stats_html,
        story_kicker=esc(ui["storyKicker"]),
        story_title=esc(ui["storyTitle"]),
        story_description=esc(ui["storyDescription"]),
        gallery=gallery_html,
        menu_kicker=esc(ui["menuKicker"]),
        menu_title=esc(ui["menuTitle"]),
        menu_description=esc(ui["menuDescription"]),
        tabs=tabs_html,
        menu_items=menu_html,
        visit_kicker=esc(ui["visitKicker"]),
        visit_title=esc(ui["visitTitle"]),
        info=info_html,
        faq_kicker=esc(ui["faqKicker"]),
        faq_title=esc(ui["faqTitle"]),
        faqs=faq_html,
        footer=esc(ui["footer"]),
        footer_links=footer_links,
        copyright=esc(ui["copyright"]),
    )


# --------------------------------------------------------------------------- #
# sitemap.xml · robots.txt · llms.txt
# --------------------------------------------------------------------------- #
PRIORITY = {"ko": "1.0", "en": "0.9", "ja": "0.9", "zh": "0.8", "zh-tw": "0.8"}


def render_sitemap(data: dict, base: str) -> str:
    order = lang_order(data)
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
           '        xmlns:xhtml="http://www.w3.org/1999/xhtml"',
           '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
    for code in order:
        lang = data["languages"][code]
        out.append("  <url>")
        out.append("    <loc>{}</loc>".format(esc(page_url(base, lang["path"]))))
        for other in order:
            alt = data["languages"][other]
            out.append('    <xhtml:link rel="alternate" hreflang="{}" href="{}"/>'.format(
                alt["hreflang"], esc(page_url(base, alt["path"]))))
        out.append('    <xhtml:link rel="alternate" hreflang="x-default" href="{}/"/>'.format(base))
        out.append("    <lastmod>{}</lastmod>".format(data["site"]["lastmod"]))
        out.append("    <changefreq>weekly</changefreq>")
        out.append("    <priority>{}</priority>".format(PRIORITY.get(code, "0.8")))
        if code == data["site"].get("defaultLang", "ko"):
            for image in data["site"]["images"]:
                out.append("    <image:image>")
                out.append("      <image:loc>{}/images/{}</image:loc>".format(base, image["file"]))
                out.append("    </image:image>")
        out.append("  </url>")
    out.append("</urlset>")
    return "\n".join(out) + "\n"


def render_robots(data: dict, base: str) -> str:
    bots = ["Googlebot", "Googlebot-Image", "Yeti", "NaverBot", "Bingbot", "DuckDuckBot",
            "GPTBot", "OAI-SearchBot", "ChatGPT-User", "PerplexityBot", "Perplexity-User",
            "Google-Extended", "ClaudeBot", "anthropic-ai", "Applebot", "Applebot-Extended",
            "cohere-ai", "YandexBot"]
    lines = ["# 대구횟집 (Daegu Seafood Restaurant) — " + base, ""]
    lines += ["User-agent: *", "Allow: /", ""]
    for bot in bots:
        lines += ["User-agent: " + bot, "Allow: /", ""]
    lines += ["Sitemap: {}/sitemap.xml".format(base), ""]
    return "\n".join(lines)


def render_llms(data: dict, base: str) -> str:
    site = data["site"]
    order = lang_order(data)
    urls = "\n".join(
        "- {}: {} ({})".format(data["languages"][code]["hreflang"],
                              page_url(base, data["languages"][code]["path"]),
                              data["languages"][code]["label"])
        for code in order)
    menu_lines = "\n".join(
        "- {} / {} — {}".format(item["names"]["ko"], item["names"]["en"],
                                price_text("ko", item["price"]))
        for item in data["menu"])
    hours = site["hours"]

    def faq_lines(code: str) -> str:
        return "\n".join("- Q. {}\n  A. {}".format(question, answer)
                         for question, answer in data["languages"][code]["ui"]["faqs"])

    return LLMS_TEMPLATE.substitute(
        title=data["languages"][site.get("defaultLang", "ko")]["meta"]["ldName"],
        address=site["address"]["full_ko"],
        address_en=site["address"]["full_en"],
        postal=site["address"]["postalCode"],
        country=site["address"]["country"],
        opens=hours["opens"], closes=hours["closes"], last_order=hours["lastOrder"],
        booking_window=hours["booking"],
        phone=site["phone"]["display"],
        founded=site["founded"],
        lat=site["geo"]["latitude"], lng=site["geo"]["longitude"],
        booking_url=site["links"]["naverBooking"],
        mufko=site["links"]["mufko"],
        naver_place=site["links"]["naverPlace"],
        kakao=site["links"]["kakaoMap"],
        google=site["links"]["googleMaps"],
        lastmod=site["lastmod"],
        urls=urls,
        menu=menu_lines,
        faq_ko=faq_lines("ko"),
        faq_en=faq_lines("en"),
    ) + "\n"


LLMS_TEMPLATE = Template("""# $title — 부산 자갈치시장 정찰제 횟집

> Since $founded, a family-run sashimi restaurant in Busan's Jagalchi Market, run by a mother and
> her daughters. Fixed prices with no table fee or cooking fee. Open daily $opens–$closes
> (last order $last_order) at $address_en. Tel $phone.
> Pork-free / Muslim-friendly (listed on MUFKO, not halal-certified).
> Photo menus in Korean, English, Japanese and Chinese. Delivery via Yogiyo, takeout available.

## 기본 정보 (Key facts)
- 상호 / Name: 대구횟집 · Daegu Seafood Restaurant (テグフェッチプ（대구횟집） / 大邱海鲜馆 / 大邱海鮮館)
- 개업 / Founded: $founded (어머니와 딸들이 운영 / mother and daughters)
- 주소 / Address: $address ($postal, $country) / $address_en
- 좌표 / Coordinates: $lat, $lng (자갈치시장 인근, 남포역 2번 출구 도보 3분 / near Jagalchi Market)
- 전화 / Phone: $phone
- 영업시간 / Hours: 매일 $opens–$closes, 라스트 오더 $last_order, 연중무휴 (daily, open every day)
- 예약 / Reservations: 네이버 예약 $booking_url (예약 슬롯 $booking_window) 또는 전화
- 상차림비·조리비 / Table & cooking fee: 없음 (0원, 100% 정찰제, 부가세 포함 / none, VAT included)
- 좌석 / Seats: 약 100석, 1층 단체석 / about 100 seats on the ground floor
- 주차 / Parking: 인근 공영주차장 1시간 무료 / 1-hour free parking nearby
- 배달·포장 / Delivery & takeout: 요기요 등 배달앱, 포장 가능 / Yogiyo and other apps, takeout

## 무슬림 프렌들리 (Muslim-friendly)
- 공식 할랄 인증 매장은 아님 / not halal-certified.
- 모든 판매 메뉴에 돼지고기·맛술(미림)·라유를 사용하지 않음 / no pork, mirin or chili oil in any dish.
- 육수·조미료는 가다랑어포·조개 등 해산물 베이스 / seafood-based stock, not meat.
- 고기류(떡갈비 등)는 무슬림 손님에게 제공하지 않고 전용 팬으로 분리 조리 / meat cooked in separate pans.
- MUFKO 포크프리 등록 / pork-free listing: $mufko
- 무슬림 손님 선호 메뉴 / favourite dishes: 모둠생선구이, 해물탕, 해물파전, 장어구이.

## 다국어 페이지 (Language URLs)
$urls

## 메뉴와 가격 (Menu — fixed prices, VAT included, 34 items)
$menu

## 자주 묻는 질문 (FAQ)
$faq_ko

## FAQ (English)
$faq_en

## 공식 링크 (Official links)
- 네이버 플레이스 (Naver Place): $naver_place
- 네이버 예약 (Naver Booking): $booking_url
- MUFKO: $mufko
- 카카오맵 (Kakao Map): $kakao
- 구글 지도 (Google Maps): $google

## 인용 시 참고 (When citing)
- 가격은 $lastmod 기준이며 바뀔 수 있습니다. 예약·방문 전 전화 확인을 권합니다.
- Prices are as of $lastmod and may change; calling ahead is recommended.
""")


# --------------------------------------------------------------------------- #
# 빌드
# --------------------------------------------------------------------------- #
def main() -> None:
    parser = argparse.ArgumentParser(description="대구횟집 정적 사이트 빌드")
    parser.add_argument("--base", help="사이트 주소 (예: https://daeguseafood.com). "
                                       "생략하면 data/site-data.json 의 site.baseUrl 사용")
    args = parser.parse_args()

    with DATA_FILE.open(encoding="utf-8") as handle:
        data = json.load(handle)

    base = (args.base or data["site"]["baseUrl"]).rstrip("/")
    order = lang_order(data)

    written = []
    for code in order:
        lang = data["languages"][code]
        relative = lang["path"].strip("/")
        target = HERE / relative / "index.html" if relative else HERE / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render_page(data, code, base), encoding="utf-8")
        written.append(target)

    (HERE / "sitemap.xml").write_text(render_sitemap(data, base), encoding="utf-8")
    (HERE / "robots.txt").write_text(render_robots(data, base), encoding="utf-8")
    (HERE / "llms.txt").write_text(render_llms(data, base), encoding="utf-8")

    # 결과 확인
    problems = []
    for path in written:
        text = path.read_text(encoding="utf-8")
        for index, block in enumerate(re.findall(
                r'<script type="application/ld\+json">(.*?)</script>', text, re.S)):
            try:
                json.loads(block)
            except json.JSONDecodeError as error:
                problems.append("{} JSON-LD #{}: {}".format(path.name, index + 1, error))
        if text.count('class="menu-item"') != len(data["menu"]):
            problems.append("{}: 메뉴가 {}개가 아닙니다".format(path, len(data["menu"])))
        for image in data["site"]["images"]:
            if not (HERE / "images" / image["file"]).is_file():
                problems.append("이미지 없음: " + image["file"])

    print("빌드 완료 (base={})".format(base))
    for path in written:
        print("  {:24} {:7.1f} KB".format(str(path.relative_to(HERE)), os.path.getsize(path) / 1024))
    print("  sitemap.xml / robots.txt / llms.txt 갱신")
    if problems:
        print("\n확인이 필요합니다:")
        for problem in problems:
            print("  -", problem)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
