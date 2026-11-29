# E-VORTECH HOLDINGS S.R.L. — scraper peviitor.ro

Sursă: pagina „Cariere” de pe site-ul firmei, `https://www.e-vortech.com/career`
(titlurile `<h3>` din secțiunea „Poziții deschise”). Data se ia din `<lastmod>`
al paginii în sitemap.

## De ce există

- ANAF: `52284673` — E-VORTECH HOLDINGS S.R.L., J2025058820006, Str. Nicolae
  Caramfil 71-73, Sector 1, București (adresa confirmată pe site), transfer
  sosire 03.12.2025.
- La 29.11.2026: 3 roluri active pe site — „Dealer Live Casino”, „Team Lead
  Dealeri”, „IT Operations Support” (București). Sitemap `lastmod` 17.08.2026;
  Google a indexat pagina 06.11.2026.
- **Nu erau în peviitor**: `/v1/scraper/jobs/?cif=52284673` -> 404 și
  `/v1/search/?company=E-VORTECH%20HOLDINGS%20S.R.L.` -> 404.
- ANOFM / 9to5.ro: 0 anunțe. BestJobs are două anunțe, dar ambele arhivate
  („Poziția nu are o recrutare activă”). Code search în `peviitor-ro` /
  `peviitor-scrapers` după CIF / firmă / 9to5.ro -> 0 rezultate.

## Reguli

- numai GET public, fără autentificare (`robots.txt`: `Allow: /`);
- GDPR: linkurile „Aplică” sunt e-mailuri obfuscate Cloudflare și NU sunt
  copiate; folosim doar titlul, localitatea și datele de firmă;
- doar joburi cu data paginii în ultimele 180 de zile;
- anti-dublare: URL-urile deja prezente pe CIF nu se reîncarcă;
- `python scraper.py` = dry run; `python scraper.py --upload` = upload;
- teste offline: `python -m unittest discover -s tests -v`.

## Workflow

`.github/workflows/scrape.yml` rulează zilnic la 06:55 UTC și la `workflow_dispatch`.
