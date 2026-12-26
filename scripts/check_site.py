"""Deterministic source/output, links, redirects, markup and schema checks."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote
import json
import re
import xml.etree.ElementTree as ET
from build_site import ROOT, BASE, SITE, PAGES, LANG_ROUTES, LEGACY, RELEASE, COMPARISONS, COMPARISON_ARTICLES, STORE_CAMPAIGN, build, fingerprint


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.lang = ""
        self.title = ""
        self.title_on = False
        self.meta = {}
        self.http_equiv = {}
        self.ids = []
        self.counts = Counter()
        self.links = []
        self.canon = []
        self.alternates = {}
        self.schemas = []
        self.images = []
        self.forms = []
        self.script_paths = []
        self.ld = False
        self.buffer = ""
        self.summaries = []
        self.summary_on = False
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.counts[tag] += 1
        if tag == "html": self.lang = a.get("lang", "")
        if tag == "title": self.title_on = True
        if "id" in a: self.ids.append(a["id"])
        if tag == "meta":
            if "name" in a: self.meta[a["name"].lower()] = a.get("content", "")
            if "http-equiv" in a: self.http_equiv[a["http-equiv"].lower()] = a.get("content", "")
        if tag == "link":
            if a.get("rel") == "canonical": self.canon.append(a.get("href", ""))
            if a.get("rel") == "alternate" and a.get("hreflang"):
                self.alternates[a["hreflang"]] = a.get("href", "")
        if tag == "script":
            if a.get("type") == "application/ld+json": self.ld = True; self.buffer = ""
            if a.get("src"): self.script_paths.append(a["src"])
        if tag == "summary": self.summary_on = True; self.summaries.append("")
        if tag in {"a", "link", "img", "script"}:
            ref = a.get("href") or a.get("src")
            if ref: self.links.append(ref)
        if tag == "img": self.images.append(a)
        if tag == "form": self.forms.append(a)

    def handle_data(self, data):
        if self.title_on: self.title += data
        if self.ld: self.buffer += data
        if self.summary_on: self.summaries[-1] += data

    def handle_endtag(self, tag):
        if tag == "title": self.title_on = False
        if tag == "script" and self.ld:
            self.schemas.append(json.loads(self.buffer)); self.ld = False
        if tag == "summary": self.summary_on = False


def page_file(route):
    return route + "index.html"


def check():
    build(check=True)
    canonical = {page_file(p["route"]): p for p in PAGES.values()}
    urls = {SITE + p["route"] for p in PAGES.values()}
    pages = {name:Page((ROOT/name).read_text()) for name in canonical}
    titles = Counter()
    descriptions = Counter()
    links = 0
    schema_nodes = 0
    images = 0
    css = BASE + "/assets/styles/site.css?v=" + fingerprint("assets/styles/site.css")
    alternates = {code:SITE+route for code,route in {**LANG_ROUTES,"x-default":""}.items()}

    def check_ref(ref, source):
        nonlocal links
        full = urljoin(SITE + canonical[source]["route"],ref)
        parts = urlsplit(full)
        if not full.startswith(SITE): return
        rel = unquote(parts.path[len(BASE)+1:]) or "index.html"
        if rel.endswith("/"): rel += "index.html"
        assert (ROOT/rel).is_file(), (source,"broken reference",ref)
        assert rel not in LEGACY, (source,"internal legacy URL",ref)
        if parts.fragment and rel in pages:
            # Schema entity fragments aren't href links; only real anchor links checked.
            assert parts.fragment in pages[rel].ids, (source,"broken fragment",ref)
        links += 1

    for name,page in pages.items():
        info=canonical[name]
        assert page.counts["h1"]==1, (name,"H1 count")
        for tag in ("header","footer","main"): assert page.counts[tag]==1,(name,"shared layout",tag)
        assert page.lang==info["lang"],(name,"lang")
        assert page.title.strip() and page.meta.get("description"), (name,"metadata")
        assert page.canon==[SITE+info["route"]],(name,"canonical",page.canon)
        assert "noindex" not in page.meta.get("robots",""),name
        assert css in page.links,(name,"CSS fingerprint")
        assert len(page.ids)==len(set(page.ids)),(name,"duplicate ids")
        assert (page.alternates==alternates if info["kind"]=="landing" else not page.alternates)
        titles[page.title]+=1;descriptions[page.meta["description"]]+=1
        for ref in page.links:check_ref(ref,name)
        for im in page.images:
            images+=1
            assert "alt" in im and int(im["width"])>0 and int(im["height"])>0,(name,"image alt/dimensions",im)
        assert len(page.schemas)==1,(name,"schema")
        schema=page.schemas[0]
        assert schema.get("@context")=="https://schema.org" and isinstance(schema.get("@graph"),list)
        graph=schema["@graph"]; schema_nodes+=len(graph)
        ids=[node["@id"] for node in graph if "@id" in node]
        assert len(set(ids))==len(ids),(name,"duplicate schema ids")
        for node in graph:
            assert "aggregateRating" not in node and "review" not in node,(name,"unverified rating")
            if node["@type"]=="FAQPage":
                assert [q["name"] for q in node["mainEntity"]]==[s for s in page.summaries if s!="Language" and s not in ["English","Türkçe","日本語","한국어","Español","Português (Brasil)"]],(name,"FAQ content mismatch")
            if node["@type"]=="MobileApplication":
                assert node["softwareVersion"]==RELEASE and node["offers"]["price"]==0
                assert node["sameAs"]=="https://apps.apple.com/app/id6828201465"
        if info["kind"] in {"landing","article","comparison"}:
            assert STORE_CAMPAIGN in page.links,(name,"website campaign CTA missing")
        if info["kind"]=="comparison":
            assert page.counts["table"]==1 and page.counts["caption"]==1,(name,"comparison table")
            assert all(len(row)==len(info["columns"])+1 for row in info["rows"]),(name,"matrix width")
            citations=[COMPARISONS["sources"][key]["url"] for key in info["sources"]]
            assert set(citations).issubset(page.links),(name,"visible sources")
            articles=[node for node in graph if node["@type"]=="Article"]
            assert len(articles)==1 and articles[0]["citation"]==citations,(name,"article citations")
            assert articles[0]["datePublished"]<=articles[0]["dateModified"],name
            assert any(node["@type"]=="BreadcrumbList" and len(node["itemListElement"])==3 for node in graph),name
        if info["kind"]=="comparisons":
            assert all(BASE+"/"+p["route"] in page.links for p in COMPARISON_ARTICLES.values()),name
        if info["kind"]=="support":
            assert len(page.forms)==1 and page.forms[0]["action"].startswith("mailto:"), (name,"support form must not transmit to site")
            assert len(page.script_paths)==1 and page.script_paths[0].startswith(BASE+"/assets/scripts/support.js?")
        else:
            assert not page.forms and not page.script_paths,(name,"unexpected runtime script")
    assert all(n==1 for n in titles.values()),titles
    assert all(n==1 for n in descriptions.values()),descriptions
    for file,route in LEGACY.items():
        p=Page((ROOT/file).read_text())
        target=SITE+route
        assert p.canon==[target] and p.http_equiv.get("refresh")=="0;url="+target,(file,"legacy redirect")
        assert target in p.links,(file,"fallback")
        assert target in urls,(file,"destination")
    ns={"s":"http://www.sitemaps.org/schemas/sitemap/0.9","x":"http://www.w3.org/1999/xhtml"}
    nodes=ET.parse(ROOT/"sitemap.xml").getroot().findall("s:url",ns)
    locs=[u.find("s:loc",ns).text for u in nodes]
    assert len(locs)==len(set(locs)) and set(locs)==urls,(locs,urls)
    for u in nodes:
        loc=u.find("s:loc",ns).text
        found={x.get("hreflang"):x.get("href") for x in u.findall("x:link",ns)}
        assert found==(alternates if loc in alternates.values() else {}),(loc,found)
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}",u.find("s:lastmod",ns).text)
    for ref in re.findall(r"\]\(([^)]+)\)",(ROOT/"llms.txt").read_text()):
        check_ref(ref,"index.html")
    assert all(SITE+p["route"] in (ROOT/"llms.txt").read_text() for p in COMPARISON_ARTICLES.values())
    assert "Current release: "+RELEASE+"." in (ROOT/"llms.txt").read_text()
    assert "Sitemap: "+SITE+"sitemap.xml" in (ROOT/"robots.txt").read_text()
    verification=ROOT/"googlea32b2021a4d5378d.html"
    assert verification.read_text().strip()=="google-site-verification: "+verification.name
    assert ET.parse(ROOT/"BingSiteAuth.xml").getroot() is not None
    print(f"PASS: {len(pages)} canonical pages; {len(LEGACY)} legacy redirects; {links} internal references; {schema_nodes} JSON-LD entities; {images} image checks; sitemap and 6-locale hreflang; ownership files; single release metadata; support mailto.")

if __name__=="__main__":
    check()
