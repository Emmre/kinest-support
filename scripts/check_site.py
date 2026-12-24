"""Offline site integrity checks; no network, dependency or CI required."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse, unquote
import re,json,xml.etree.ElementTree as ET
from sync_release import render
from hashlib import sha256
ROOT=Path(__file__).resolve().parents[1]
BASE="https://emmre.github.io/kinest-support/"
LANGS={"en":"","tr":"tr.html","ja":"ja.html","ko":"ko.html","es":"es.html","pt-BR":"pt-br.html","x-default":""}
class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.title=""; self.title_on=False
        self.lang=""; self.meta={}; self.ids=[]; self.h1=0; self.links=[]; self.canon=[]; self.alt={}; self.ld=[];self.in_ld=False;self.buf="";self.images=[];self.questions=[];self.in_summary=False
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=="html":self.lang=d.get("lang","")
        if tag=="title":self.title_on=True
        if tag=="h1":self.h1+=1
        if "id" in d:self.ids.append(d["id"])
        if tag=="meta" and "name" in d:self.meta[d["name"].lower()]=d.get("content","")
        if tag=="link":
            if d.get("rel")=="canonical":self.canon.append(d.get("href",""))
            if d.get("rel")=="alternate" and d.get("hreflang"):self.alt[d["hreflang"]]=d.get("href","")
        if tag=="script" and d.get("type")=="application/ld+json":self.in_ld=True;self.buf=""
        if tag=="summary":self.in_summary=True;self.questions.append("")
        if tag in {"a","link","img","script"}:
            v=d.get("href") or d.get("src")
            if v:self.links.append(v)
        if tag=="img":self.images.append(d)
    def handle_data(self,s):
        if self.title_on:self.title+=s
        if self.in_ld:self.buf+=s
        if self.in_summary:self.questions[-1]+=s
    def handle_endtag(self,tag):
        if tag=="title":self.title_on=False
        if tag=="script" and self.in_ld:self.ld.append(json.loads(self.buf));self.in_ld=False
        if tag=="summary":self.in_summary=False
render(check=True)
pages={}
for file in sorted(ROOT.glob("*.html")):
    # Search Console ownership-verification file is deliberately not a product page.
    if re.fullmatch(r"google[0-9a-f]+\.html",file.name):
        assert file.read_text().strip()=="google-site-verification: "+file.name
        continue
    parsed=Page();parsed.feed(file.read_text());pages[file.name]=parsed
def site_url(name):return BASE+("" if name=="index.html" else name)
def check_ref(ref,source):
    full=urljoin(site_url(source),ref);u=urlparse(full)
    if not full.startswith(BASE):return False
    path=unquote(u.path[len(urlparse(BASE).path):]) or "index.html"
    if path.endswith("/"):path+="index.html"
    assert (ROOT/path).is_file(),f"{source}: broken {ref}"
    if u.fragment and path in pages:assert u.fragment in pages[path].ids,f"{source}: broken anchor {ref}"
    return True
titles=Counter()
descs=Counter()
links=0
schema_count=0
css_version=sha256((ROOT/"style.css").read_bytes()).hexdigest()[:12]
for name,p in pages.items():
    assert "style.css?v="+css_version in p.links,(name,"stylesheet cache key stale")
    assert p.h1==1,(name,p.h1);assert p.lang,(name,"no lang")
    assert p.title.strip() and p.meta.get("description"),(name,"no title or description")
    assert p.canon==[site_url(name)],(name,p.canon)
    assert len(set(p.ids))==len(p.ids),(name,"duplicate id")
    assert "noindex" not in p.meta.get("robots",""),name
    titles[p.title]+=1;descs[p.meta["description"]]+=1
    for ref in p.links:links+=check_ref(ref,name)
    for img in p.images:assert "alt" in img,(name,img)
    for obj in p.ld:
        schema_count+=1
        assert obj.get("@context")=="https://schema.org",(name,obj)
        if obj.get("@type")=="FAQPage":
            qs=[x["name"] for x in obj["mainEntity"]]
            assert qs==p.questions,(name,"FAQ schema not visible")
        assert "aggregateRating" not in obj,(name,"do not add unverified ratings")
assert all(x==1 for x in titles.values()),titles
assert all(x==1 for x in descs.values()),descs
expected={lang:BASE+path for lang,path in LANGS.items()}
for lang,path in LANGS.items():
    if lang=="x-default":continue
    p=pages[path or "index.html"];assert p.lang==lang,(lang,p.lang)
    assert p.alt==expected,(lang,p.alt)
ns={"s":"http://www.sitemaps.org/schemas/sitemap/0.9","x":"http://www.w3.org/1999/xhtml"}
urls=ET.parse(ROOT/"sitemap.xml").getroot().findall("s:url",ns)
locs=[u.find("s:loc",ns).text for u in urls]
assert len(locs)==len(set(locs))
assert set(locs)=={site_url(name) for name in pages},(locs,list(pages))
for u in urls:
    loc=u.find("s:loc",ns).text
    if loc in expected.values():assert {x.get("hreflang"):x.get("href") for x in u.findall("x:link",ns)}==expected,loc
for ref in re.findall(r"\]\(([^)]+)\)",(ROOT/"llms.txt").read_text()):
    check_ref(ref,"index.html")
assert (ROOT/"llms.txt").read_text().startswith("# Kinest\n")
assert "Sitemap: "+BASE+"sitemap.xml" in (ROOT/"robots.txt").read_text()
print(f"Verified {len(pages)} canonical HTML pages, {links} internal references, {schema_count} JSON-LD objects, {len(locs)} sitemap URLs and reciprocal hreflang for 6 locales.")
