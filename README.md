# Ferienwohnung Bollenhutzauber – Website

Statische Website in 9 Sprachen (de, en, es, it, fr, nl, sv, no, ar) für https://ferienwohnung-gutach-schwarzwald.de

- `docs/` – fertige Website. GitHub Pages veröffentlicht diesen Ordner automatisch bei jedem Push auf `main` (Workflow `.github/workflows/website.yml`).
- `build/content/<sprache>.json` – alle Texte je Sprache.
- `build/config.json` – Domain, Adresse, WhatsApp-Nummer, E-Mail, Vermieter (Impressum), Bewertung, Google-Bewertungen.
- `build/templates/` – Seitenvorlagen (Jinja2).
- `build/static/base.css` – Gestaltung, übernommen von der MT-Website (Kopfzeile, Titelbild, Karten, Galerie, Formular).
- `build/static/theme.css` – Farben und eigene Bausteine dieser Website; wird beim Bauen an `base.css` angehängt.
- `build/static/rtl.css` – Schrift und Leserichtung für die arabische Seite.
- `build/static/site.js` – Menü, Titelbild-Wechsel, Galerie, Karte, Anfrageformular.

Neu bauen nach einer Änderung:

    cd build
    pip install jinja2
    python3 build.py   # schreibt nach ../docs

Vor dem Freischalten in `config.json` eintragen: `whatsapp` (nur Ziffern mit Ländervorwahl, z. B. 4917612345678),
`phone_display`, `phone_link`, `email`, `owner`, `owner_street`, `owner_city`, `vat_note`.
Impressum und Datenschutzerklärung sind Entwürfe und vor dem Freischalten zu prüfen.

`og_base` in `config.json` steht vorübergehend auf `http://…`, damit das Vorschaubild in WhatsApp schon vor dem HTTPS-Zertifikat lädt. Sobald HTTPS aktiv ist, den Eintrag löschen und neu bauen.

Solange in `config.json` `"noindex": true` steht, ist die Website für Suchmaschinen gesperrt. Zum Freischalten auf `false` setzen und neu bauen.

Ohne Git-Zugriff lässt sich die Website auch so aktualisieren: die Ordner `build/` und `docs/` als ZIP-Dateien in das
Hauptverzeichnis des Repositorys hochladen. Der Workflow entpackt sie, löscht die ZIP-Dateien und veröffentlicht die Website.
