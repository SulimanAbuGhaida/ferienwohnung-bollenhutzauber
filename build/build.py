"""Baut die Website der Ferienwohnung Bollenhutzauber als statische Seiten nach ../docs.

  python3 build.py

Inhalte: content/<sprache>.json   Einstellungen: config.json   Vorlagen: templates/
Gestaltung: static/base.css (Grundlage: MT-Website) + static/theme.css (Farben, eigene Bausteine)
"""
import hashlib
import json
import os
import re
import shutil
from urllib.parse import quote, quote_plus

from jinja2 import Environment, FileSystemLoader

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "docs")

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

# Fotos je Raum, in der Reihenfolge der Galerie. Die Raumnamen stehen in content/<sprache>.json (rooms.items).
ROOMS = [
    ["wohnzimmer-sofa", "kueche-essplatz", "essplatz", "wohnkueche", "wohnzimmer-kueche", "kueche", "essplatz-regal", "wohnzimmer-tv"],
    ["schlafzimmer-1", "schlafzimmer-1-fenster", "schlafzimmer-1-bild", "schlafzimmer-1-schrank"],
    ["schlafzimmer-2-betten", "schlafzimmer-2-doppelbetten", "schlafzimmer-2-schrank", "schlafzimmer-2-babybett", "babybett"],
    ["bad-dusche", "bad-waschbecken"],
    ["eingang", "haus", "haus-eingang-seitlich"],
]
CATS = ["wohnen", "schlafzimmer-1", "schlafzimmer-2", "bad", "haus"]
# Titelfoto je Raumkarte mit Bildausschnitt (object-position)
ROOM_COVER = [("wohnkueche", "50% 55%"), ("schlafzimmer-1", "50% 60%"), ("schlafzimmer-2-doppelbetten", "50% 60%"), ("bad-dusche", "50% 42%"), ("haus", "50% 58%")]
HERO_SLIDES = [("wohnzimmer-sofa", "50% 58%"), ("kueche-essplatz", "50% 55%"), ("schlafzimmer-1", "50% 62%"), ("schlafzimmer-2-betten", "50% 60%")]
ROOM_ICONS = ["sofa", "bed", "bed", "shower", "key"]
AMEN_ICONS = ["pot", "tv", "bed", "shower", "cot", "key"]
TRUST_ICONS = ["area", "bed", "users", "parking", "wifi"]
STEP_ICONS = ["message", "check", "key"]

ICONS = {
    # aus der MT-Website
    "users": '<path d="M16 19v-1.5a3.5 3.5 0 0 0-3.5-3.5h-5A3.5 3.5 0 0 0 4 17.5V19"/><circle cx="10" cy="7.5" r="3.5"/><path d="M20 19v-1.5a3.5 3.5 0 0 0-2.5-3.35"/><path d="M15.5 4.15a3.5 3.5 0 0 1 0 6.7"/>',
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    "message": '<path d="M20.5 12a8 8 0 0 1-11.7 7.1L3.5 20.5l1.4-5A8 8 0 1 1 20.5 12z"/><path d="M8.5 10.5h7M8.5 13.5h4.5"/>',
    "pin": '<path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0c0 5.4-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.5"/>',
    "check": '<circle cx="12" cy="12" r="8.5"/><path d="M8.2 12.3l2.6 2.6 5-5.3"/>',
    "phone": '<path d="M20 16.2v2.6a1.8 1.8 0 0 1-2 1.8 17.6 17.6 0 0 1-7.7-2.7 17.3 17.3 0 0 1-5.3-5.3A17.6 17.6 0 0 1 2.3 4.8 1.8 1.8 0 0 1 4.1 2.8h2.6a1.8 1.8 0 0 1 1.8 1.5c.1.9.4 1.7.7 2.5a1.8 1.8 0 0 1-.4 1.9L7.7 9.8a14.4 14.4 0 0 0 5.4 5.4l1.1-1.1a1.8 1.8 0 0 1 1.9-.4c.8.3 1.6.6 2.5.7a1.8 1.8 0 0 1 1.4 1.8z"/>',
    "whatsapp": '<path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z" fill="currentColor" stroke="none"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5l8.5 6.5 8.5-6.5"/>',
    "arrow-right": '<path d="M4.5 12h15M13.5 6l6 6-6 6"/>',
    "arrow-left": '<path d="M19.5 12h-15M10.5 6l-6 6 6 6"/>',
    "close": '<path d="M6 6l12 12M18 6L6 18"/>',
    "external": '<path d="M14 4.5h5.5V10"/><path d="M19.5 4.5L11 13"/><path d="M17.5 14v4.5A1.5 1.5 0 0 1 16 20H5.5A1.5 1.5 0 0 1 4 18.5V8a1.5 1.5 0 0 1 1.5-1.5H10"/>',
    "zoom": '<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5M10.5 8v5M8 10.5h5"/>',
    "calendar": '<rect x="3.5" y="5" width="17" height="15.5" rx="2"/><path d="M3.5 9.5h17M8 3v4M16 3v4M8 13.5h2M14 13.5h2M8 17h2"/>',
    "star": '<path d="M12 3.2l2.7 5.6 6.1.8-4.5 4.2 1.1 6.1L12 17l-5.4 2.9 1.1-6.1-4.5-4.2 6.1-.8z" fill="currentColor" stroke="none"/>',
    # eigene, im selben Strich
    "globe": '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.6 2.4 3.9 5.2 3.9 8.5s-1.3 6.1-3.9 8.5c-2.6-2.4-3.9-5.2-3.9-8.5s1.3-6.1 3.9-8.5z"/>',
    "tick": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "pot": '<path d="M4 10h16v6a3 3 0 0 1-3 3H7a3 3 0 0 1-3-3zM2 10h20M9 7c0-1.2 1.2-1.2 1.2-2.6M14 7c0-1.2 1.2-1.2 1.2-2.6"/>',
    "tv": '<path d="M3 5h18v11H3zM8 20h8M12 16v4"/>',
    "bed": '<path d="M3 19v-8h13a5 5 0 0 1 5 5v3M3 15h18M3 19v1.5M21 19v1.5M6 11V8h5v3"/>',
    "shower": '<path d="M5 21V7a4 4 0 0 1 8 0M9 9h8M10 13v2M13 13v2M16 13v2M11.5 17v2M14.5 17v2"/>',
    "cot": '<path d="M4 6v13M20 6v13M4 10h16M4 16h16M8 10v6M12 10v6M16 10v6"/>',
    "key": '<path d="M8 14a4 4 0 1 1 3.87-5H21v3h-2v2h-3v-2h-4.13A4 4 0 0 1 8 14zM7.5 10h.01"/>',
    "area": '<rect x="3.5" y="3.5" width="17" height="17" rx="2"/><path d="M8 12h8M8 12l2.2-2.2M8 12l2.2 2.2M16 12l-2.2-2.2M16 12l-2.2 2.2"/>',
    "parking": '<rect x="3.5" y="3.5" width="17" height="17" rx="3"/><path d="M9.5 17V7h3.3a3 3 0 0 1 0 6H9.5"/>',
    "wifi": '<path d="M2.8 9.2a13.5 13.5 0 0 1 18.4 0M5.9 12.6a9 9 0 0 1 12.2 0M9 16a4.5 4.5 0 0 1 6 0"/><circle cx="12" cy="19" r=".9" fill="currentColor"/>',
    "sofa": '<path d="M5 11V8.5A2.5 2.5 0 0 1 7.5 6h9A2.5 2.5 0 0 1 19 8.5V11"/><path d="M3 13.5a2 2 0 0 1 4 0V15h10v-1.5a2 2 0 0 1 4 0V18H3z"/><path d="M5.5 18v1.5M18.5 18v1.5"/>',
}

# Farbwerte der MT-Vorlage, die fest in base.css stehen, auf das Grün dieser Website umstellen
CSS_SWAPS = [
    ("59, 131, 129", "46, 115, 89"), ("86, 182, 176", "124, 207, 174"),
    ("#1b4342", "#17392d"), ("#22514f", "#1f4a3b"), ("#1a3d3c", "#15332a"), ("#9ee0db", "#a9e3cb"), ("#eef8f7", "#eef7f2"),
]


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



def jsonld(t):
    data = [{
        "@context": "https://schema.org",
        "@type": ["LodgingBusiness", "VacationRental"],
        "name": site["name"],
        "description": t["meta"]["description"],
        "url": site["domain"] + "/" + ("" if t["code"] == "de" else t["code"] + "/"),
        "image": [site["domain"] + "/assets/img/" + s + ".webp" for s in ("wohnzimmer-sofa", "kueche-essplatz", "schlafzimmer-1", "schlafzimmer-2-betten", "bad-dusche", "haus")],
        "address": {"@type": "PostalAddress", "streetAddress": site["street"], "postalCode": site["zip"], "addressLocality": site["city"], "addressRegion": "Baden-Württemberg", "addressCountry": "DE"},
        "checkoutTime": "09:00", "priceRange": "ab 90 € pro Nacht",
        "petsAllowed": "Auf Anfrage",
        "numberOfRooms": 2,
        "containsPlace": {"@type": "Accommodation", "additionalType": "Apartment", "numberOfBedrooms": 2, "numberOfBathroomsTotal": 1,
                          "occupancy": {"@type": "QuantitativeValue", "maxValue": 7},
                          "floorSize": {"@type": "QuantitativeValue", "value": 50, "unitCode": "MTK"},
                          "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": n, "value": True} for n in
                                             ("WLAN", "Küche", "Geschirrspüler", "Waschmaschine", "Kostenlose öffentliche Parkplätze an der Straße", "Smart-TV", "Babybett", "Eigener Eingang")]},
        "sameAs": [site["booking_url"]],
    }, {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]["items"]],
    }]
    if site.get("phone_link"):
        data[0]["telephone"] = site["phone_link"]
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")



def build_css():
    base = open(os.path.join(HERE, "static", "base.css"), encoding="utf-8").read()
    for a, b in CSS_SWAPS:
        base = base.replace(a, b)
    theme = open(os.path.join(HERE, "static", "theme.css"), encoding="utf-8").read()
    return base + "\n" + theme


def main():
    env = Environment(loader=FileSystemLoader(os.path.join(HERE, "templates")), autoescape=True, trim_blocks=False)
    page = env.get_template("page.html.j2")
    legal = env.get_template("legal.html.j2")
    for sub in ("assets/css", "assets/js", "assets/img", "assets/fonts"):
        os.makedirs(os.path.join(OUT, sub), exist_ok=True)
    css = build_css()
    js = open(os.path.join(HERE, "static", "site.js"), encoding="utf-8").read()
    rtl = open(os.path.join(HERE, "static", "rtl.css"), encoding="utf-8").read()
    ver = hashlib.sha1((css + js + rtl).encode("utf-8")).hexdigest()[:8]
    open(os.path.join(OUT, "assets", "css", "site.css"), "w", encoding="utf-8").write(css)
    open(os.path.join(OUT, "assets", "css", "rtl.css"), "w", encoding="utf-8").write(rtl)
    open(os.path.join(OUT, "assets", "js", "site.js"), "w", encoding="utf-8").write(js)
    old_css = os.path.join(OUT, "assets", "css", "arabic.css")
    if os.path.exists(old_css):
        os.remove(old_css)
    open(os.path.join(OUT, "assets", "img", "favicon.svg"), "w", encoding="utf-8").write(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 92"><g fill="#CF1512" stroke="#000" stroke-width="3"><circle cx="35" cy="40" r="15"/><circle cx="85" cy="40" r="15"/><circle cx="60" cy="30" r="21"/><circle cx="36" cy="55" r="17"/><circle cx="84" cy="55" r="17"/><circle cx="60" cy="52" r="21"/></g><ellipse cx="60" cy="77" rx="56" ry="11" fill="#000"/><ellipse cx="60" cy="72" rx="55" ry="8" fill="#CF1512" stroke="#000" stroke-width="3"/></svg>')

    illu = illustration().replace('<g fill="#000" stroke="#fff"', '<g fill="#12291f" stroke="#fff"')
    address = f'{site["street"]}, {site["zip"]} {site["city"]}'
    map_q = quote_plus(address)
    route_url = "https://www.google.com/maps/dir/?api=1&destination=" + quote(address, safe="")
    urls = []
    for code in ORDER:
        t = T[code]
        root = "" if code == "de" else "../"
        dec = t["dec"]
        fmt = lambda v, dec=dec: f"{v:.1f}".replace(".", dec)
        a = alts.get(code, {})
        names = [r["name"] for r in t["rooms"]["items"]]
        gallery = []
        for r, stems in enumerate(ROOMS):
            for i, stem in enumerate(stems):
                gallery.append({"stem": stem, "cat": CATS[r], "room": r, "caption": a.get(stem, ""),
                                "alt": a.get(stem) or f"{names[r]} – Bollenhutzauber ({i + 1}/{len(stems)})"})
        cover_alt = [a.get(stem) or names[r] + " – Bollenhutzauber" for r, (stem, _) in enumerate(ROOM_COVER)]
        langs = []
        for c in ORDER:
            path = "" if c == "de" else c + "/"
            langs.append({"code": c, "native": T[c]["native"], "lang_attr": T[c]["lang_attr"], "hreflang": T[c]["hreflang"],
                          "href": (root + path) or "./", "abs": site["domain"] + "/" + path})
        abs_url = site["domain"] + "/" + ("" if code == "de" else code + "/")
        urls.append(abs_url)
        html = page.render(t=t, site=site, img=img, icons=ICONS, illu=illu, langs=langs, root=root, home=root or "./", abs_url=abs_url, ver=ver,
                           gallery=gallery, cats=CATS, cat_counts=[len(x) for x in ROOMS], room_cover=ROOM_COVER, cover_alt=cover_alt,
                           hero_slides=HERO_SLIDES, room_icons=ROOM_ICONS, amen_icons=AMEN_ICONS, trust_icons=TRUST_ICONS, step_icons=STEP_ICONS,
                           map_q=map_q, route_url=route_url, score=fmt(site["rating"]["score"]), fmt=fmt, jsonld=jsonld(t))
        d = OUT if code == "de" else os.path.join(OUT, code)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(html)

    for kind, title in (("impressum", "Impressum"), ("datenschutz", "Datenschutzerklärung")):
        open(os.path.join(OUT, kind + ".html"), "w", encoding="utf-8").write(
            legal.render(site=site, kind=kind, title=title, file=kind + ".html", home="./", ver=ver))

    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for u in urls:
        sm.append("<url><loc>" + u + "</loc>" + "".join(
            f'<xhtml:link rel="alternate" hreflang="{T[c]["hreflang"]}" href="{site["domain"]}/{"" if c == "de" else c + "/"}"/>' for c in ORDER) + "</url>")
    sm.append("</urlset>")
    open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm))
    robots = "User-agent: *\nAllow: /\n\nSitemap: " + site["domain"] + "/sitemap.xml\n"
    open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8").write(robots)
    open(os.path.join(OUT, "CNAME"), "w", encoding="utf-8").write(site["domain"].split("//", 1)[1] + "\n")
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    print("gebaut:", os.path.abspath(OUT), "-", len(ORDER), "Sprachen, Version", ver)


main()
