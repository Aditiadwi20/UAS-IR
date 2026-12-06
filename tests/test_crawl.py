import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import requests

from scripts import crawl


HOST = "https://test.invalid"
LIST = HOST + "/list/"
ROBOTS = HOST + "/robots.txt"
ARTICLE = HOST + "/article/"


def response(code=200, body="", **headers):
    result = requests.Response()
    result.status_code = code
    result._content = body.encode()
    result.encoding = "utf-8"
    result.headers.update(headers)
    return result


def listing(*ids):
    return response(body="".join(f'<a href="{ARTICLE}{i}">item</a>' for i in ids))


class CrawlerTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = {"list_url_template": LIST + "{page}", "max_pages": 5,
                       "article_url_regex": "^https://test[.]invalid/article/"}
        self.defaults = {"user_agent": "test", "timeout": 1, "delay_seconds": 0,
                         "retries": 2, "min_chars": 4, "out_dir": self.root / "raw",
                         "html_cache_dir": self.root / "cache"}
        self.routes = {ROBOTS: [response(404)]}
        self.calls = []
        getter = patch.object(requests.Session, "get", side_effect=self.get)
        getter.start()
        self.addCleanup(getter.stop)
        sleeper = patch.object(crawl.time, "sleep")
        self.sleep = sleeper.start()
        self.addCleanup(sleeper.stop)

    def get(self, url, timeout, allow_redirects):
        self.assertFalse(allow_redirects)
        self.calls.append(url)
        value = self.routes[url].pop(0)
        if isinstance(value, Exception):
            raise value
        return value

    def run_source(self, limit=None):
        crawl.crawl_source("sample", {"defaults": self.defaults, "sources": {"sample": self.source}}, limit)
        reports = sorted((self.root / "crawl_reports").glob("*.json"))
        return json.loads(reports[-1].read_text(encoding="utf8"))

    def test_sitemap_filters_paths_and_resumes_across_www_alias(self):
        self.source.update(list_url_template=LIST, max_pages=1, list_format="sitemap",
                           equivalent_www_host=True, discovery_path_regex="gizi",
                           article_url_regex=r"^https://(?:www\.)?test\.invalid/article/")
        raw = self.root / "raw/sample.jsonl"
        raw.parent.mkdir()
        old = "https://www.test.invalid/article/gizi-old"
        raw.write_text(json.dumps({"id": "existing", "url": old}) + "\n", encoding="utf8")
        eligible = [ARTICLE + "gizi-old", ARTICLE + "gizi-new"]
        locations = "".join(f"<url><loc>{url}</loc></url>" for url in eligible + [ARTICLE + "business"])
        self.routes.update({LIST: [response(body=f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{locations}</urlset>')],
                            eligible[1]: [response(body="<h1>Judul</h1>Isi artikel.")]})
        report = self.run_source()
        self.assertEqual(report["pages"][0]["article_urls"], eligible)
        self.assertEqual(report["counts"]["resume_skipped"], 1)
        self.assertEqual(report["counts"]["saved"], 1)
        self.assertNotIn(eligible[0], self.calls)

    def test_rss_uses_item_links_and_source_metadata_selectors(self):
        self.source.update(list_url_template=LIST, max_pages=1, list_format="rss",
                           date_selector=".published", author_selector=".author")
        article = ARTICLE + "item"
        self.routes.update({LIST: [response(body=f"<rss><channel><link>{ARTICLE}channel</link>"
                                                f"<item><link>{article}</link></item></channel></rss>")],
                            article: [response(body='<div class="published">4 Agustus 2026</div>'
                                                    '<h1>Judul</h1><p class="author">Tim Edukasi</p>'
                                                    '<p>Isi artikel.</p>')]})
        report = self.run_source()
        self.assertEqual(report["pages"][0]["article_urls"], [article])
        row = json.loads((self.root / "raw/sample.jsonl").read_text(encoding="utf8"))
        self.assertEqual(row["date_published"], "2026-08-04")
        self.assertEqual(row["author"], "Tim Edukasi")

    def test_offset_recovery_resume_cache_and_limit(self):
        self.source.update(start_page=0, page_step=4)
        raw = self.root / "raw/sample.jsonl"
        raw.parent.mkdir()
        original = json.dumps({"url": ARTICLE + "old", "id": "legacy"}) + "\n"
        raw.write_text(original, encoding="utf8")
        cache = self.root / "cache/sample"
        cache.mkdir(parents=True)
        digest = hashlib.sha1((ARTICLE + "new").encode()).hexdigest()[:12]
        (cache / (digest + ".html")).write_text("<h1>Title</h1><p>Long text</p>", encoding="utf8")
        self.routes.update({LIST+"0": [listing("old")], LIST+"4": [listing("old")],
                            LIST+"8": [listing("new")]})
        report = self.run_source(1)
        self.assertEqual(report["stop"], "limit")
        self.assertEqual([p["page"] for p in report["pages"]], [0, 4, 8])
        self.assertEqual(report["counts"]["cache_hits"], 1)
        self.assertEqual(report["counts"]["resume_skipped"], 1)
        lines = raw.read_text(encoding="utf8").splitlines()
        self.assertEqual(lines[0], original.strip())
        self.assertEqual(json.loads(lines[1])["id"], digest)

    def test_numbered_pages_after_transient_failure(self):
        self.routes.update({LIST+"1": [response(503), response(503)],
                            LIST+"2": [listing("a")], ARTICLE+"a": [response(body="<h1>A</h1> body")],
                            LIST+"3": [response(body='<a href="/menu">menu</a>')],
                            LIST+"4": [listing("a")]})
        report = self.run_source()
        self.assertEqual(report["stop"], "stalled_pages")
        self.assertEqual([p["result"] for p in report["pages"]],
                         ["http_503", "new_links", "no_matches", "repeated_links"])
        self.assertEqual(report["counts"]["pages_failed"], 1)
        self.assertEqual(report["counts"]["saved"], 1)
        self.assertEqual(report["counts"]["links_unmatched"], 1)

    def test_robots_failure_never_fetches_content(self):
        for code in [401, 403, 429, 503, "timeout", 302]:
            with self.subTest(code=code):
                item = requests.Timeout() if code == "timeout" else response(code)
                self.routes[ROBOTS] = [item, item]
                self.calls.clear()
                report = self.run_source()
                self.assertTrue(report["stop"].startswith("robots_"))
                self.assertEqual(set(self.calls), {ROBOTS})

    def test_cross_host_redirect_checks_destination_rules(self):
        other = "https://other.invalid"
        self.routes.update({LIST+"1": [response(302, Location=other+"/private")],
                            other+"/robots.txt": [response(body="User-agent: *\nDisallow: /private")]})
        report = self.run_source()
        self.assertEqual(report["stop"], "robots_denied")
        self.assertNotIn(other+"/private", self.calls)

    def test_throttled_retry_and_crawl_delay(self):
        self.routes[ROBOTS] = [response(body="User-agent: *\nCrawl-delay: 4\nAllow: /")]
        self.routes[LIST+"1"] = [response(429, **{"Retry-After": "12"}), response(410)]
        report = self.run_source()
        self.assertEqual(report["stop"], "http_410")
        waits = [call.args[0] for call in self.sleep.call_args_list]
        self.assertTrue(any(3 < seconds <= 4 for seconds in waits))
        self.assertTrue(any(11 < seconds <= 12 for seconds in waits))
        with patch.object(crawl.time, "time", return_value=0):
            self.assertEqual(crawl.retry_after_seconds("Thu, 01 Jan 1970 00:00:12 GMT"), 12)

    def test_static_listing_extraction_counts(self):
        self.source.update(max_pages=1, list_url_template=LIST)
        self.routes.update({LIST: [listing("a", "b", "c")], ARTICLE+"a": [response(body="Only text")],
                            ARTICLE+"b": [response(body="<h1>B</h1>x")], ARTICLE+"c": [response(404)]})
        report = self.run_source()
        self.assertEqual(report["stop"], "max_pages")
        for key in ["missing_title_or_body", "too_short", "article_failed_http_404"]:
            self.assertEqual(report["counts"][key], 1)

    def test_zero_limit_never_requests(self):
        self.assertEqual(self.run_source(0)["stop"], "limit")
        self.assertFalse(self.calls)

    def test_one_empty_page_after_fifty_links(self):
        self.routes.update({LIST+"1": [listing(*range(50))], LIST+"2": [listing()],
                            LIST+"3": [listing(50)], LIST+"4": [response(410)]})
        fetcher = crawl.PoliteFetcher("test", 0, 1, 2)
        self.addCleanup(fetcher.session.close)
        urls = list(crawl.discover(fetcher, self.source))
        self.assertEqual(urls, [ARTICLE + str(i) for i in range(51)])
        self.assertEqual(fetcher.stats.stop, "http_410")

    def test_long_retry_after_defers_source(self):
        self.routes[LIST+"1"] = [response(503, **{"Retry-After": "3600"})]
        report = self.run_source()
        self.assertEqual(report["stop"], "server_cooldown")
        self.assertEqual(self.calls, [ROBOTS, LIST+"1"])
