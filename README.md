# Ferienwohnung Bollenhutzauber – Website

Statische Website in 9 Sprachen (de, en, es, it, fr, nl, sv, no, ar).

- `docs/` – fertige Website. GitHub Pages veröffentlicht diesen Ordner automatisch bei jedem Push auf `main`.
- `build/content/<sprache>.json` – alle Texte je Sprache.
- `build/config.json` – Domain, Adresse, WhatsApp-Nummer, E-Mail, Vermieter (Impressum), Bewertung, Google-Bewertungen.
- `build/templates/`, `build/static/` – Vorlagen, CSS und JavaScript.

Neu bauen nach einer Änderung:

    cd build
    pip install jinja2
    python3 build.py   # schreibt nach ../docs

Vor dem Livegang in `config.json` eintragen: `domain`, `whatsapp` (nur Ziffern mit Ländervorwahl, z. B. 4917612345678),
`phone_display`, `phone_link`, `email`, `owner`, `owner_street`, `owner_city`, `vat_note`, `hoster`.
Impressum und Datenschutzerklärung sind Entwürfe und vor dem Livegang zu prüfen.

Solange in `config.json` `"noindex": true` steht, ist die Website für Suchmaschinen gesperrt. Zum Freischalten auf `false` setzen und neu bauen.
