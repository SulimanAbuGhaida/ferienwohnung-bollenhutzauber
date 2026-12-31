"""Liest den Kalender-Export von Booking.com und schreibt nur die belegten Zeiträume
nach docs/assets/availability.json. Namen oder Texte aus dem Kalender werden nie übernommen.
Der Link steht nicht im Code, sondern im GitHub-Secret BOOKING_ICAL_URL."""
import json, os, re, sys, urllib.request
from datetime import date, datetime, timedelta, timezone

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "assets", "availability.json")


def parse(text, today):
    if "BEGIN:VCALENDAR" not in text or "END:VCALENDAR" not in text:
        raise ValueError("keine vollständige Kalenderdatei")
    text = re.sub(r"\r?\n[ \t]", "", text)
    ranges = []
    for block in re.findall(r"BEGIN:VEVENT(.*?)END:VEVENT", text, re.S):
        if re.search(r"^STATUS:CANCELLED", block, re.M):
            continue
        day = lambda k: (lambda m: date(int(m[1]), int(m[2]), int(m[3])) if m else None)(
            re.search(rf"^{k}[^:\r\n]*:(\d{{4}})(\d\d)(\d\d)", block, re.M))
        start, end = day("DTSTART"), day("DTEND")
        if not start:
            raise ValueError("Termin ohne Startdatum")
        end = end if end and end > start else start + timedelta(days=1)
        if end > today:
            ranges.append([start, end])
    ranges.sort()
    merged = []
    for s, e in ranges:
        if merged and s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    return [[s.isoformat(), e.isoformat()] for s, e in merged]


if __name__ == "__main__":
    url = os.environ.get("BOOKING_ICAL_URL", "").strip()
    if not url:
        print("BOOKING_ICAL_URL ist nicht gesetzt - Kalender bleibt unverändert.")
        sys.exit(0)
    try:
        with urllib.request.urlopen(urllib.request.Request(url), timeout=30) as r:
            text = r.read().decode("utf-8")
        today = datetime.now(timezone.utc).date()
        busy = parse(text, today)
    except Exception as e:  # der Link selbst darf nie im Protokoll stehen
        print("::warning::Kalender nicht gelesen:", type(e).__name__, getattr(e, "code", ""))
        sys.exit(0)
    json.dump({"updated": today.isoformat(), "busy": busy}, open(OUT, "w", encoding="utf-8"))
    print("Kalender gelesen, belegte Zeiträume:", len(busy))
