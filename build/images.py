"""Bereitet die Fotos fuer das Web auf: WebP in zwei Breiten + Hero-Zuschnitt + Social-Bild.
Aufruf: python3 images.py <raw-ordner> <ziel-ordner>
"""
import json
import os
import sys

from PIL import Image

raw, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
meta = {}


def save(im, name, width, quality):
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    path = os.path.join(out, name)
    im.save(path, "WEBP", quality=quality, method=6)
    return im.size


for f in sorted(os.listdir(raw)):
    stem = f.rsplit(".", 1)[0]
    if stem.startswith("logo"):
        continue
    im = Image.open(os.path.join(raw, f)).convert("RGB")
    w, h = save(im, f"{stem}.webp", 1320, 82)
    save(im, f"{stem}-720.webp", 720, 78)
    meta[stem] = {"w": w, "h": h}

# Hero: Wohnzimmer mit Sofa, Staubsauger links weggeschnitten
im = Image.open(os.path.join(raw, "wohnzimmer-sofa.jpg")).convert("RGB")
hero = im.crop((330, 0, 1320, 790))
w, h = save(hero, "hero.webp", 990, 84)
save(hero, "hero-720.webp", 720, 80)
meta["hero"] = {"w": w, "h": h}

# Social-Vorschaubild 1200x630
og = im.crop((0, 84, 1320, 84 + 693)).resize((1200, 630), Image.LANCZOS)
og.save(os.path.join(out, "og-bollenhutzauber.jpg"), "JPEG", quality=85, optimize=True)

json.dump(meta, open(os.path.join(os.path.dirname(__file__), "images.json"), "w"), indent=1)
print(len(meta), "Bilder;", sum(os.path.getsize(os.path.join(out, x)) for x in os.listdir(out)) // 1024, "KB gesamt")
