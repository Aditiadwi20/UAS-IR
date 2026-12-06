"""Bangun snapshot lokal dari JSONL dan cache HTML. Jalankan dari root repo."""
import hashlib
import json
import re
import statistics
import unicodedata
from collections import Counter
from datetime import date
from itertools import combinations
from pathlib import Path
from urllib.parse import urlsplit

import yaml
from bs4 import BeautifulSoup

if __package__:
    from .crawl import publication_metadata
else:
    from crawl import publication_metadata


def digest(text):
    return hashlib.sha256(text.encode("utf8")).hexdigest()


SARDJITO_INSTITUTIONAL_TITLE = re.compile(
    r"\b(?:gen[e]?run|upacara|trofeo|kick.off|ziarah|pengajian|hari kesehatan nasional|"
    r"kerja\s*sama|pelantikan|akreditasi|fellowship|kunjungi|kunjungan|webinar|"
    r"workshop|talkshow|pengampuan|pelatihan|audit klinis|kapasitas etik|"
    r"award|jajaran|bakti|pengabdian masyarakat|benchmarking|penghargaan|"
    r"meriahkan|peringati|peringatan|penandatanganan|kemanusiaa?n|"
    r"perkuat (?:sinergi|layanan|respon)|peluncuran|konsolidasi|"
    r"hari (?:anak nasional|kanker anak internasional)|"
    r"resmikan gedung|mempererat kolaborasi|baksos|proctorship|"
    r"kirim plasma|luncurkan layanan)\b",
    re.IGNORECASE,
)

DINKES_ADMINISTRATIVE_TITLE = re.compile(
    r"\b(?:policy brief|buletin|tren mingguan|potensi hujan|"
    r"pertemuan ilmiah tahunan|modul pelatihan|kompetensi petugas|"
    r"panduan surveilans|jadwal kegiatan)\b",
    re.IGNORECASE,
)

REVIEWED_DUPLICATES = {
    "d5568b724938": "3d12753dc257",  # Puasa intermiten, republication lintas sumber.
    "f4f8110860e3": "c0196ef1dc78",  # Dua versi artikel hepatitis dari RSUD Jogja.
}


def summarize(values):
    if values:
        return dict(min=min(values), max=max(values), mean=statistics.mean(values),
                    median=statistics.median(values))
    return {}


def similar_pairs(records):
    shingles = {}
    for record in records:
        tokens = re.findall(r"\w+", record["text"].casefold())
        shingles[record["id"]] = set(zip(tokens, tokens[1:], tokens[2:], tokens[3:], tokens[4:]))
    pairs = []
    for (first, left), (second, right) in combinations(shingles.items(), 2):
        larger = max(len(left), len(right))
        if not larger or min(len(left), len(right)) / larger < 0.8:
            continue
        common = len(left & right)
        similarity = common / (len(left) + len(right) - common)
        if similarity >= 0.8:
            pairs.append(dict(ids=[first, second], jaccard=round(similarity, 4)))
    return pairs


def prepare():
    sources = yaml.safe_load(Path("config/sources.yaml").read_text(encoding="utf8"))["sources"]
    accepted, exclusions = [], []
    ids, urls, contents, normalized_contents = set(), set(), set(), {}
    terms, sources_raw, sources_clean, years = Counter(), Counter(), Counter(), Counter()
    token_counts = []
    input_hashes = {}
    metadata_enriched = Counter()
    for path in sorted(Path("data/raw").glob("*.jsonl")):
        data = path.read_bytes()
        input_hashes[path.as_posix()] = hashlib.sha256(data).hexdigest()
        for line in data.decode("utf8").splitlines():
            record = json.loads(line)
            source, uid = record["source"], record["id"]
            sources_raw[source] += 1
            parsed = urlsplit(record["url"])
            host = parsed.hostname
            if host and sources.get(source, {}).get("equivalent_www_host"):
                host = host.removeprefix("www.")
            canonical = (host, parsed.path.rstrip("/"), parsed.query)
            reason = None
            text = record["text"]
            if source == "rskemenkes_surabaya":
                cache = Path("data/raw_html") / source / (uid + ".html")
                body = BeautifulSoup(cache.read_bytes(), "lxml").select_one(".content-body") if cache.exists() else None
                if body is None:
                    reason = "missing_article_body"
                else:
                    for tag in body.select("script,style,button,form"):
                        tag.decompose()
                    text = body.get_text(" ", strip=True)
            text = " ".join(unicodedata.normalize("NFC", text).split())
            key = digest(text.casefold())
            tokens = re.findall(r"\w+", text.casefold())
            token_key = digest(" ".join(tokens)) if tokens else None
            duplicate_of = None
            if source not in sources or source != path.stem or not record["title"] or not re.fullmatch(sources[source]["article_url_regex"], record["url"]):
                reason = "invalid_metadata"
            elif source == "who_indonesia" and uid not in {"1d1b92514c22","fb34066742ae"}:
                reason = "review_institutional_news"
            elif uid in {'13e3af829843', '3a2a8e2e09d2', '069357d4d240', '16de6d75a032'}:
                reason = "institutional_or_service_promotion"
            elif source == "sardjito" and parsed.path == "/ubah-limbah-makanan-menjadi-produk-bernilai-ekonomi":
                reason = "outside_health_education_scope"
            elif source == "sardjito" and SARDJITO_INSTITUTIONAL_TITLE.search(record["title"]):
                reason = "review_institutional_news"
            elif source in ("dinkes_jakarta", "dinkes_yogyakarta") and DINKES_ADMINISTRATIVE_TITLE.search(record["title"]):
                reason = "outside_health_education_scope"
            elif len(text) < 300:
                reason = "short_body"
            elif uid in ids or canonical in urls or key in contents:
                reason = "duplicate"
            elif token_key in normalized_contents:
                reason = "duplicate_normalized_tokens"
                duplicate_of = normalized_contents[token_key]
            elif REVIEWED_DUPLICATES.get(uid) in ids:
                reason = "duplicate_reviewed"
                duplicate_of = REVIEWED_DUPLICATES[uid]
            elif re.search(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|(?<!\d)\d{16}(?!\d)", text):
                reason = "review_personal_identifier"
            if reason:
                exclusion = dict(id=uid, source=source, reason=reason)
                if duplicate_of:
                    exclusion["duplicate_of"] = duplicate_of
                exclusions.append(exclusion)
                continue
            ids.add(uid)
            urls.add(canonical)
            contents.add(key)
            if token_key:
                normalized_contents[token_key] = uid
            source_config = sources[source]
            if ((source_config.get("date_selector") and not record["date_published"])
                    or (source_config.get("author_selector") and not record["author"])):
                cache = Path("data/raw_html") / source / (uid + ".html")
                if cache.is_file():
                    published, author = publication_metadata(BeautifulSoup(cache.read_bytes(), "lxml"), source_config)
                    for field, value in (("date_published", published), ("author", author)):
                        if value and not record[field]:
                            record[field] = value
                            metadata_enriched[field] += 1
            for field in ["date_published", "date_reviewed"]:
                try:
                    if record[field]:
                        date.fromisoformat(record[field])
                except ValueError:
                    record[field] = None
            years[(record["date_published"] or "")[:4] or "unknown"] += 1
            accepted.append({**record, "text": text, "content_sha256":key})
            terms.update(tokens)
            token_counts.append(len(tokens))
            sources_clean[source] += 1
    if not accepted:
        raise ValueError("Tidak ada dokumen yang lolos")
    payload = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in accepted)
    version = "candidate-" + digest(payload)[:12]
    out = Path("data/processed") / version
    out.mkdir(parents=True, exist_ok=True)
    (out / "corpus.jsonl").write_bytes(payload.encode("utf8"))
    manifest = dict(version=version, sha256=digest(payload), raw=sources_raw, accepted=sources_clean,
                    input_hashes=input_hashes,
                    source_notes={name: sources[name]["license_note"] for name in sources_raw if name in sources},
                    metadata_enriched=metadata_enriched,
                    exclusions=exclusions, chars=summarize([len(r["text"]) for r in accepted]),
                    tokens=summarize(token_counts), vocabulary=len(terms), frequent_terms=terms.most_common(20),
                    years=years, missing={k:sum(not r[k] for r in accepted) for k in accepted[0]},
                    near_duplicates_for_review=similar_pairs(accepted))
    (out / "manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf8")
    print(version, dict(sources_clean), Counter(r["reason"] for r in exclusions))


if __name__ == "__main__":
    prepare()
