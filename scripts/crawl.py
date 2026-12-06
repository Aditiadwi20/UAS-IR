"""Crawler multi-sumber yang patuh robots.txt dan sopan (politeness).

Contoh:
  python scripts/crawl.py --source rskemenkes_surabaya --limit 3     # uji dulu
  python scripts/crawl.py --source rskemenkes_surabaya               # penuh
  python scripts/crawl.py --all
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import re
import time
from collections import Counter
from dataclasses import dataclass, field
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urldefrag, urljoin, urlparse
from urllib.robotparser import RobotFileParser

import requests
import yaml
from bs4 import BeautifulSoup

log = logging.getLogger("crawler")

MONTHS = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "mei": 5, "may": 5, "jun": 6,
          "jul": 7, "agu": 8, "agt": 8, "aug": 8, "sep": 9, "okt": 10, "oct": 10,
          "nov": 11, "des": 12, "dec": 12}
DATE_RE = re.compile(r"\b(\d{1,2})\s+([A-Za-z]{3,9})\s+(\d{4})\b")


# ---------------------------------------------------------------- fetching
@dataclass
class CrawlStats:
    counts: Counter = field(default_factory=Counter)
    responses: Counter = field(default_factory=Counter)
    pages: list = field(default_factory=list)
    stop: str = "max_pages"


def retry_after_seconds(value):
    if not value:
        return 0
    if value.isascii() and value.isdigit():
        return int(value)
    try:
        return max(0, parsedate_to_datetime(value).timestamp() - time.time())
    except (ValueError, TypeError, OverflowError):
        return 0


class FetchFailure(Exception):
    def __init__(self, reason, url):
        super().__init__(f"{reason}: {url}")
        self.reason = reason


class PoliteFetcher:
    def __init__(self, user_agent, delay, timeout, retries, stats=None):
        if retries < 1:
            raise ValueError("retries harus positif")
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": user_agent})
        self.user_agent, self.delay = user_agent, delay
        self.timeout, self.retries = timeout, retries
        self.stats = stats or CrawlStats()
        self._robots = {}
        self._next_request = {}
        self._last = {}

    def _request(self, url, origin, delay, stage):
        for attempt in range(1, self.retries + 1):
            ready = max(self._next_request.get(origin, 0), self._last.get(origin, 0) + delay)
            wait = ready - time.monotonic()
            # Defer long server cooldowns to a later run.
            if self._next_request.get(origin, 0) - time.monotonic() > 60:
                raise FetchFailure("server_cooldown", url)
            if wait > 0:
                time.sleep(wait)
            self._last[origin] = time.monotonic()
            try:
                response = self.session.get(url, timeout=self.timeout, allow_redirects=False)
            except requests.RequestException:
                reason = "network_error"
                retry_after = 0
            else:
                status = response.status_code
                self.stats.responses[f"{stage}:{status}"] += 1
                if status != 429 and not 500 <= status <= 599:
                    return response
                reason = f"http_{status}"
                retry_after = retry_after_seconds(response.headers.get("Retry-After"))
            self._next_request[origin] = time.monotonic() + max(3 * attempt, retry_after)
            log.warning("%s %s attempt=%d/%d", reason, url, attempt, self.retries)
            if reason == "network_error":
                self.stats.responses[f"{stage}:network_error"] += 1
        raise FetchFailure(reason, url)

    def _rules(self, origin):
        if origin not in self._robots:
            url = origin + "/robots.txt"
            rp = RobotFileParser()
            try:
                response = self._request(url, origin, self.delay, "robots")
                if response.status_code == 200:
                    rp.parse(response.text.splitlines())
                elif response.status_code == 404:
                    rp.allow_all = True
                else:
                    raise FetchFailure(f"http_{response.status_code}", url)
            except FetchFailure as exc:
                self._robots[origin] = FetchFailure("robots_" + exc.reason, url)
            else:
                self._robots[origin] = rp
        rules = self._robots[origin]
        if isinstance(rules, FetchFailure):
            raise rules
        return rules

    def fetch(self, url, stage):
        visited = set()
        while url not in visited and len(visited) < 6:
            visited.add(url)
            parsed = urlparse(url)
            if parsed.scheme not in ("http", "https") or not parsed.netloc:
                raise FetchFailure("invalid_redirect", url)
            origin = f"{parsed.scheme}://{parsed.netloc}"
            rules = self._rules(origin)
            if not rules.can_fetch(self.user_agent, url):
                raise FetchFailure("robots_denied", url)
            delay = max(self.delay, rules.crawl_delay(self.user_agent) or 0)
            response = self._request(url, origin, delay, stage)
            if response.is_redirect:
                url = urldefrag(urljoin(url, response.headers["Location"]))[0]
                continue
            if response.status_code != 200:
                raise FetchFailure(f"http_{response.status_code}", url)
            response.encoding = response.encoding or response.apparent_encoding
            return response.text, url
        raise FetchFailure("redirect_loop_or_limit", url)


def discover(fetcher, src):
    """Yield unique URLs; keep per-page evidence even when --limit stops iteration."""
    stats = fetcher.stats
    pattern = re.compile(src["article_url_regex"])
    path_pattern = re.compile(src.get("discovery_path_regex", ".*"))
    seen = set()
    start = src.get("start_page", 1)
    step = src.get("page_step", 1)
    maximum = src.get("max_pages", 50)
    patience = src.get("max_stalled_pages", 2)
    if min(step, maximum, patience) < 1 or start < 0:
        raise ValueError("Konfigurasi pagination tidak valid")
    stalled = 0
    stats.counts["pages_planned"] = maximum
    for i in range(maximum):
        page = start + i * step
        url = src["list_url_template"].format(page=page)
        entry = {"page": page, "url": url}
        stats.pages.append(entry)
        try:
            html, final_url = fetcher.fetch(url, "list")
        except FetchFailure as exc:
            reason = exc.reason
            stats.counts["pages_failed"] += 1
            entry["result"] = reason
            if reason not in ("network_error", "http_404") and not reason.startswith("http_5"):
                stats.stop = reason
                break
        else:
            stats.counts["pages_ok"] += 1
            new = []
            matches = 0
            list_format = src.get("list_format")
            if list_format in ("sitemap", "rss"):
                xml = BeautifulSoup(html, "xml")
                selector = "url > loc" if list_format == "sitemap" else "item > link"
                links = (loc.get_text(strip=True) for loc in xml.select(selector))
            else:
                soup = BeautifulSoup(html, "lxml")
                links = (link["href"] for link in soup.select(src.get("article_link_selector", "a[href]")))
            for link in links:
                candidate = urldefrag(urljoin(final_url, link))[0]
                if not pattern.match(candidate) or not path_pattern.search(urlparse(candidate).path):
                    stats.counts["links_unmatched"] += 1
                    continue
                matches += 1
                if candidate not in seen:
                    seen.add(candidate)
                    new.append(candidate)
            stats.counts["links_matched"] += matches
            stats.counts["urls_unique"] += len(new)
            reason = "new_links" if new else ("repeated_links" if matches else "no_matches")
            entry.update(result=reason, matched=matches, new=len(new), article_urls=new)
            if new:
                stalled = 0
                yield from new
                continue
        stalled += 1
        if stalled >= patience:
            stats.stop = "stalled_pages"
            break


# ------------------------------------------------------------- extraction
def parse_date(strings) -> str | None:
    for s in strings:
        m = DATE_RE.search(s)
        if m and m.group(2)[:3].lower() in MONTHS:
            d, mon, y = int(m.group(1)), MONTHS[m.group(2)[:3].lower()], int(m.group(3))
            return f"{y:04d}-{mon:02d}-{d:02d}"
    return None


def labeled_value(soup: BeautifulSoup, label: str) -> str | None:
    """Ambil teks setelah node yang memuat label (mis. 'Penulis Medis')."""
    node = soup.find(string=re.compile(re.escape(label)))
    if not node:
        return None
    inline = node.strip()
    if ":" in inline and inline.split(":", 1)[1].strip():
        return inline.split(":", 1)[1].strip()
    for s in node.find_all_next(string=True, limit=6):
        s = s.strip(" :\n\t")
        if s and label not in s:
            return s
    return None


def meta(soup: BeautifulSoup, key: str) -> str | None:
    tag = soup.find("meta", attrs={"name": key}) or soup.find("meta", attrs={"property": key})
    return tag["content"].strip() if tag and tag.get("content") else None


class MissingArticleBody(ValueError):
    pass


def publication_metadata(soup, src):
    date_element = soup.select_one(src["date_selector"]) if src.get("date_selector") else None
    author_element = soup.select_one(src["author_selector"]) if src.get("author_selector") else None
    published = parse_date([date_element.get_text(" ", strip=True)]) if date_element else None
    author = author_element.get_text(" ", strip=True) if author_element else None
    return published, author or None


def extract(html: str, url: str, src: dict) -> dict:
    soup = BeautifulSoup(html, "lxml")
    h1 = soup.select_one(src.get("title_selector", "h1"))
    title = h1.get_text(" ", strip=True) if h1 else meta(soup, "og:title")

    date, author = publication_metadata(soup, src)
    if date is None and h1:
        date = parse_date(s.strip() for s in h1.find_all_next(string=True, limit=15))
    labels = src.get("labels", {})
    if author is None and "author" in labels:
        author = labeled_value(soup, labels["author"])
    reviewed_raw = labeled_value(soup, labels["reviewed"]) if "reviewed" in labels else None

    node = None
    for sel in src.get("content_selectors", []):
        node = soup.select_one(sel)
        if node:
            break
    if node is None and src.get("require_article_body"):
        raise MissingArticleBody("Selector isi artikel tidak ditemukan")
    node = node or soup.body or soup
    for sel in src.get("remove_selectors", []):
        for t in node.select(sel):
            t.decompose()

    lines = [re.sub(r"\s+", " ", l).strip() for l in node.get_text("\n").splitlines()]
    lines = [l for l in lines if l]

    refs: list[str] = []
    ref_re = re.compile(src["references_heading"]) if src.get("references_heading") else None
    if ref_re:
        for i, l in enumerate(lines):
            if ref_re.match(l):
                refs, lines = lines[i + 1:], lines[:i]
                break

    drops = [re.compile(p) for p in src.get("drop_line_patterns", [])]
    lines = [l for l in lines if not any(p.search(l) for p in drops)]
    if title and lines and lines[0] == title:
        lines = lines[1:]

    return {
        "id": hashlib.sha1(url.encode()).hexdigest()[:12],
        "url": url,
        "source": src["_name"],
        "title": title,
        "date_published": date,
        "author": author,
        "date_reviewed": parse_date([reviewed_raw]) if reviewed_raw else None,
        "meta_description": meta(soup, "description"),
        "keywords": meta(soup, "keywords"),
        "text": "\n".join(lines),
        "references": refs,
        "license_note": src.get("license_note", ""),
        "crawled_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


# -------------------------------------------------------------------- main
def resume_key(url, src):
    if src.get("equivalent_www_host"):
        parsed = urlparse(url)
        return parsed._replace(netloc=parsed.netloc.removeprefix("www.")).geturl()
    return url


def crawl_source(name: str, cfg: dict, limit: int | None) -> None:
    d = cfg["defaults"]
    src = {**cfg["sources"][name], "_name": name}
    stats = CrawlStats()
    c = stats.counts
    fetcher = PoliteFetcher(d["user_agent"], d["delay_seconds"], d["timeout"], d["retries"], stats)
    out = Path(d["out_dir"]) / f"{name}.jsonl"
    cache = Path(d["html_cache_dir"]) / name
    reports = Path(d.get("report_dir", out.parent.parent / "crawl_reports"))
    reports.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    cache.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    report = reports / f"{name}-{stamp}.json"
    done = set()
    try:
        if out.exists():
            with out.open(encoding="utf-8") as existing:
                done = {resume_key(json.loads(line)["url"], src) for line in existing if line.strip()}
        c["existing_urls"] = len(done)
        if limit == 0:
            stats.stop = "limit"
            return
        with out.open("a", encoding="utf-8") as f:
            for url in discover(fetcher, src):
                key = resume_key(url, src)
                if key in done:
                    c["resume_skipped"] += 1
                    continue
                cache_file = cache / f"{hashlib.sha1(url.encode()).hexdigest()[:12]}.html"
                if cache_file.exists():
                    html = cache_file.read_text(encoding="utf-8")
                    c["cache_hits"] += 1
                else:
                    try:
                        html, _ = fetcher.fetch(url, "article")
                    except FetchFailure as exc:
                        c["article_failed_" + exc.reason] += 1
                        log.warning("%s", exc)
                        if exc.reason in ("http_429", "server_cooldown") or exc.reason.startswith("robots_http_"):
                            stats.stop = exc.reason
                            break
                        continue
                    cache_file.write_text(html, encoding="utf-8")
                    c["downloaded"] += 1
                try:
                    rec = extract(html, url, src)
                except MissingArticleBody as exc:
                    c["extraction_errors"] += 1
                    log.warning("Ekstraksi dilewati: %s (%s)", url, exc)
                    continue
                except Exception:
                    c["extraction_errors"] += 1
                    log.exception("Ekstraksi gagal: %s", url)
                    raise
                if not rec["title"] or not rec["text"]:
                    c["missing_title_or_body"] += 1
                    continue
                if len(rec["text"]) < d["min_chars"]:
                    c["too_short"] += 1
                    continue
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
                done.add(key)
                c["saved"] += 1
                if limit is not None and c["saved"] >= limit:
                    stats.stop = "limit"
                    break
    except BaseException as exc:
        stats.stop = f"interrupted_{type(exc).__name__}"
        raise
    finally:
        fetcher.session.close()
        summary = {"source": name, "limit": limit, "stop": stats.stop, "counts": dict(c),
                   "responses": dict(stats.responses), "pages": stats.pages}
        report.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
        log.info("[%s] stop=%s counts=%s report=%s", name, stats.stop, dict(c), report)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config/sources.yaml")
    ap.add_argument("--source", help="nama sumber di sources.yaml")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--limit", type=int, help="maks artikel baru per sumber (untuk uji)")
    args = ap.parse_args()
    if args.limit is not None and args.limit < 0:
        ap.error("--limit harus nol atau positif")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    cfg = yaml.safe_load(Path(args.config).read_text(encoding="utf-8"))
    names = list(cfg["sources"]) if args.all else [args.source]
    if not names or names == [None]:
        ap.error("pilih --source NAMA atau --all")
    for n in names:
        crawl_source(n, cfg, args.limit)


if __name__ == "__main__":
    main()
