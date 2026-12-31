"""Baut die Website der Ferienwohnung Bollenhutzauber als statische Seiten.

  python3 build.py            -> ../docs      (fuer das Hosting, schoene URLs wie /en/)
  python3 build.py --preview  -> ../preview   (fuer die Vorschau, Links auf index.html)

Inhalte: content/<sprache>.json   Einstellungen: config.json   Vorlagen: templates/
"""
import json, re
import os
import shutil
import sys

from jinja2 import Environment, FileSystemLoader

HERE = os.path.dirname(os.path.abspath(__file__))
PREVIEW = "--preview" in sys.argv
OUT = os.path.join(HERE, "..", "preview" if PREVIEW else "docs")
IDX = "index.html" if PREVIEW else ""

site = json.load(open(os.path.join(HERE, "config.json"), encoding="utf-8"))
img = json.load(open(os.path.join(HERE, "images.json"), encoding="utf-8"))
ORDER = ["de", "en", "es", "it", "fr", "nl", "sv", "no", "ar"]
T = {c: json.load(open(os.path.join(HERE, "content", c + ".json"), encoding="utf-8")) for c in ORDER}


def _nbsp(v):
    """Zahl und Einheit bleiben zusammen (50 m², 3 km, 87 كم)."""
    if isinstance(v, str):
        return re.sub(r"(\d) (m²|km|m|م²|كم|م)(?![\w²])", "\\1\u00a0\\2", v)
    if isinstance(v, list):
        return [_nbsp(x) for x in v]
    if isinstance(v, dict):
        return {k: (x if k in ("meta", "req") else _nbsp(x)) for k, x in v.items()}
    return v


T = {c: _nbsp(t) for c, t in T.items()}
alts = json.load(open(os.path.join(HERE, "content", "alts.json"), encoding="utf-8"))

ROOMS = [
    ["wohnzimmer-sofa", "kueche-essplatz", "essplatz", "wohnkueche", "wohnzimmer-kueche", "kueche", "essplatz-regal", "wohnzimmer-tv"],
    ["schlafzimmer-1", "schlafzimmer-1-fenster", "schlafzimmer-1-bild", "schlafzimmer-1-schrank"],
    ["schlafzimmer-2-betten", "schlafzimmer-2-doppelbetten", "schlafzimmer-2-schrank", "schlafzimmer-2-babybett", "babybett"],
    ["bad-dusche", "bad-waschbecken"],
    ["eingang", "haus", "haus-eingang-seitlich"],
]
ICONS = [
    "M4 10h16v6a3 3 0 0 1-3 3H7a3 3 0 0 1-3-3zM2 10h20M9 7c0-1.2 1.2-1.2 1.2-2.6M14 7c0-1.2 1.2-1.2 1.2-2.6",
    "M3 5h18v11H3zM8 20h8M12 16v4",
    "M3 19v-8h13a5 5 0 0 1 5 5v3M3 15h18M3 19v1.5M21 19v1.5M6 11V8h5v3",
    "M5 21V7a4 4 0 0 1 8 0M9 9h8M10 13v2M13 13v2M16 13v2M11.5 17v2M14.5 17v2",
    "M4 6v13M20 6v13M4 10h16M4 16h16M8 10v6M12 10v6M16 10v6",
    "M8 14a4 4 0 1 1 3.87-5H21v3h-2v2h-3v-2h-4.13A4 4 0 0 1 8 14zM7.5 10h.01",
]

HOT = """<script type="module">const h=self.claude?.hot,$=i=>document.getElementById(i),v=e=>/checkbox|radio/.test(e.type)?e.checked:e.value,was={},t={},L=new Promise(r=>addEventListener('DOMContentLoaded',r)).then(()=>document.querySelectorAll('input,textarea,select').forEach(e=>{if(/^[cr]|-o/.test(e.type)||!/[^a-z](file|select-m.*|pass(wd|words?|code|phrase|port)?|pwd|[a-z]*(secret|token)|(api|private)[\\W_]*keys?|cc(n.*)?|(credit|debit)?card(n.*)?|cv[vc]|security[\\W_]*(code|num.*)|ssn|iban|pin(code)?|t?otp|(account|routing)[\\W_]*n(um(ber)?|o)|one-time)[^a-z]/i.test(['',e.type,e.id,e.name,e.autocomplete,e.ariaLabel,e.placeholder,e.labels?.[0]?.textContent,''].join().replace(/[A-Z]+/g,c=>' '+c)))was[e.id]=v(e)}));let n=0;for(const x of['keydown','pointerdown'])addEventListener(x,e=>e.isTrusted&&(n=0),true);addEventListener('input',e=>{t[e.target.id]=1;h?.snapshot(()=>({_:Object.keys(t).filter(i=>i in was&&$(i)).map(i=>[i,was[i],v($(i))]),n:n+1}))},true);h?.ready(async d=>{await L;if((n=d.n|0)<9)d._?.forEach(([i,a,b])=>{const e=$(i),c=e&&v(e);if(e&&was[i]===a&&c!==b)if(b===!!b)e.click();else if(e.value=b,e.value!==b)e.value=c;else for(const x of['input','change'])e.dispatchEvent(new Event(x,{bubbles:true}))})})</script>"""


def fir(x, y, s=1.0):
    p = [(0, -50), (-12, -32), (-6, -32), (-16, -16), (-8, -16), (-20, 0), (20, 0), (8, -16), (16, -16), (6, -32), (12, -32)]
    d = "M" + " L".join(f"{x + a * s:.1f} {y + b * s:.1f}" for a, b in p) + "Z"
    return f'<path d="{d}"/><path d="M{x} {y}v{8 * s:.1f}"/>'


def illustration():
    """Das Gutachtal als Lichtlinien-Zeichnung: Hügel, Tannen, Schwarzwaldhof, Viadukt mit Zug, Bollen als Sonne."""
    o = ['<svg viewBox="0 0 1200 340" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" preserveAspectRatio="xMidYMax slice">',
         '<defs><filter id="glow" x="-5%" y="-20%" width="110%" height="140%"><feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>',
         '<g fill="#CF1512" stroke="#000" stroke-width="4"><circle cx="1010" cy="92" r="24"/><circle cx="1090" cy="92" r="24"/><circle cx="1050" cy="74" r="33"/><circle cx="1012" cy="116" r="27"/><circle cx="1088" cy="116" r="27"/><circle cx="1050" cy="112" r="33"/></g>',
         '<g fill="#000" stroke="#fff" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)">',
         '<path d="M-10 215C120 130 240 118 360 178S560 100 720 158 960 96 1210 172V340H-10Z" opacity=".5"/>',
         '<path d="M-10 262C160 200 300 214 430 244S700 178 860 224 1080 208 1210 234V340H-10Z" opacity=".8"/>']
    for x, y, s in [(70, 300, 1.25), (110, 300, .9), (455, 300, 1.1), (492, 300, .8), (540, 300, 1.3), (598, 300, .95), (1085, 300, 1.2), (1130, 300, .85), (1165, 300, 1.05)]:
        o.append(fir(x, y, s))
    # Schwarzwaldhof mit tiefem Walmdach
    o.append('<path d="M196 300V266L232 222H338L374 266V300Z"/>')
    o.append('<path d="M184 272L232 214H338L386 272"/>')
    o.append('<path d="M214 300v-20h16v20M250 276h16v12h-16zM282 276h16v12h-16zM314 276h16v12h-16zM246 246h78M258 246v-12h54v12"/>')
    # Viadukt mit sieben Bögen
    for i in range(7):
        x0 = 690 + i * 44
        o.append(f'<path d="M{x0} 300V266A22 22 0 0 1 {x0 + 44} 266V300"/>')
    o.append('<path d="M672 244H1016M672 236H1016"/>')
    # Zug
    o.append('<path d="M736 236v-15h40l8 8v7zM790 236v-13h46v13zM842 236v-13h46v13zM894 236v-13h46v13"/>')
    o.append('<path d="M-10 300H1210"/>')
    o.append('</g></svg>')
    return "".join(o)


def mapsvg(dec):
    """Schematischer Lageplan des Gutachtals (Norden oben)."""
    k = lambda v: str(v).replace(".", dec)
    river = "M150 20C120 80 190 120 160 185S110 270 150 330 200 420 170 480"
    road = "M205 20C175 80 245 120 215 185S165 270 205 330 255 420 225 480"
    rail = "M250 20C220 80 290 120 260 185S210 270 250 330 300 420 270 480"
    stops = [(55, "Hausach", "5 km"), (125, "Vogtsbauernhof", "3 km"), (255, None, None), (385, "Hornberg", k("4.7") + " km"), (455, "Triberg", "")]
    o = ['<svg viewBox="0 0 560 500" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" direction="ltr" style="direction:ltr">',
         '<rect width="560" height="500" fill="#f2f2ef"/>',
         f'<path d="{river}" fill="none" stroke="#1b3fa0" stroke-width="5" stroke-linecap="round" opacity=".55"/>',
         f'<path d="{road}" fill="none" stroke="#000" stroke-width="3"/>',
         f'<path d="{rail}" fill="none" stroke="#000" stroke-width="2" stroke-dasharray="9 6"/>',
         '<g font-family="Instrument Sans,system-ui,sans-serif" font-size="15" fill="#000">',
         '<text x="118" y="40" fill="#1b3fa0" font-style="italic" text-anchor="end">Gutach</text>',
         '<text x="212" y="474" text-anchor="end" font-weight="600">B33</text>',
         '<g transform="translate(500 44)"><path d="M0 22V-14M-7 -4l7-12 7 12" fill="none" stroke="#000" stroke-width="2"/><text x="0" y="40" text-anchor="middle" font-weight="700">N</text></g>']
    for y, name, dist in stops:
        if name is None:
            o.append(f'<g transform="translate(232 {y})"><g fill="#CF1512" stroke="#000" stroke-width="2.5"><circle cx="-13" cy="-6" r="10"/><circle cx="13" cy="-6" r="10"/><circle cx="0" cy="-13" r="13"/><circle cx="-12" cy="6" r="11"/><circle cx="12" cy="6" r="11"/><circle cx="0" cy="4" r="13"/></g></g>')
            o.append(f'<text x="290" y="{y - 4}" font-family="Vollkorn,Georgia,serif" font-size="24" font-weight="900">Bollenhutzauber</text>')
            o.append(f'<text x="290" y="{y + 18}">Hauptstraße 42, Gutach</text>')
        else:
            o.append(f'<circle cx="{232 if y not in (55, 455) else 215}" cy="{y}" r="6" fill="#fff" stroke="#000" stroke-width="2.5"/>')
            o.append(f'<text x="290" y="{y + 5}" font-weight="600">{name}</text>')
            if dist:
                o.append(f'<text x="290" y="{y + 24}" fill="#4d4d4d">{dist}</text>')
    o.append('</g></svg>')
    return "".join(o)


def jsonld(t):
    data = [{
        "@context": "https://schema.org",
        "@type": ["LodgingBusiness", "VacationRental"],
        "name": site["name"],
        "description": t["meta"]["description"],
        "url": site["domain"] + "/" + ("" if t["code"] == "de" else t["code"] + "/"),
        "image": [site["domain"] + "/assets/img/" + s + ".webp" for s in ("wohnzimmer-sofa", "kueche-essplatz", "schlafzimmer-1", "schlafzimmer-2-betten", "bad-dusche", "haus")],
        "address": {"@type": "PostalAddress", "streetAddress": site["street"], "postalCode": site["zip"], "addressLocality": site["city"], "addressRegion": "Baden-Württemberg", "addressCountry": "DE"},
        "checkinTime": "15:00", "checkoutTime": "10:00",
        "petsAllowed": "Auf Anfrage",
        "numberOfRooms": 2,
        "containsPlace": {"@type": "Accommodation", "additionalType": "Apartment", "numberOfBedrooms": 2, "numberOfBathroomsTotal": 1,
                          "occupancy": {"@type": "QuantitativeValue", "maxValue": 7},
                          "floorSize": {"@type": "QuantitativeValue", "value": 50, "unitCode": "MTK"},
                          "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": n, "value": True} for n in
                                             ("WLAN", "Küche", "Geschirrspüler", "Waschmaschine", "Kostenloser Parkplatz", "Smart-TV", "Babybett", "Eigener Eingang")]},
        "sameAs": [site["booking_url"]],
    }, {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]["items"]],
    }]
    if site.get("phone_link"):
        data[0]["telephone"] = site["phone_link"]
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


def main():
    env = Environment(loader=FileSystemLoader(os.path.join(HERE, "templates")), autoescape=True, trim_blocks=False)
    page = env.get_template("page.html.j2")
    legal = env.get_template("legal.html.j2")
    if os.path.isdir(os.path.join(OUT, "assets")) and PREVIEW:
        shutil.rmtree(OUT)
    for sub in ("assets/css", "assets/js", "assets/img", "assets/fonts"):
        os.makedirs(os.path.join(OUT, sub), exist_ok=True)
    if PREVIEW:
        src = os.path.join(HERE, "..", "docs", "assets")
        for sub in ("img", "fonts"):
            for f in os.listdir(os.path.join(src, sub)):
                shutil.copy(os.path.join(src, sub, f), os.path.join(OUT, "assets", sub, f))
    for f, sub in (("site.css", "css"), ("arabic.css", "css"), ("site.js", "js")):
        shutil.copy(os.path.join(HERE, "static", f), os.path.join(OUT, "assets", sub, f))
    open(os.path.join(OUT, "assets", "img", "favicon.svg"), "w", encoding="utf-8").write(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 92"><g fill="#CF1512" stroke="#000" stroke-width="3"><circle cx="35" cy="40" r="15"/><circle cx="85" cy="40" r="15"/><circle cx="60" cy="30" r="21"/><circle cx="36" cy="55" r="17"/><circle cx="84" cy="55" r="17"/><circle cx="60" cy="52" r="21"/></g><ellipse cx="60" cy="77" rx="56" ry="11" fill="#000"/><ellipse cx="60" cy="72" rx="55" ry="8" fill="#CF1512" stroke="#000" stroke-width="3"/></svg>')

    illu = illustration()
    urls = []
    for code in ORDER:
        t = T[code]
        root = "" if code == "de" else "../"
        dec = t["dec"]
        fmt = lambda v, dec=dec: f"{v:.1f}".replace(".", dec)
        langs = []
        for c in ORDER:
            path = "" if c == "de" else c + "/"
            langs.append({"code": c, "native": T[c]["native"], "lang_attr": T[c]["lang_attr"], "hreflang": T[c]["hreflang"],
                          "href": (root + path + IDX) or "./", "abs": site["domain"] + "/" + path})
        abs_url = site["domain"] + "/" + ("" if code == "de" else code + "/")
        urls.append(abs_url)
        html = page.render(t=t, site=site, img=img, rooms=ROOMS, icons=ICONS, illu=illu, mapsvg=mapsvg(dec), langs=langs,
                           root=root, home=(root + IDX) or "./", abs_url=abs_url, preview=PREVIEW, hot=HOT,
                           alts=alts.get(code, {}), score=fmt(site["rating"]["score"]), fmt=fmt, jsonld=jsonld(t))
        d = OUT if code == "de" else os.path.join(OUT, code)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(html)

    for kind, title in (("impressum", "Impressum"), ("datenschutz", "Datenschutzerklärung")):
        open(os.path.join(OUT, kind + ".html"), "w", encoding="utf-8").write(
            legal.render(site=site, kind=kind, title=title, file=kind + ".html", home=IDX or "./"))

    if not PREVIEW:
        sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
        for u in urls:
            sm.append("<url><loc>" + u + "</loc>" + "".join(
                f'<xhtml:link rel="alternate" hreflang="{T[c]["hreflang"]}" href="{site["domain"]}/{"" if c == "de" else c + "/"}"/>' for c in ORDER) + "</url>")
        sm.append("</urlset>")
        open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm))
        open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8").write("User-agent: *\nAllow: /\n\nSitemap: " + site["domain"] + "/sitemap.xml\n")
        open(os.path.join(OUT, "CNAME"), "w", encoding="utf-8").write(site["domain"].split("//", 1)[1] + "\n")
        open(os.path.join(OUT, ".nojekyll"), "w").write("")
    print("gebaut:", os.path.abspath(OUT), "-", len(ORDER), "Sprachen")


main()
