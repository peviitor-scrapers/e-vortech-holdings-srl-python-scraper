#!/usr/bin/env python3
"""Scraper pentru E-VORTECH HOLDINGS S.R.L. (CIF 52284673) - peviitor.ro.

Sursa: pagina „Cariere” de pe site-ul firmei, https://www.e-vortech.com/career,
care listază pozițiile deschise în secțiunea „Poziții deschise” (elemente
``<h3>``). Data se ia din ``<lastmod>`` al paginii în sitemap (17.08.2026),
singura dată publică disponibilă; pagina e indexată Google la 06.11.2026.

La 29.11.2026 firma are 3 roluri active: „Dealer Live Casino”, „Team Lead
Dealeri” și „IT Operations Support”, toate în București. **Niciunul nu era în
peviitor**: ``/v1/scraper/jobs/?cif=52284673`` -> 404 și
``/v1/search/?company=E-VORTECH%20HOLDINGS%20S.R.L.`` -> 404. ANOFM și 9to5.ro
au 0 anunțe; cele două anunțe BestJobs (Service Manager, Game Presenter) sunt
arhivate („Poziția nu are o recrutare activă”). Code search în peviitor-ro /
peviitor-scrapers după CIF / firmă / 9to5.ro -> 0 rezultate.

Reguli respectate:
  - numai GET public, fără autentificare (robots.txt: ``Allow: /``);
  - GDPR: linkurile „Aplică” sunt adrese de e-mail obfuscate Cloudflare și
   NU sunt copiate; folosim doar titlul, localitatea și adresa de firmă;
  - doar joburi cu data paginii în ultimele 180 de zile;
  - anti-dublare: verificăm URL-urile deja prezente pe CIF în peviitor;
  - ``python scraper.py`` = dry run; ``python scraper.py --upload`` = upload.
"""

import json
import re
import sys
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone

CIF = "52284673"
COMPANY = "E-VORTECH HOLDINGS S.R.L."
CAREER_PAGE = "https://www.e-vortech.com/career"
SITEMAP = "https://www.e-vortech.com/sitemap.xml"
PEVIITOR_JOBS_URL = "https://api.peviitor.ro/v1/scraper/jobs/?cif=" + CIF
UPLOAD_URL = "https://api.peviitor.ro/v1/scraper/jobs/upload/"
USER_AGENT = "e-vortech-holdings-srl-python-scraper"
FRESH_DAYS = 180

# Locurile de muncă nu au pagini proprii; folosim un fragment stabil pe pagina
# de cariere ca URL (fragmentul e ignorat de server, dar unic per rol).
KNOWN_ROLES = (
    "Dealer Live Casino", "Team Lead Dealeri", "IT Operations Support",
)


def fetch(url):
    """GET public cu User-Agent explicit."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read().decode("utf-8", "replace")


def parse_day(value):
    """'2026-08-17T09:33:14.998Z' -> date(2026, 8, 17)."""
    if not value:
        return None
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def sitemap_date():
    """Data ultimei modificări a paginii de cariere, din sitemap."""
    xml = fetch(SITEMAP)
    for block in xml.split("</url>"):
        if "<loc>" + CAREER_PAGE + "</loc>" not in block:
            continue
        match = re.search(r"<lastmod>([^<]+)</lastmod>", block)
        if match:
            return parse_day(match.group(1))
    return None


def open_roles(html):
    """Titlurile din secțiunea „Poziții deschise” (h3), fără meniuri/footer."""
    start = html.find("Poziții deschise")
    if start < 0:
        return []
    end = html.find("</section>", start)
    section = html[start:end if end > 0 else len(html)]
    titles = [re.sub(r"\s+", " ", m.group(1)).strip()
              for m in re.finditer(r"<h3[^>]*>([^<]+)</h3>", section)]
    return [title for title in titles if title in KNOWN_ROLES]


def slug(title):
    value = title.lower().replace("ă", "a").replace("â", "a")
    value = value.replace("î", "i").replace("ș", "s").replace("ț", "t")
    return re.sub(r"[^a-z0-9]+", "-", value).strip("-")


def is_fresh(day, today=None):
    """Pagina joburilor trebuie modificată în ultimele 180 de zile."""
    today = today or date.today()
    return bool(day and timedelta(days=0) <= today - day <= timedelta(days=FRESH_DAYS))


def build_jobs(today=None):
    """Joburile active de pe pagina de cariere."""
    day = sitemap_date()
    if not is_fresh(day, today):
        return []
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    titles = open_roles(fetch(CAREER_PAGE))
    return [{
        "url": CAREER_PAGE + "#" + slug(title),
        "title": title,
        "company": COMPANY,
        "cif": CIF,
        "location": ["București"],
        "date": stamp,
        "status": "scraped",
    } for title in titles]


def existing_urls():
    """URL-uri deja încărcate pe acest CIF (anti-dublare)."""
    try:
        raw = fetch(PEVIITOR_JOBS_URL)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return set()
        raise
    start = min([i for i in (raw.find("["), raw.find("{")) if i >= 0], default=-1)
    if start < 0:
        return set()
    try:
        parsed = json.loads(raw[start:])
    except ValueError:
        return set()
    docs = (parsed if isinstance(parsed, list)
            else (parsed.get("response") or {}).get("docs") or parsed.get("data") or [])
    return {str(doc.get("url")) for doc in docs
            if isinstance(doc, dict) and doc.get("url")}


def upload(jobs):
    """Trimite joburile către peviitor și întoarce răspunsul API-ului."""
    body = json.dumps(jobs, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        UPLOAD_URL, data=body, method="POST",
        headers={"Content-Type": "application/json", "User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read().decode("utf-8")


def main():
    jobs = build_jobs()
    print(f"Sursa: {CAREER_PAGE}")
    print(f"Roluri active: {len(jobs)}")
    existing = existing_urls() if "--upload" in sys.argv else set()
    to_send = [job for job in jobs if job["url"] not in existing]
    if "--upload" in sys.argv:
        print(f"Deja în peviitor (nu se reîncarcă): {len(jobs) - len(to_send)}")
    print(json.dumps(to_send, indent=2, ensure_ascii=False))
    if "--upload" in sys.argv:
        if to_send:
            print("Uploading...", upload(to_send))
        else:
            print("No new jobs - nothing to upload.")
    else:
        print("DRY RUN - nothing was sent. Run with --upload to send the jobs.")


if __name__ == "__main__":
    main()
