"""Offline tests for the E-VORTECH scraper (no network access)."""

import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import scraper  # noqa: E402

PAGE = """<html><body><h2>Poziții deschise</h2><section>
<div><h3 class="font-display">Dealer Live Casino</h3><a href="/cdn-cgi/l/email-protection#abc">Aplică</a></div>
<div><h3 class="font-display">Team Lead Dealeri</h3><a href="/cdn-cgi/l/email-protection#def">Aplică</a></div>
<div><h3 class="font-display">IT Operations Support</h3><a href="/cdn-cgi/l/email-protection#123">Aplică</a></div>
</section></html>"""
MENU = """<html><body><nav><h3>Navigare</h3></nav><h2>Poziții deschise</h2>
<section><h3>Dealer Live Casino</h3></section><footer><h3>Contact</h3></footer></body></html>"""
SITEMAP = """<urlset><url><loc>https://www.e-vortech.com/</loc>
<lastmod>2026-08-17T09:33:14.998Z</lastmod></url>
<url><loc>https://www.e-vortech.com/career</loc>
<lastmod>2026-08-17T09:33:14.998Z</lastmod></url></urlset>"""


class TestScraper(unittest.TestCase):
    def test_open_roles_only_from_section(self):
        self.assertEqual(scraper.open_roles(PAGE), [
            "Dealer Live Casino", "Team Lead Dealeri", "IT Operations Support"])
        self.assertEqual(scraper.open_roles(MENU), ["Dealer Live Casino"])

    def test_slug(self):
        self.assertEqual(scraper.slug("Dealer Live Casino"), "dealer-live-casino")
        self.assertEqual(scraper.slug("Team Lead Dealeri"), "team-lead-dealeri")

    def test_parse_and_freshness(self):
        day = scraper.parse_day("2026-08-17T09:33:14.998Z")
        self.assertEqual(day, date(2026, 8, 17))
        self.assertTrue(scraper.is_fresh(day, date(2026, 11, 29)))
        self.assertFalse(scraper.is_fresh(date(2026, 1, 1), date(2026, 11, 29)))

    def test_sitemap_date_from_mocked_xml(self):
        original = scraper.fetch
        scraper.fetch = lambda url: SITEMAP
        try:
            self.assertEqual(scraper.sitemap_date(), date(2026, 8, 17))
        finally:
            scraper.fetch = original

    def test_build_jobs_from_mocked_pages(self):
        original = scraper.fetch
        scraper.fetch = lambda url: SITEMAP if url.endswith("sitemap.xml") else PAGE
        try:
            jobs = scraper.build_jobs(date(2026, 11, 29))
        finally:
            scraper.fetch = original
        self.assertEqual(len(jobs), 3)
        self.assertEqual(jobs[0]["url"],
                         "https://www.e-vortech.com/career#dealer-live-casino")
        self.assertEqual(jobs[0]["location"], ["București"])
        self.assertEqual(jobs[0]["cif"], scraper.CIF)
        self.assertTrue(jobs[0]["date"].endswith("Z"))
        self.assertFalse(any("cdn-cgi" in repr(j) or "@" in repr(j) for j in jobs))

    def test_stale_page_returns_no_jobs(self):
        original = scraper.fetch
        scraper.fetch = lambda url: SITEMAP.replace("2026-08-17", "2025-01-01")
        try:
            self.assertEqual(scraper.build_jobs(date(2026, 11, 29)), [])
        finally:
            scraper.fetch = original


if __name__ == "__main__":
    unittest.main()
