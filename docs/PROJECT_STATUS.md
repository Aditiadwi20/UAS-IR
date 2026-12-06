# Status proyek per 6 Desember 2026

## A2 · Ekspansi korpus · REVIEW

### Audit laporan batch awal

| Sumber | URL baru per discovery | Tersimpan baru | Penyebab berhenti dan sisa URL |
|---|---:|---:|---|
| Ditjen Keslan | 48 | 40 | `stop=limit`, batas batch 40. Lima URL dilewati karena resume dan tiga URL sudah terhitung pada halaman terakhir sebelum unduhan terhenti. `max_pages=1000` tidak tercapai. Semua 12 halaman dan 40 respons artikel berstatus 200. Offset 0–44 dengan langkah 4 memberi empat URL baru per halaman. |
| RSUP Sardjito | 12 | 12 | `stop=limit` pada 12. Konfigurasi saat itu menetapkan satu halaman kategori dan seluruh 12 URL tersimpan. Semua respons daftar dan artikel berstatus 200. Kebijakan situs membatasi query pagination. |
| RS Kemenkes Surabaya | 94 | 0 | Halaman 9–10 tidak memberi URL yang cocok dan memicu `stalled_pages`. Semua URL sudah tersimpan. |
| WHO / Ayo Sehat | — | — | Laporan batch awal tidak memuat run kedua sumber. Lima rekaman WHO sudah ada di raw. |

Masih ada URL Keslan di luar rentang yang diperiksa. Laporan awal menyimpan jumlah per halaman sehingga tidak mencantumkan identitas tepat tiga URL yang tertunda. Rancangan Tahap B tersedia untuk review sambil ekspansi berjalan. [Rancangan retrieval](RETRIEVAL_DESIGN.md)

### Batch ekspansi yang sudah selesai

| Batch | URL unik ditemukan | Artikel baru tersimpan | Catatan |
|---|---:|---:|---|
| Keslan 1 | 208 | 160 | Sampai offset 208. Offset 56 gagal setelah retry, 52 halaman berhasil, dan 45 URL dilewati melalui resume. |
| Keslan 2 | 352 | 146 | 88 halaman berhasil. Offset 352 dan 356 gagal setelah retry, sehingga run berhenti dengan `stalled_pages` sebelum limit 160. Satu artikel gagal diambil. |
| Sardjito 1 | 430 | 125 | Sitemap memuat 1.783 lokasi. Filter awal memilih 430 URL. Delapan URL lama dilewati lewat resume lintas alias host dan tiga unduhan gagal validasi isi. |
| Sardjito 2 | 430 | 125 | Sitemap yang sama. 133 URL dilewati lewat resume, tiga HTML dipakai kembali, dan 27 isi berada di bawah ambang atau kehilangan judul/isi terpakai. Target 250 tambahan tercapai. |
| Tips Kesehatan Kemenkes | 7 | 7 | Seluruh tautan pada feed RSS tersimpan. |
| RSUD Kota Yogyakarta | 64 | 29 | Seluruh URL diunduh. Pemeriksaan cache pada 35 penolakan menemukan judul tetapi badan teks kosong. |
| Dinkes Kota Yogyakarta | 69 | 68 | 35 halaman berhasil dibaca. Satu kandidat berada di bawah ambang panjang. |
| Dinkes DKI Jakarta | 101 | 101 | 13 halaman berhasil dibaca. Dua halaman terakhir tidak menambah URL unik. |
| Dinkes Kota Palu | 67 | 36 | Seluruh URL yang lolos discovery diunduh. Sebanyak 31 badan artikel berada di bawah ambang panjang. |
| Dinkes Kulon Progo 1 | 251 | 235 | Limit 235 tercapai. Empat artikel merespons 404, satu kehilangan judul atau isi, dan sebelas URL yang telah ditemukan belum sempat diproses. |

### Verifikasi sebelum ekspansi

Batch awal setelah klarifikasi penggunaan akademik menambahkan 52 artikel mentah hingga raw berisi 156 artikel. Crawler menggunakan identitas proyek dan jeda bawaan dua detik per origin. Laporan run tersedia lokal di `data/crawl_reports/`.

| Sumber | Hasil dan dasar penggunaan |
|---|---|
| Ditjen Keslan | Robots sempat timeout, kemudian merespons HTTP 404 saat pemeriksaan batch. Crawler menggunakan kebijakan 404 A1 dan membaca 12 halaman daftar. Batch menambah 40 artikel hingga total 45. Penggunaan internal mengacu pada Pasal 44. Lisensi penggunaan ulang belum terverifikasi. [Arsip Keslan](https://keslan.kemkes.go.id/Artikel/index/0) |
| RSUP Sardjito | Robots HTTP 200. Crawler awal membaca halaman kategori pertama dan menambah 12 artikel. Pagination query dibatasi. Untuk ekspansi gunakan sitemap yang diumumkan di robots. Tautan syarat penggunaan dari footer memberi HTTP 404. Penggunaan internal mengacu pada Pasal 44. Lisensi penggunaan ulang belum terverifikasi. [Kategori](https://www.sardjito.go.id/artikel?category=informasi-kesehatan) · [Robots](https://www.sardjito.go.id/robots.txt) · [Sitemap](https://sardjito.go.id/sitemap.xml) |
| RS Kemenkes Surabaya | Robots HTTP 200 menyatakan search=yes, ai-train=no dan use=reference. Discovery menemukan 94 URL unik dalam 10 halaman daftar. Semuanya sudah ada dalam raw. [Robots](https://rskemenkessurabaya.go.id/robots.txt) |
| Ayo Sehat | Pemeriksaan ulang saat ekspansi memberi 404 pada robots dan “Situs Maintenance” pada beranda. Koleksi tertunda. [Beranda](https://ayosehat.kemkes.go.id/) |
| WHO Indonesia | Lima rekaman lama tersedia. Ketentuan situs memperbolehkan penggunaan kutipan untuk penelitian dan mensyaratkan izin untuk reproduksi bagian substansial situs. Kelompok belum memperluas koleksi WHO. [Ketentuan WHO](https://www.who.int/about/policies/terms-of-use) |
| Tips Kesehatan Kemenkes | Robots HTTP 404. RSS resmi memuat tujuh tautan artikel dan ketujuhnya berhasil diunduh. Penggunaan internal mengacu pada Pasal 44. Lisensi penggunaan ulang belum terverifikasi. [Daftar RSS](https://kemkes.go.id/id/rss/all) |
| Dinkes DKI Jakarta | Robots HTTP 200 mengizinkan akses. Arsip Artikel memakai nomor halaman dan tautan dari kartu artikel. Penggunaan internal mengacu pada Pasal 44. Lisensi penggunaan ulang belum terverifikasi. [Arsip artikel](https://dinkes.jakarta.go.id/berita/kategori/artikel) · [Robots](https://dinkes.jakarta.go.id/robots.txt) |
| Dinkes Kota Yogyakarta | Robots HTTP 404. Nomor halaman 1 dan 2 menghasilkan tautan yang berbeda. Filter discovery melewatkan buletin surveilans dan pengumuman. Penggunaan internal mengacu pada Pasal 44. Lisensi penggunaan ulang belum terverifikasi. [Arsip artikel](https://kesehatan.jogjakota.go.id/artikel/index/) |
| RSUD Kota Yogyakarta | Robots HTTP 404. Arsip edukasi menampilkan 64 entri dan offset 0, 4 hingga 60. Isi sampel terverifikasi pada `.post-content-container`. Penggunaan internal mengacu pada Pasal 44. Lisensi penggunaan ulang belum terverifikasi. [Arsip edukasi](https://rumahsakitjogja.jogjakota.go.id/kabar/edukasi_kesehatan) |
| Dinkes Kota Palu | Robots HTTP 200, dengan larangan jalur API. Discovery memakai arsip artikel HTML bernomor halaman. Pola slug menyaring tarif, peraturan dan pengumuman. Lisensi penggunaan ulang belum terverifikasi. [Arsip artikel](https://dinkes.palukota.go.id/artikel) · [Robots](https://dinkes.palukota.go.id/robots.txt) |
| Dinkes Kulon Progo | Robots HTTP 200 mengizinkan crawler proyek pada arsip publik. Crawler mengikuti nomor halaman yang ditampilkan di arsip topik kesehatan dan memilih kartu artikel. Lisensi penggunaan ulang belum terverifikasi. [Arsip topik](https://dinkes.kulonprogokab.go.id/publikasi/berita?page=14&topic=6c486e54bc17a7d640f0eaffc92d8a2cdb7634e4c90fef801339a8948461d984) · [Robots](https://dinkes.kulonprogokab.go.id/robots.txt) |
| Promkes RS Mohammad Hoesin | Robots mengizinkan akses. Sebagian besar materi adalah PDF. Lima kartu artikel memakai satu URL detail kosong yang menghasilkan HTTP 500. Kanal ini belum dipakai untuk koleksi HTML. [Promkes](https://www.rsmh.co.id/promkes) |

### Batch susulan

| Sumber | URL unik pada run | Baru tersimpan | Stop | Halaman gagal | Resume dilewati |
|---|---:|---:|---|---:|---:|
| Ditjen Keslan | 0 | 0 | robots_network_error | 1 | 0 |
| Dinkes Kulon Progo | 317 | 74 | stalled_pages | 0 | 235 |

## A3 · Persiapan snapshot · REVIEW

Snapshot terbaru candidate-0f8c1a77e080 memuat 1.198 artikel bersih dari 1.262 artikel mentah. Selisih terhadap target 1.200 adalah 2 artikel. Build ulang dengan `python scripts/prepare_corpus.py`. Keluaran lokal ada di `data/processed/candidate-0f8c1a77e080/`. Input, hash snapshot, ID dan isi unik diperiksa ulang secara langsung.

| Sumber | Mentah | Kandidat bersih |
|---|---:|---:|
| Dinkes DKI Jakarta | 101 | 98 |
| Dinkes Kulon Progo | 309 | 305 |
| Dinkes Kota Palu | 36 | 36 |
| Dinkes Kota Yogyakarta | 68 | 63 |
| Tips Kesehatan Kemenkes | 7 | 7 |
| Ditjen Keslan | 351 | 350 |
| RS Kemenkes Surabaya | 94 | 89 |
| RSUD Kota Yogyakarta | 29 | 28 |
| RSUP Sardjito | 262 | 220 |
| WHO Indonesia | 5 | 2 |
| **Total** | **1262** | **1198** |

Manifest mencatat 64 eksklusi, 1 pasangan serupa untuk review, serta metadata publikasi dan atribusi yang dilengkapi dari cache. Cleaning memisahkan badan artikel dan konten navigasi. Deduplikasi memeriksa URL, ID, hash teks dan urutan token, lalu menyisihkan variasi yang telah dikonfirmasi dari review isi. Snapshot tetap berstatus kandidat hingga review editorial dan privasi. Data teks lengkap dan cache tersimpan lokal.

## Riwayat A1 · Perbaikan crawler

**6 Desember 2026 · REVIEW.** Implementasi dan pengujian offline selesai. Pengumpulan data dari situs asli menunggu review pengguna.

## Hasil investigasi

Versi awal langsung berhenti ketika fetch daftar gagal atau ketika halaman mengandung nol URL baru. Kondisi kedua menyatukan halaman kosong, perubahan pola tautan, dan tautan yang sudah ditemukan. Pada fixture dengan 50 URL di halaman pertama, halaman kedua kosong dan satu URL baru di halaman ketiga, discovery dari Git HEAD menghasilkan 50 URL. Crawler A1 menemukan 51. Bukti ini menjelaskan satu mekanisme penghentian dini. Percobaan kelompok yang dahulu menghasilkan sekitar 50 artikel belum memiliki log untuk mengidentifikasi penyebab pastinya. Limit CLI, resume, filter panjang dan batas halaman dapat memengaruhi jumlah tersimpan secara terpisah.

## Bukti verifikasi

- Sembilan tes lulus dengan HTTP simulasi dan direktori sementara. Cakupan meliputi nomor halaman dan offset, celah setelah 50 URL, halaman berulang, kegagalan sementara, penghentian karena limit, resume, cache, validasi ekstraksi, robots, redirect dan cooldown.
- CLI lama tetap menerima `--source`, `--all`, `--config` dan `--limit`. Pengujian `--all --limit 0` dengan path sementara menghasilkan tiga laporan diagnostik tanpa mengambil halaman.
- Replay ekstraksi membaca 104 HTML lokal (Surabaya 94, Keslan 5, WHO Indonesia 5). Semua menghasilkan skema dan ID yang cocok, judul terisi dan panjang isi minimal 300 karakter. Pada Keslan dan WHO, semua field selain waktu crawl cocok dengan JSONL. Pada Surabaya, perbandingan per field menemukan 47 selisih teks dan 47 selisih referensi. Perbandingan berpasangan ekstraktor Git HEAD dan A1 pada seluruh cache Surabaya menghasilkan keluaran identik selain waktu crawl. Asal perbedaan terhadap data tersimpan masih perlu ditinjau saat validasi korpus.
- Hash SHA-256 ketiga JSONL tetap sama dengan sebelum implementasi. Uji menulis artikel dan laporan hanya pada direktori sementara.

Jalankan `python -m unittest discover -s tests -v` dari root checkout setelah memasang dependensi README. Untuk interpretasi laporan, lihat [README](../README.md). Untuk batas akses dan kriteria penghentian, lihat [keputusan teknis](DECISIONS.md). Status pekerjaan lanjutan ada di [TASKS](TASKS.md).
