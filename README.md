# UAS Information Retrieval A || Kelompok 13
# Mini Search Engine Informasi Kesehatan: Modul Crawler

Crawler multi-sumber yang patuh `robots.txt` dan menerapkan politeness
(jeda antar request, retry dengan backoff, User-Agent yang mencantumkan kontak).

## Instalasi
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Sebelum menjalankan
1. Periksa `user_agent` di `config/sources.yaml`. Identitas default menunjuk ke repositori proyek.
2. Periksa robots dan dasar penggunaan pada catatan sumber di `docs/PROJECT_STATUS.md`. Simpan raw, cache, dan snapshot teks lengkap di lingkungan internal kelompok.

## Menjalankan
```bash
python scripts/crawl.py --source rskemenkes_surabaya --limit 3   # uji dulu
python scripts/crawl.py --source keslan_kemenkes --limit 5       # uji termasuk halaman daftar kedua
python scripts/crawl.py --source sardjito --limit 125            # batch sitemap resmi
python scripts/crawl.py --source kemkes_tips                    # RSS Tips Kesehatan
python scripts/crawl.py --source who_indonesia --limit 5        # uji berita dan cerita feature
python scripts/crawl.py --source rskemenkes_surabaya             # penuh
python scripts/crawl.py --all                                    # semua sumber
```
Hasil: `data/raw/<sumber>.jsonl` (satu artikel per baris). HTML mentah di-cache di
`data/raw_html/<sumber>/` sehingga perbaikan selector tidak perlu mengunduh ulang.
Proses dapat dilanjutkan (resume) bila terhenti.

### Diagnostik dan pagination

`start_page` menentukan nomor atau offset pertama. `page_step` bernilai 1 secara
default. `max_pages` menghitung halaman daftar, sedangkan `--limit` menghitung
artikel baru yang tersimpan per sumber. WHO menggunakan satu URL daftar statis.
Secara default crawler mentoleransi satu halaman tanpa kemajuan dan berhenti
setelah dua halaman demikian berturut-turut (`max_stalled_pages` per sumber).
Perolehan URL baru mereset hitungan ini, termasuk URL yang kemudian dilewati saat resume.

Setiap run menghasilkan `data/crawl_reports/<sumber>-<waktu UTC>.json` dan
ringkasan di terminal. Direktori laporan dapat diatur melalui `defaults.report_dir`.
Periksa `stop` lalu `pages` untuk mengetahui URL daftar, nomor/offset, dan hasil
setiap halaman. `new_links`, `repeated_links` dan `no_matches` membedakan hasil
pencocokan tautan. Halaman dengan 404, kegagalan jaringan, atau 5xx setelah
retry menggunakan toleransi halaman macet. HTTP 410 atau penolakan daftar
menghentikan discovery langsung. `max_pages` menandai batas konfigurasi.

`counts` mencatat halaman berhasil/gagal, link cocok/tidak cocok, URL unik,
resume, cache, unduhan, kegagalan artikel berdasarkan alasan, kegagalan
ekstraksi, judul/isi kosong, teks terlalu pendek, dan artikel tersimpan. Counter
yang tidak muncul bernilai nol. URL unik dihitung dari seluruh halaman yang
sudah dibaca sehingga jumlahnya bisa melebihi jumlah artikel yang diproses saat
mencapai limit. `responses` merinci status per percobaan HTTP untuk robots, daftar,
dan artikel. Pemeriksaan relevansi dan duplikasi isi masuk tahap validasi korpus.

Jalankan pengujian offline dari root repository setelah instalasi dependensi:

```bash
python -m unittest discover -s tests -v
```

Daftar Ditjen Keslan memakai offset 0, 4, 8, dan seterusnya. Konfigurasi WHO
Indonesia mengambil tautan berita dan cerita feature yang tampil di halaman
Berita. Periksa relevansi artikel WHO dan ketentuan penggunaan konten setiap
sumber sebelum menetapkan korpus final.

## Menambah sumber baru
Salin satu blok di `config/sources.yaml` lalu ubah `list_url_template`,
`article_url_regex`, selector, dan `license_note`. Gunakan `article_link_selector` untuk membatasi discovery HTML pada tautan kartu artikel. Discovery XML mendukung `list_format: sitemap` untuk URL-set dan `list_format: rss` untuk feed RSS. Sardjito memakai sitemap yang diumumkan pada robots, dengan filter slug sebagai seleksi awal. Periksa hasil dengan `--limit 3`.

## Field keluaran
`id, url, source, title, date_published, author, date_reviewed, meta_description,
keywords, text, references, license_note, crawled_at`

## Etika data
- Crawling hanya untuk sumber yang robots.txt-nya mengizinkan.
- Data mentah tidak di-commit; bagikan skrip dan daftar URL saja.
- Cantumkan sumber dan lisensi pada laporan.
