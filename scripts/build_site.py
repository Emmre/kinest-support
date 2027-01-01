"""Render the small, static Kinest site. No packages or network needed."""
from hashlib import sha256
from html import escape
import argparse
import json
from pathlib import Path
from string import Template
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "_src"
BASE = "/kinest-support"
ORIGIN = "https://emmre.github.io"
SITE = ORIGIN + BASE + "/"
STORE_CAMPAIGN = "https://apps.apple.com/app/apple-store/id6828201465?pt=129689603&ct=kinest-website&mt=8"
EMAIL = "emreesrc@gmail.com"
CONTEXT = "https://schema.org"
SITE_ID = SITE + "#website"
APP_ID = SITE + "#kinest"
PERSON_ID = SITE + "#developer"
RELEASE = json.loads((ROOT / "release.json").read_text())["version"]
if not re.fullmatch(r"\d+\.\d+\.\d+", RELEASE):
    raise SystemExit("Invalid release.json version")


def read_json(name):
    return json.loads((SOURCE / name).read_text(encoding="utf-8"))


PAGES = read_json("pages.json")
LOCALES = read_json("locales.json")
CHROME = read_json("chrome.json")
GUIDES = read_json("guides.json")
COMPARISONS = read_json("comparisons.json")
COMPARISON_ARTICLES = COMPARISONS["articles"]
PAGES.update({"comparisons": COMPARISONS["index"], **COMPARISON_ARTICLES})
LANG_ROUTES = {page["lang"]: page["route"] for page in PAGES.values() if page["kind"] == "landing"}
LEGACY = {key + ".html": page["route"] for key, page in PAGES.items() if key != "index" and page["kind"] not in {"comparison", "comparisons"}}

def e(value):
    return escape(str(value), quote=True)


def href(route=""):
    return BASE + "/" + route


def absolute(route=""):
    return SITE + route


def asset(path):
    # Keep existing asset URLs valid; use content hashes so updated captures bypass browser cache.
    if Path(path).suffix.lower() in {".webp", ".jpg", ".png"}:
        return href(path) + "?v=" + fingerprint(path)
    return href(path)


def fingerprint(path):
    return sha256((ROOT / path).read_bytes()).hexdigest()[:12]


def link(route, label, css="", current=False):
    extra = ' aria-current="page"' if current else ""
    klass = f' class="{e(css)}"' if css else ""
    return f'<a href="{e(href(route))}"{klass}{extra}>{e(label)}</a>'


def app_button(label):
    return f'<a class="button primary" href="{e(STORE_CAMPAIGN)}">{e(label)} <span aria-hidden="true">↗</span></a>'


def fragment(name):
    return (SOURCE / "pages" / name).read_text(encoding="utf-8").replace("{{base}}", href())


def brand(route, label):
    return f'<a class="brand" href="{href(route)}" aria-label="{e(label)}"><span class="brand-mark"><img src="{asset("kinest-logo.svg")}" alt="" width="34" height="34"></span><span>Kinest</span></a>'


def header(page):
    lang = page["lang"]
    copy = CHROME[lang]
    home_route = LANG_ROUTES[lang]
    active = {"article": "guides", "comparison": "comparisons"}.get(page["kind"], page["kind"])
    nav_html = "".join(
        link(route, label, current=active == kind)
        for route, label, kind in zip([home_route, "guides/", "comparisons/", "support/", "privacy/"],
                                      [*copy["nav"][:2], copy["compare"], *copy["nav"][2:]],
                                      ["landing", "guides", "comparisons", "support", "privacy"])
    )
    choices = "".join(
        f'<a href="{href(route)}" lang="{e(code)}" hreflang="{e(code)}"'
        + (' aria-current="page"' if lang == code else '')
        + f'>{e(CHROME[code]["name"])}'
        + (' <span aria-hidden="true">✓</span>' if lang == code else '')
        + '</a>'
        for code, route in LANG_ROUTES.items()
    )
    globe = '<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a15 15 0 0 1 0 18M12 3a15 15 0 0 0 0 18"/></svg>'
    return f'''<header class="site-header"><div class="container header-inner">
      {brand(home_route, "Kinest")}
      <nav class="site-nav" aria-label="{e(copy["menu"])}">{nav_html}</nav>
      <details class="language-menu">
        <summary aria-label="{e(copy["language"]+": "+copy["name"])}">{globe}<span>{e(copy["name"])}</span><span class="chevron" aria-hidden="true"></span></summary>
        <nav class="language-options" aria-label="{e(copy["language"])}"><span class="language-label">{e(copy["language"])}</span>{choices}</nav>
      </details>
    </div></header>'''


def footer(page):
    c = CHROME[page["lang"]]
    return f'''<footer class="site-footer"><div class="container">
      <div class="footer-grid">
        <div class="footer-brand">{brand(LANG_ROUTES[page["lang"]], "Kinest")}<p>{e(c["brand"])}</p><p class="muted">{e(c["promise"])}</p></div>
        <nav aria-label="{e(c["discover"])}"><h2>{e(c["discover"])}</h2>{link(LANG_ROUTES[page["lang"]],c["nav"][0])}{link("guides/",c["all_guides"])}{link("comparisons/",c["compare"])}</nav>
        <nav aria-label="{e(c["help"])}"><h2>{e(c["help"])}</h2>{link("support/",c["nav"][2])}{link("support/#contact",c["contact"])}</nav>
        <nav aria-label="{e(c["legal"])}"><h2>{e(c["legal"])}</h2>{link("privacy/",c["privacy"])}</nav>
      </div>
      <div class="footer-bottom"><span>© 2026 Kinest. Emre Saraç.</span></div>
    </div></footer>'''


def breadcrumb(*items):
    labels = []
    for label, route in items[:-1]:
        labels.append(link(route, label))
    labels.append(f'<span aria-current="page">{e(items[-1][0])}</span>')
    return '<nav class="breadcrumbs" aria-label="Breadcrumb">' + '<span class="separator" aria-hidden="true">/</span>'.join(labels) + '</nav>'


def product_guides(c):
    first = GUIDES[0]
    rows = "".join(
        f'<li><a class="guide-row" href="{href(g["route"])}"><span class="guide-number">{i+1:02}</span>'
        f'<span><strong>{e(c["guide_titles"][i])}</strong><span>{e(c["guide_desc"][i])}</span></span>'
        '<span class="arrow" aria-hidden="true">→</span></a></li>'
        for i, g in enumerate(GUIDES) if i
    )
    return f'''<section class="guides-section" id="guides" aria-labelledby="guide-heading">
      <div class="section-heading"><div><h2 id="guide-heading">{e(c["guides"])}</h2><p>{e(c["guide_intro"])}</p></div>{link("guides/", c["all_guides"]+" →", "text-link")}</div>
      {"<p class='guide-language-note'>"+e(c["english_note"])+"</p>" if c["english_note"] else ""}
      <div class="guide-overview">
        <a class="featured-guide" href="{href(first["route"])}">
          <span class="small-label">{e(c["start"])}</span><h3>{e(c["guide_titles"][0])}</h3><p>{e(c["guide_desc"][0])}</p>
          <img src="{asset("assets/kinest-playback.webp")}" alt="" width="1080" height="500" loading="lazy" decoding="async">
          <span class="text-link">{e(c["read"])} <span aria-hidden="true">→</span></span>
        </a>
        <ol class="guide-rows" start="2">{rows}</ol>
      </div>
    </section>'''


def landing(key, page):
    c = CHROME[page["lang"]]
    l = LOCALES[key]
    heading = '<span>Your videos.</span><span>Zero ads.</span>' if key == "index" else e(l["h1"])
    lead = ("Watch your own files offline with Kinest, the free ad-free video player for iPhone and iPad. "
            "Play compatible MKV and MP4 files, organize your library and bring your own subtitles.") if key == "index" else l["lead"]
    label = l["app_store"]
    if key == "index":
        features = ('<section class="feature-summary" aria-labelledby="feature-summary"><h2 id="feature-summary">Made for your own files</h2>'
                    '<p>Open compatible MKV, MP4, MOV and M4V files directly from Files, search folders and subfolders, fast-scroll large libraries and filter by watch status. '
                    'Resume local videos, adjust external SRT subtitles, change playback speed and use a sleep timer.</p>'
                    '<p>Make playlists or organize your movies and TV shows with posters and details. Metadata is edited manually or looked up online at your request through Trakt; Kinest does not provide streaming content. Watch in Picture in Picture, enable background audio, navigate available chapters and customize skip intervals.</p><p>'
                    'Kinest requires iOS or iPadOS 17 or later. Cloud providers may need an internet connection to retrieve files; compatibility depends on the device and codecs.</p></section>')
        features += fragment("index-faq.html")
    else:
        features = f'<section class="feature-summary" aria-labelledby="features-heading"><h2 id="features-heading">{e(c["features"])}</h2><div class="feature-list">'
        features += "".join(f'<article><h3>{e(x["title"])}</h3><p>{e(x["body"])}</p></article>' for x in l["features"])
        features += "</div></section>"
    return f'''<main class="container landing" id="content">
      <section class="hero">
        <div class="hero-copy"><p class="product-kicker">{e(c["kicker"])}</p><h1>{heading}</h1><p class="hero-lead">{e(lead)}</p>
          <div class="hero-actions">{app_button(label)}<a class="text-link" href="#guides">{e(c["guide_cta"])} <span aria-hidden="true">↓</span></a></div>
          <p class="hero-note">{e(c["promise"])}</p></div>
        <div class="hero-art"><img src="{asset("assets/hero.webp")}" width="1160" height="1120" alt="{e(c["hero_alt"])}" fetchpriority="high" decoding="async"></div>
      </section>
      {product_guides(c)}
      {features}
      {comparison_teaser() if key == "index" else ""}
    </main>'''


def guides_page():
    # Stable fragment aliases are kept for old links into guides.html.
    anchors = {"ad-free-offline-video-player":"watch-offline","local-video-files":"open-video","resume-video-playback":"resume-playback","search-video-folders":"search-folders","srt-subtitles-sync":"srt-subtitles","playback-speed-sleep-timer":"player-settings"}
    cards = []
    for i,g in enumerate(GUIDES):
        p = PAGES[g["key"]]
        cards.append(f'''<article class="guide-index-row" id="{anchors[g["key"]]}">
          {"<span id='add-folders'></span>" if g["key"]=="local-video-files" else ""}
          <span class="guide-number">{i+1:02}</span>
          <div><h2>{link(g["route"],g["heading"])}</h2><p>{e(p["description"])}</p>{link(g["route"],"Read guide →","text-link")}</div>
          <img src="{asset(p["image"])}" width="{p["image_width"]}" height="{p["image_height"]}" alt="{e(p["image_alt"])}" loading="lazy" decoding="async">
        </article>''')
    return f'''<main class="container guide-index" id="content"><section class="document-intro">
      {breadcrumb(("Home",""),("Guides","guides/"))}
      <h1>Video player guides</h1><p class="intro">Learn to play local videos, manage folders, sync SRT subtitles and resume playback on iPhone and iPad. These practical guides use Kinest's actual interface.</p>
      </section><div class="guide-index-list">{"".join(cards)}</div>
      {comparison_teaser()}
      <p class="help-note">Need to solve a specific issue? {link("support/","Visit Support")}</p></main>'''


def article_page(key, page):
    toc = "".join(f'<a href="#{e(x["id"])}">{e(x["label"])}</a>' for x in page["toc"])
    related = "".join(link(g["route"],g["title"]+" →","text-link") for g in GUIDES if g["route"] in page["related"])
    return f'''<main class="container guide-detail" id="content">
      <section class="document-intro">{breadcrumb(("Home",""),("Guides","guides/"),(next(g["title"] for g in GUIDES if g["key"]==key),page["route"]))}
      <h1>{e(page["heading"])}</h1><p class="intro">{e(page["lead"])}</p></section>
      <div class="article-layout"><nav class="article-toc" aria-label="In this guide"><h2>In this guide</h2>{toc}<a href="#related">Related guides</a></nav>
        <article class="document">{fragment(key+".html")}</article>
        <figure class="article-visual"><img src="{asset(page["image"])}" alt="{e(page["image_alt"])}" width="{page["image_width"]}" height="{page["image_height"]}" decoding="async"><figcaption>{e(page["image_caption"])}</figcaption></figure>
      </div>
      <section class="related-guides" id="related"><h2>Related guides</h2><div>{related}</div></section>
      {comparison_teaser() if key in ("ad-free-offline-video-player", "local-video-files") else ""}
      <div class="guide-end"><p>Kinest is free, with no ads, account or subscription.</p>{app_button("Download on the App Store")}</div>
    </main>'''


def comparison_teaser():
    return f'''<section class="comparison-teaser"><div><p class="small-label">Choosing a player?</p>
      <h2>Find the right fit for your files.</h2><p>Compare Kinest with other video players for iPhone and iPad, from pricing to file format support.</p></div>
      {link("comparisons/", "Explore comparisons →", "text-link")}</section>'''


def comparisons_page():
    cards = "".join(
        f'<article class="comparison-card"><p class="small-label">{e(p["tag"])}</p>'
        f'<h2>{link(p["route"], p["heading"])}</h2><p>{e(p["description"])}</p>'
        f'{link(p["route"], "Read comparison →", "text-link")}</article>'
        for p in COMPARISON_ARTICLES.values()
    )
    return f'''<main id="content" class="container comparison-index">
      <section class="document-intro">{breadcrumb(("Home",""),("Comparisons","comparisons/"))}
        <h1>Video player comparisons</h1><p class="intro">Find the right player for your own files. Compare free and paid options for iPhone and iPad by cost, file compatibility, library workflow and subtitles.</p>
        <p class="document-meta">Published by Kinest's developer. Based on official product information; not independent hands-on benchmarks.</p>
      </section><div class="comparison-grid">{cards}</div>
      <section class="comparison-teaser"><div><h2>Already using Kinest?</h2><p>Learn how to open, organize and play your files.</p></div>{link("guides/","Browse guides →","text-link")}</section>
    </main>'''


def comparison_page(page):
    columns = "".join(f'<th scope="col">{e(name)}</th>' for name in page["columns"])
    rows = "".join(
        f'<tr><th scope="row">{e(row[0])}</th>' + "".join(f'<td>{e(cell)}</td>' for cell in row[1:]) + '</tr>'
        for row in page["rows"]
    )
    sections = "".join(f'<section><h2>{e(title)}</h2><p>{e(body)}</p></section>' for title, body in page["sections"])
    sources = "".join(
        f'<li><a href="{e(COMPARISONS["sources"][key]["url"])}">{e(COMPARISONS["sources"][key]["label"])}</a></li>'
        for key in page["sources"]
    )
    guides = "".join(link(PAGES[key]["route"], PAGES[key]["heading"]+" →", "text-link") for key in page["related_guides"])
    further = "".join(link(p["route"], p["heading"]+" →", "text-link") for p in COMPARISON_ARTICLES.values() if p is not page)
    return f'''<main class="container comparison-detail" id="content">
      <section class="document-intro">{breadcrumb(("Home",""),("Comparisons","comparisons/"),(page["heading"],page["route"]))}
        <p class="small-label">{e(page["tag"])}</p><h1>{e(page["heading"])}</h1>
        <p class="intro">{e(page["lead"])}</p><p class="document-meta">By Kinest's developer · Sources checked <time datetime="{e(page["lastmod"])}">{e(page["lastmod"])}</time></p>
      </section>
      <section class="comparison-matrix" aria-labelledby="matrix-heading"><h2 id="matrix-heading">At a glance</h2>
        <p class="muted">Compare the documented features. Availability can vary by app version, file codec and region.</p>
        <div class="matrix-scroll" tabindex="0" role="region" aria-label="Feature comparison table, scroll horizontally if needed">
          <table><caption class="sr-only">Comparison of {e(", ".join(page["columns"]))}</caption><thead><tr><th scope="col">Feature</th>{columns}</tr></thead><tbody>{rows}</tbody></table>
        </div><p class="matrix-hint">Scroll across the table to see all columns.</p>
      </section>
      <div class="comparison-body">
        <article class="document">{sections}
        <section><h2>Sources and methodology</h2><p>We develop Kinest, so this is a first-party comparison. The other apps' features are based on their official documentation and App Store listings, not a controlled performance test. No claims of comparative battery life, speed or reliability are made. Check the current listings for changes.</p><ul class="comparison-sources">{sources}</ul></section></article>
        <figure class="article-visual"><img src="{asset(page["image"])}" alt="{e(page["image_alt"])}" width="{page["image_width"]}" height="{page["image_height"]}" loading="lazy" decoding="async"><figcaption>Actual Kinest interface.</figcaption></figure>
      </div>
      <section class="related-guides"><h2>Learn how to use Kinest</h2><div>{guides}</div></section>
      <section class="related-guides"><h2>More comparisons</h2><div>{further}</div></section>
      <div class="guide-end"><p>Try Kinest for compatible local files. No ads, account or subscription.</p>{app_button("Download on the App Store")}</div>
    </main>'''


def privacy_page(page):
    toc = "".join(f'<a href="#{e(x["id"])}">{e(x["label"])}</a>' for x in page["toc"])
    return f'''<main class="container privacy-page" id="content">
      <section class="document-intro">{breadcrumb(("Home",""),("Privacy","privacy/"))}<h1>Privacy Policy</h1>
      <p class="intro">How Kinest handles information on your device and when you contact us.</p><p class="document-meta">Effective: October 18, 2026 · Last updated: October 18, 2026</p></section>
      <div class="privacy-layout"><nav class="article-toc" aria-label="Privacy policy contents"><h2>On this page</h2>{toc}</nav><article class="document privacy-document">{fragment("privacy.html")}</article></div>
    </main>'''


def schema_for(key, page):
    url = absolute(page["route"])
    lang = page["lang"]
    # A stable entity graph makes all pages refer to the same first-party product.
    website = {"@type":"WebSite","@id":SITE_ID,"name":"Kinest","url":SITE,
               "inLanguage":list(LANG_ROUTES),"publisher":{"@id":PERSON_ID}}
    person = {"@type":"Person","@id":PERSON_ID,"name":"Emre Saraç"}
    webpage = {"@type":"WebPage","@id":url+"#page","url":url,"name":page["title"],
               "description":page["description"],"inLanguage":lang,"isPartOf":{"@id":SITE_ID}}
    nodes = [website,person,webpage]
    if page["kind"] == "landing":
        app = read_json("app-schema.json")
        app.pop("@context",None)
        app["softwareVersion"] = RELEASE
        app["publisher"] = {"@id":PERSON_ID}
        app["inLanguage"] = list(LANG_ROUTES)
        webpage["mainEntity"] = {"@id":APP_ID}
        nodes.append(app)
        # FAQ visible on English home; no rich-result promise.
        if key == "index":
            faq = read_json("faq-schema.json")
            faq.pop("@context",None)
            faq["@id"] = url+"#faq"
            faq["isPartOf"] = {"@id":url+"#page"}
            nodes.append(faq)
    elif page["kind"] == "article":
        webpage["about"] = {"@id":APP_ID}
        article = {"@type":"TechArticle","@id":url+"#article","headline":page["heading"],
                   "description":page["description"],"image":absolute(page["image"]),"inLanguage":"en",
                   "author":{"@id":PERSON_ID},"publisher":{"@id":PERSON_ID},
                   "mainEntityOfPage":{"@id":url+"#page"},"dateModified":page["lastmod"]}
        nodes.append(article)
    elif page["kind"] == "comparison":
        webpage["about"] = [{"@id":APP_ID}] + [{"@type":"Thing","name":name} for name in page["columns"] if name != "Kinest"]
        article = {"@type":"Article","@id":url+"#article","headline":page["heading"],
                   "description":page["description"],"image":absolute(page["image"]),"inLanguage":"en",
                   "author":{"@id":PERSON_ID},"publisher":{"@id":PERSON_ID},
                   "mainEntityOfPage":{"@id":url+"#page"},"datePublished":page["published"],"dateModified":page["lastmod"],
                   "citation":[COMPARISONS["sources"][key]["url"] for key in page["sources"]]}
        nodes.append(article)
        webpage["mainEntity"]={"@id":article["@id"]}
    elif page["kind"] == "comparisons":
        webpage["@type"]="CollectionPage"
        nodes.append({"@type":"ItemList","@id":url+"#comparison-list","itemListElement":[
            {"@type":"ListItem","position":i+1,"url":absolute(p["route"]),"name":p["heading"]}
            for i,p in enumerate(COMPARISON_ARTICLES.values())]})
        webpage["mainEntity"]={"@id":url+"#comparison-list"}
    elif page["kind"] == "guides":
        webpage["@type"]="CollectionPage"
        nodes.append({"@type":"ItemList","@id":url+"#guide-list","itemListElement":[
            {"@type":"ListItem","position":i+1,"url":absolute(g["route"]),"name":g["heading"]}
            for i,g in enumerate(GUIDES)]})
        webpage["mainEntity"]={"@id":url+"#guide-list"}
    elif page["kind"] == "support":
        webpage["@type"]="ContactPage"
        webpage["about"]={"@id":APP_ID}
    if page["kind"] != "landing":
        crumbs=[("Home",SITE)]
        if page["kind"]=="article":crumbs.append(("Guides",absolute("guides/")))
        if page["kind"]=="comparison":crumbs.append(("Comparisons",absolute("comparisons/")))
        crumbs.append((page.get("heading",page["title"]),url))
        crumb_id=url+"#breadcrumb"
        nodes.append({"@type":"BreadcrumbList","@id":crumb_id,"itemListElement":[
            {"@type":"ListItem","position":i+1,"name":name,"item":address}
            for i,(name,address) in enumerate(crumbs)]})
        webpage["breadcrumb"]={"@id":crumb_id}
    return {"@context":CONTEXT,"@graph":nodes}


def metadata(key, page):
    title, desc, og_desc = map(e,(page["title"],page["description"],page["og_description"]))
    url = e(absolute(page["route"]))
    image = e(ORIGIN + asset(page["image"]))
    out = [
        f'<meta name="description" content="{desc}">',
        '<meta name="robots" content="index,follow,max-image-preview:large">',
        f'<link rel="canonical" href="{url}">',
        f'<meta property="og:title" content="{title}">',
        f'<meta property="og:description" content="{og_desc}">',
        f'<meta property="og:type" content="{"article" if page["kind"] in {"article", "comparison"} else "website"}">',
        f'<meta property="og:url" content="{url}">',
        '<meta property="og:site_name" content="Kinest">',
        f'<meta property="og:image" content="{image}">',
        '<meta property="og:image:alt" content="Kinest video player">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{title}">',
        f'<meta name="twitter:description" content="{og_desc}">',
        f'<meta name="twitter:image" content="{image}">',
        f'<link rel="describedby" href="{SITE}llms.txt">'
    ]
    if page["kind"]=="landing":
        for code,route in LANG_ROUTES.items():
            out.append(f'<link rel="alternate" hreflang="{code}" href="{absolute(route)}">')
        out.append(f'<link rel="alternate" hreflang="x-default" href="{SITE}">')
    data = json.dumps(schema_for(key,page),ensure_ascii=False,separators=(",",":")).replace("</","<\\/")
    out.append(f'<script type="application/ld+json">{data}</script>')
    return "\n  ".join(out)


def render_page(key,page):
    kind=page["kind"]
    content = {"landing":lambda:landing(key,page),"guides":guides_page,
               "article":lambda:article_page(key,page),"comparisons":comparisons_page,
               "comparison":lambda:comparison_page(page),"privacy":lambda:privacy_page(page),
               "support":lambda:fragment("support.html")}[kind]()
    extra_head = f'<script src="{asset("assets/scripts/support.js")}?v={fingerprint("assets/scripts/support.js")}" defer></script>' if kind=="support" else ""
    template = Template((SOURCE/"layout.html").read_text())
    return template.substitute(lang=e(page["lang"]),title=e(page["title"]),meta=metadata(key,page),
                               base=BASE,stylesheet=asset("assets/styles/site.css")+"?v="+fingerprint("assets/styles/site.css"),
                               extra_head=extra_head,body_class=kind,skip=e({"tr":"İçeriğe geç","ja":"本文へ移動","ko":"본문으로 이동","es":"Saltar al contenido","pt-BR":"Ir para o conteúdo"}.get(page["lang"],"Skip to content")),
                               header=header(page),main=content,footer=footer(page))


def redirect_page(key,route):
    target=absolute(route)
    # Use an immediate meta redirect; JS only carries old fragment links if present.
    return f'''<!doctype html>
<html lang="{e(PAGES[key[:-5]]["lang"])}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Kinest — Page moved</title>
<link rel="canonical" href="{target}">
<meta http-equiv="refresh" content="0;url={target}">
<meta name="theme-color" content="#131415">
<style>html{{background:#131415;color:#f4f3f0;font:16px system-ui}}a{{color:#63b2e6}}</style>
<script>if(location.hash)location.replace({json.dumps(target)}+location.hash)</script>
</head><body><main><p>This page has moved. <a href="{target}">Continue to Kinest</a>.</p></main></body></html>
'''


def sitemap():
    ns="http://www.sitemaps.org/schemas/sitemap/0.9"
    x="http://www.w3.org/1999/xhtml"
    ET.register_namespace("",ns);ET.register_namespace("xhtml",x)
    root=ET.Element(f"{{{ns}}}urlset")
    for p in PAGES.values():
        url=ET.SubElement(root,f"{{{ns}}}url")
        ET.SubElement(url,f"{{{ns}}}loc").text=absolute(p["route"])
        ET.SubElement(url,f"{{{ns}}}lastmod").text=p["lastmod"]
        if p["kind"]=="landing":
            for code,route in {**LANG_ROUTES,"x-default":""}.items():
                ET.SubElement(url,f"{{{x}}}link",rel="alternate",hreflang=code,href=absolute(route))
    ET.indent(root,space="  ")
    return '<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(root,encoding="unicode")+"\n"


def llms():
    text=(SOURCE/"llms-template.txt").read_text(encoding="utf-8")
    version=RELEASE
    comparison_links = ["- [Video player comparisons]("+absolute("comparisons/")+"): source-based comparisons published by Kinest's developer."]
    comparison_links += [f'- [{p["heading"]}]({absolute(p["route"])}): {p["description"]}' for p in COMPARISON_ARTICLES.values()]
    return text.replace("{{version}}",version).replace("{{comparisons}}", "\n".join(comparison_links))


def build(check=False):
    files={p["route"]+"index.html":render_page(key,p) for key,p in PAGES.items()}
    files.update({key:redirect_page(key,route) for key,route in LEGACY.items()})
    files["sitemap.xml"]=sitemap()
    files["llms.txt"]=llms()
    changed=[]
    for path,content in files.items():
        content="\n".join(line.rstrip() for line in content.split("\n"))
        dest=ROOT/path
        if dest.is_file() and dest.read_text(encoding="utf-8")==content:continue
        changed.append(path)
        if not check:
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_text(content,encoding="utf-8")
    if check and changed:
        raise SystemExit("Build output differs: "+", ".join(changed))
    print(f"{len(PAGES)} canonical pages, {len(LEGACY)} legacy redirects, sitemap, llms.txt: {len(changed)} changed.")

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    build(parser.parse_args().check)
