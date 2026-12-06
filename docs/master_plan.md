# PENGEMBANGAN FINAL PROJECT INFORMATION RETRIEVAL

## 1. Konteks proyek

Saya merupakan mahasiswa S1 Informatika yang sedang mengerjakan Final Project/EAS mata kuliah Information Retrieval secara berkelompok.

Repository proyek:

https://github.com/Aditiadwi20/UAS-IR

Topik proyek yang telah ditentukan:

**Pencarian Informasi Gizi dan Kesehatan dari Sumber Resmi**

Deskripsi topik berdasarkan panduan Final Project:

> Korpus artikel dari lembaga kesehatan resmi. Baseline leksikal dibandingkan dengan dense retrieval. Kelompok wajib membahas risiko informasi yang menyesatkan, menampilkan sumber pada setiap hasil, dan menyatakan bahwa sistem bukan pengganti saran tenaga kesehatan.

Tujuan proyek adalah membangun mini search engine yang dapat mencari artikel gizi dan kesehatan berdasarkan kueri pengguna, membandingkan efektivitas metode retrieval leksikal dengan dense retrieval, serta mengevaluasi hasil pencarian secara terukur.

Program awal telah dikembangkan oleh anggota kelompok saya. Oleh karena itu, jangan membangun ulang proyek dari awal apabila komponen yang tersedia masih dapat digunakan. Pertahankan fungsi, struktur, dan data yang sudah berjalan, kemudian lakukan pengembangan berdasarkan hasil pemeriksaan repository.

## 2. Ketentuan akademik

Pengembangan harus memperhatikan ketentuan berikut:

- Menggunakan Python 3.
- Source code disusun secara modular.
- Ukuran korpus disarankan sekitar 1.000–10.000 dokumen.
- Target internal kelompok adalah 1.200–1.500 dokumen unik dan bersih.
- Sumber artikel berasal dari lembaga kesehatan resmi.
- Data harus bersifat publik atau memiliki izin penggunaan yang sesuai.
- Crawling wajib mematuhi robots.txt dan prinsip politeness.
- Sumber dan lisensi data harus didokumentasikan.
- Korpus tidak boleh memuat data pribadi.
- Sistem memiliki pipeline preprocessing, indexing, retrieval, dan antarmuka pencarian.
- Membandingkan minimal satu baseline leksikal dengan dense retrieval.
- Menggunakan minimal 20 kueri evaluasi dengan relevance judgement.
- Menggunakan minimal dua metrik evaluasi perangkingan.
- Membahas efektivitas, efisiensi, analisis error, risiko bias, privasi, dan keamanan.
- Menampilkan sumber artikel, skor relevansi, dan hasil top-k pada antarmuka.
- Menampilkan disclaimer bahwa sistem bukan pengganti saran tenaga kesehatan.
- Menyediakan README, daftar dependensi, instruksi pengambilan data, konfigurasi, dan random seed untuk reprodusibilitas.

Apabila dokumen PANDUAN_FINAL_PROJECT_INFORMATION_RETRIEVAL.pdf tersedia dalam workspace, baca dan gunakan sebagai acuan utama.

## 3. Instruksi awal: audit repository

Sebelum melakukan perubahan, periksa seluruh struktur repository, termasuk source code, konfigurasi, dokumentasi, dependensi, dataset, dan artefak hasil pemrosesan.

File yang sebelumnya telah diperiksa antara lain:

- config/sources.yaml
- scripts/crawl.py
- data/raw/
- data/raw_html/

Jangan berasumsi bahwa struktur tersebut masih sama. Periksa kondisi aktual workspace terlebih dahulu.

Identifikasi:

1. Komponen program yang telah tersedia dan berfungsi.
2. Jumlah artikel mentah dari setiap sumber.
3. Jumlah dokumen setelah cleaning dan deduplikasi, apabila tersedia.
4. Format dan skema dataset.
5. Sumber website yang telah aktif.
6. Mekanisme discovery, pagination, fetching, extraction, cleaning, dan penyimpanan.
7. Komponen retrieval yang mungkin sudah dikembangkan.
8. Bug, konfigurasi yang tidak sesuai, dan kelemahan arsitektur.
9. Perubahan lokal anggota kelompok yang belum di-commit.

Jangan menghapus dataset lama, menimpa file yang tidak berkaitan, melakukan reset Git, atau mengubah arsitektur secara menyeluruh tanpa kebutuhan yang jelas.

Lanjutkan implementasi berdasarkan hasil audit, bukan hanya memberikan saran konseptual.

---

# FASE A: PENYEMPURNAAN PENGUMPULAN KORPUS

## 4. Kondisi crawler sebelumnya

Program awal telah memiliki crawler multisumber yang dikendalikan melalui config/sources.yaml.

Berdasarkan pemeriksaan sebelumnya, crawler memiliki kemampuan:

- Konfigurasi sumber melalui YAML.
- Pemeriksaan robots.txt.
- Jeda request sekitar dua detik.
- Retry dan backoff.
- Penyimpanan HTML cache.
- Resume crawling berdasarkan URL yang sudah tersimpan.
- Ekstraksi metadata dan isi artikel.
- Penyaringan teks dengan panjang minimum 300 karakter.
- Penyimpanan dalam format JSONL.

Sumber awal yang aktif:

https://rskemenkessurabaya.go.id/artikel-kesehatan

Konfigurasi sumber tersebut sebelumnya menggunakan pagination berupa:

- ?page=1
- ?page=2
- ?page=3

Pertahankan kompatibilitas dengan sumber yang telah berjalan.

## 5. Penambahan sumber artikel kesehatan resmi

Prioritaskan sumber berikut.

### A. Direktorat Jenderal Kesehatan Lanjutan Kementerian Kesehatan RI

Website:

https://keslan.kemkes.go.id/

Contoh halaman daftar:

https://keslan.kemkes.go.id/Artikel/index/1084

Contoh artikel:

https://keslan.kemkes.go.id/view_artikel/3092/hipertensi-dalam-masa-kehamilan

Robots.txt:

https://keslan.kemkes.go.id/robots.txt

Hasil observasi sebelumnya menunjukkan adanya arsip dengan offset hingga sekitar 3.096 dan halaman daftar yang memuat empat artikel. Hal ini menunjukkan potensi korpus yang besar, tetapi jumlah artikel unik yang dapat diambil belum terverifikasi.

Target awal: hingga 800 artikel tambahan yang memenuhi kriteria.

Perhatikan bahwa pagination website ini diduga menggunakan offset, bukan nomor halaman biasa:

- /Artikel/index/0
- /Artikel/index/4
- /Artikel/index/8
- /Artikel/index/12

Verifikasi mekanisme pagination aktual sebelum mengimplementasikannya.

### B. RSUP Dr. Sardjito Yogyakarta

Daftar artikel:

https://www.sardjito.go.id/artikel?category=informasi-kesehatan

Contoh artikel:

https://www.sardjito.go.id/bagaimana-tatalaksana-gizi-pada-anak-dengan-obesitas

Robots.txt:

https://www.sardjito.go.id/robots.txt

Observasi sebelumnya menunjukkan sekitar 345 konten dalam kategori Informasi Kesehatan. Verifikasi ulang jumlah, struktur halaman, dan mekanisme pagination.

Target awal: hingga 250 artikel tambahan.

Pastikan hanya artikel edukasi kesehatan yang dimasukkan, bukan berita kegiatan rumah sakit yang tidak relevan.

### C. Ayo Sehat Kementerian Kesehatan RI

Website:

https://ayosehat.kemkes.go.id/

Sitemap:

https://ayosehat.kemkes.go.id/sitemap

Robots.txt:

https://ayosehat.kemkes.go.id/robots.txt

Sumber ini relevan untuk topik gizi, stunting, kesehatan masyarakat, imunisasi, penyakit, dan pola hidup sehat.

Periksa apakah discovery lebih tepat dilakukan melalui sitemap, pagination, kategori artikel, atau mekanisme publik lain yang diizinkan.

Target awal: hingga 150 artikel tambahan.

### D. Sumber cadangan

Apabila ketiga sumber utama tidak mencukupi, pertimbangkan:

1. RSUP Dr. Mohammad Hoesin Palembang  
   https://www.rsmh.co.id/promkes

2. RSUP Dr. Hasan Sadikin Bandung  
   https://www.rshs.go.id/

3. WHO Indonesia  
   https://www.who.int/indonesia/id

4. MedlinePlus, National Library of Medicine  
   https://medlineplus.gov/xml.html

MedlinePlus menyediakan data kesehatan dalam format XML, tetapi mayoritas kontennya berbahasa Inggris. Jangan mencampurkan korpus bahasa Inggris dengan bahasa Indonesia secara langsung tanpa rancangan eksperimen multilingual yang jelas.

Prioritaskan korpus berbahasa Indonesia agar perbandingan BM25 dan dense retrieval tidak dipengaruhi perbedaan bahasa yang tidak direncanakan.

Seluruh sumber di atas merupakan kandidat berdasarkan observasi awal, bukan sumber yang telah dipastikan memiliki izin crawling atau distribusi ulang. Verifikasi akses, robots.txt, ketentuan penggunaan, lisensi, dan kualitas kontennya sebelum crawling massal.

Jangan menghasilkan data sintetis atau menduplikasi artikel hanya untuk memenuhi target jumlah korpus.

## 6. Pengembangan mekanisme pagination

Permasalahan penting adalah setiap website dapat menggunakan mekanisme pagination yang berbeda.

Crawler perlu mendukung sekurang-kurangnya:

- Page-number pagination.
- Offset-based pagination.
- Next-page link pagination, apabila diperlukan.
- Sitemap-based discovery, apabila tersedia dan diizinkan.

Untuk mendukung page-number dan offset pagination, pertimbangkan penambahan parameter konfigurasi:

```yaml
start_page: 0
page_step: 4
max_pages: 300
```

Contoh logika perulangan:

```python
start = src.get("start_page", 1)
step = src.get("page_step", 1)
max_pages = src.get("max_pages", 50)

for i in range(max_pages):
    page = start + (i * step)
    list_url = src["list_url_template"].format(page=page)
```

Pertahankan page_step bernilai 1 secara default agar kompatibel dengan konfigurasi lama.

Berikut draft awal konfigurasi Ditjen Kesehatan Lanjutan:

```yaml
kemenkes_keslan:
  description: "Artikel Ditjen Kesehatan Lanjutan Kemenkes RI"

  license_note: "Status izin penggunaan perlu diverifikasi"

  list_url_template: "https://keslan.kemkes.go.id/Artikel/index/{page}"

  start_page: 0
  page_step: 4
  max_pages: 300

  article_url_regex: '^https://keslan\.kemkes\.go\.id/view_artikel/\d+/[^/?#]+/?$'

  title_selector: "h1"

  content_selectors:
    - "article"
    - ".article-content"
    - ".post-content"
    - "main"

  remove_selectors:
    - "nav"
    - "footer"
    - "header"
    - "aside"
    - "script"
    - "style"
    - ".related"

  references_heading: '^\s*Referensi\s*:?\s*$'
```

Konfigurasi tersebut belum diuji secara langsung. Jangan menyalinnya tanpa memeriksa struktur HTML aktual.

Sesuaikan CSS selector, pola URL, dan pagination berdasarkan hasil inspeksi. Gunakan pendekatan yang dapat dikonfigurasi melalui YAML apabila memungkinkan, sehingga sumber berikutnya tidak selalu membutuhkan perubahan pada inti crawler.

Hindari overengineering. Implementasikan mekanisme pagination yang benar-benar diperlukan oleh sumber yang digunakan.

## 7. Investigasi crawler yang berhenti terlalu dini

Beberapa percobaan crawling sebelumnya hanya menghasilkan sekitar 50 artikel, meskipun website diperkirakan memiliki lebih banyak artikel.

Jangan langsung menyimpulkan bahwa penyebabnya adalah cleaning atau boilerplate removal.

Investigasi kemungkinan berikut:

- Batas max_pages atau argument --limit.
- Kesalahan perhitungan page number dan offset.
- URL halaman berikutnya tidak berubah.
- Pagination yang mengembalikan halaman pertama berulang kali.
- Pola article_url_regex terlalu ketat.
- URL artikel memiliki trailing slash, query parameter, atau domain berbeda.
- Halaman daftar gagal diakses.
- HTTP 403, 404, 429, atau 5xx.
- Redirect yang tidak diantisipasi.
- Artikel dimuat melalui JavaScript.
- Pagination menggunakan tombol load more.
- CSS selector yang gagal menemukan judul atau isi artikel.
- Hasil ekstraksi lebih pendek daripada min_chars.
- Penghapusan boilerplate yang terlalu agresif.
- Artikel terdeteksi sebagai duplikat.
- Dataset lama menyebabkan mekanisme resume melewati banyak URL.
- Jumlah artikel yang tersedia memang terbatas.

Kode discovery sebelumnya diketahui memiliki pola:

```python
if html is None:
    break
```

dan:

```python
if not new:
    break
```

Periksa apakah kondisi tersebut menyebabkan penghentian crawling terlalu dini.

Perbaiki dengan mekanisme penghentian yang membedakan kegagalan sementara, halaman kosong, halaman berulang, akhir pagination yang valid, dan penolakan akses.

Jika diperlukan, gunakan batas sejumlah halaman kosong berturut-turut yang dapat dikonfigurasi. Jangan melanjutkan tanpa batas, dan jangan menerobos larangan akses.

Pastikan crawler dapat menjelaskan alasan penghentian setiap sumber melalui log.

## 8. Kepatuhan robots.txt dan politeness

Audit implementasi PoliteFetcher.

Pada versi sebelumnya, robots.txt yang memberikan respons selain 200, 401, atau 403 dapat dianggap tidak memiliki aturan. Hal ini berpotensi menyebabkan HTTP 429 atau 5xx diperlakukan sebagai izin crawling.

Perbaiki agar:

- Robots.txt yang berhasil diakses diproses sesuai aturan.
- Respons 401 dan 403 menyebabkan sumber dilewati secara konservatif.
- Respons 429, 5xx, timeout, atau kegagalan jaringan tidak dianggap sebagai izin otomatis.
- Respons 404 ditangani berdasarkan aturan yang relevan dan kebijakan konservatif yang terdokumentasi.
- Retry memiliki batas dan backoff.
- Header Retry-After dihormati apabila tersedia.
- Crawl delay dihormati apabila dinyatakan.
- Jeda antar-request diterapkan per host.
- Redirect lintas domain tidak mengabaikan pemeriksaan robots.txt tujuan.
- User-agent diidentifikasi secara wajar.
- Caching dan resume digunakan untuk mengurangi request berulang.

Jangan menggunakan teknik bypass CAPTCHA, rotasi proxy untuk menghindari pembatasan, penyamaran crawler, atau mekanisme lain untuk menerobos penolakan akses.

Gunakan penanda kontak yang dapat dikonfigurasi apabila identitas kontak kelompok belum ditentukan.

Jika suatu sumber tidak mengizinkan crawling, lewati sumber tersebut dan dokumentasikan alasannya.

## 9. Diagnostik dan monitoring pengumpulan korpus

Tambahkan statistik yang dapat menunjukkan secara jelas mengapa jumlah artikel berkurang.

Minimal catat per sumber:

- Jumlah halaman daftar yang direncanakan.
- Jumlah halaman daftar yang berhasil diakses.
- Jumlah halaman gagal diakses.
- Jumlah tautan artikel ditemukan.
- Jumlah URL unik.
- Jumlah URL yang tidak sesuai pola.
- Jumlah URL yang dilewati karena sudah tersimpan.
- Jumlah URL yang dilarang robots.txt.
- Jumlah artikel yang berhasil diunduh.
- Jumlah kegagalan HTTP.
- Jumlah kegagalan ekstraksi.
- Jumlah artikel tanpa judul atau isi.
- Jumlah artikel yang ditolak karena panjang minimum.
- Jumlah artikel yang ditolak karena tidak relevan.
- Jumlah artikel duplikat.
- Jumlah dokumen yang lolos validasi.
- Alasan crawling dihentikan.

Sediakan ringkasan melalui terminal dan file laporan terstruktur, misalnya JSON atau CSV.

Jangan mencampurkan statistik discovery, fetching, extraction, dan cleaning sebagai satu angka kegagalan umum.

Tujuannya adalah mengetahui penyebab sebenarnya ketika crawler hanya menghasilkan sedikit artikel.

## 10. Skema dan penyimpanan dataset

Pertahankan kompatibilitas dengan format JSONL yang sudah digunakan.

Skema sebelumnya mencakup:

```json
{
  "id": "...",
  "url": "...",
  "source": "...",
  "title": "...",
  "date_published": null,
  "author": null,
  "date_reviewed": null,
  "meta_description": null,
  "keywords": null,
  "text": "...",
  "references": [],
  "license_note": "...",
  "crawled_at": "..."
}
```

Metadata tambahan dapat digunakan apabila memang diperlukan, misalnya bahasa dokumen, hash konten, atau kategori kesehatan.

Ketentuan:

- Setiap dokumen memiliki ID yang unik dan stabil.
- URL sumber asli tidak boleh hilang.
- Metadata yang tidak tersedia menggunakan null, bukan informasi yang dibuat-buat.
- Data mentah dipisahkan dari data hasil preprocessing.
- Gunakan UTF-8.
- Hindari perubahan format yang merusak kompatibilitas dataset lama.
- Pertahankan data lama dan kemampuan resume.
- Simpan informasi sumber, status lisensi, dan waktu pengambilan.
- Jangan mendistribusikan ulang teks lengkap atau cache HTML jika izin penggunaannya belum jelas.

Apabila diperlukan, buat dataset manifest untuk mencatat sumber, versi dataset, jumlah dokumen, status lisensi, dan konfigurasi pengumpulan.

## 11. Cleaning, deduplikasi, dan validasi korpus

Kembangkan atau perbaiki pipeline cleaning yang dapat menangani:

- HTML tags.
- Navigasi dan menu.
- Header dan footer.
- Breadcrumbs.
- Tombol share.
- Cookie notices.
- Artikel terkait.
- Iklan dan promosi.
- Teks boilerplate berulang.
- Spasi dan karakter yang tidak diperlukan.
- Artikel kosong.
- Artikel yang tidak relevan dengan topik.
- Duplikasi URL.
- Duplikasi isi artikel lintas sumber.

Lakukan deduplikasi URL yang telah dinormalisasi dan exact duplicate berdasarkan hash teks bersih.

Near-duplicate detection dapat dipertimbangkan apabila memang ditemukan banyak artikel yang diterbitkan ulang dengan sedikit perubahan.

Jangan melakukan cleaning secara berlebihan sehingga informasi medis penting ikut terhapus.

Pertahankan informasi seperti:

- Istilah medis.
- Nama penyakit.
- Negasi seperti tidak dan bukan.
- Angka dan satuan.
- Dosis yang tercantum dalam artikel sumber.
- Persentase.
- Nama zat gizi.
- Referensi yang relevan.

Pisahkan cleaning struktural dari preprocessing untuk retrieval.

Pertahankan dokumen asli dan versi teks bersih agar hasil pemrosesan dapat diaudit.

Jangan menjadikan beberapa potongan dari satu artikel sebagai dokumen artikel yang berbeda hanya untuk memenuhi target 1.000 dokumen.

## 12. Pengujian crawler

Sebelum crawling massal, lakukan smoke test pada setiap sumber yang telah memperoleh izin atau memiliki dasar penggunaan yang sesuai.

Contoh:

```bash
python scripts/crawl.py --source kemenkes_keslan --limit 3
```

Setelah berhasil:

```bash
python scripts/crawl.py --source kemenkes_keslan --limit 20
```

Periksa hasil secara manual atau melalui pengujian terotomatisasi.

Pastikan:

- Judul sesuai dengan artikel asli.
- Isi artikel tidak didominasi boilerplate.
- URL valid.
- Metadata tidak diisi secara fiktif.
- Pagination benar-benar berpindah halaman.
- Tidak terdapat duplikasi yang tidak perlu.
- Resume berjalan dengan benar.
- Statistik diagnostik konsisten.

Tambahkan pengujian untuk kasus page-number pagination, offset pagination, halaman berulang, kegagalan fetching, selector gagal, dan penghentian crawler.

Gunakan fixture HTML atau mock request untuk pengujian yang tidak membutuhkan akses jaringan berulang.

Jalankan crawling lebih besar hanya setelah smoke test berhasil dan ketentuan akses telah dipastikan.

Apabila environment tidak memungkinkan akses website atau crawling tidak dapat diselesaikan, laporkan blocker secara eksplisit dan sediakan perintah yang dapat dijalankan secara lokal. Jangan mengklaim artikel telah berhasil dikumpulkan apabila belum benar-benar tersedia.

---

# FASE B: PEMILIHAN METODE DAN PERANCANGAN SISTEM

## 13. Eksplorasi korpus

Setelah tersedia data yang memadai, buat atau perbaiki modul Exploratory Data Analysis (EDA).

Analisis sekurang-kurangnya:

- Jumlah dokumen mentah dan bersih.
- Distribusi artikel berdasarkan sumber.
- Distribusi panjang dokumen dalam karakter dan token.
- Nilai minimum, maksimum, rata-rata, dan median panjang dokumen.
- Jumlah vocabulary.
- Frekuensi term.
- Term yang paling sering muncul.
- Distribusi tanggal publikasi apabila tersedia.
- Kelengkapan metadata.
- Jumlah dan persentase duplikasi.
- Karakteristik dan relevansi topik korpus.

Sediakan hasil EDA dalam bentuk tabel, laporan terstruktur, dan visualisasi yang relevan.

Bedakan hasil eksplorasi aktual dari asumsi atau target.

## 14. Pemilihan metode retrieval

Metode utama yang diusulkan:

### Baseline leksikal: BM25

Gunakan BM25 sebagai baseline utama karena metode ini mempertimbangkan frekuensi term, inverse document frequency, dan normalisasi panjang dokumen.

Pustaka kandidat:

```text
rank_bm25
```

Parameter awal yang dapat dipertimbangkan:

```text
k1 = 1.5
b = 0.75
```

Nilai tersebut merupakan konfigurasi awal, bukan parameter yang telah terbukti optimal.

Dokumentasikan alasan pemilihan metode dan parameter. TF-IDF dengan cosine similarity boleh ditambahkan sebagai baseline kedua apabila tidak mengganggu prioritas pengembangan.

### Metode modern: Dense retrieval

Gunakan Sentence Transformers untuk membentuk representasi vektor dokumen dan kueri.

Kandidat model:

```text
intfloat/multilingual-e5-small
```

Alternatif:

```text
sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
```

Pertimbangkan dukungan bahasa Indonesia, lisensi model, ukuran model, dimensi embedding, latensi, dan kemampuan perangkat yang digunakan.

Periksa dokumentasi resmi model yang dipilih. Jika menggunakan E5, terapkan prefix query dan passage sesuai kebutuhan model.

Gunakan FAISS sebagai indeks vektor apabila sesuai dengan struktur proyek.

Untuk ukuran korpus sekitar 1.000–10.000 dokumen, pertimbangkan exact search menggunakan IndexFlatIP dengan embedding yang telah dinormalisasi untuk memperoleh ranking berdasarkan cosine similarity.

Tidak perlu langsung menggunakan vector database eksternal, GPU, atau approximate nearest-neighbor indexing yang kompleks apabila skala dataset belum membutuhkannya.

Periksa panjang maksimum input model. Apabila artikel terlalu panjang, rancang chunking yang sesuai, kemudian agregasikan hasil pada tingkat artikel.

Document ID hasil retrieval dan evaluasi tetap merujuk pada artikel yang sama.

Dokumentasikan strategi chunking dan agregasinya jika digunakan.

Hybrid retrieval dengan Reciprocal Rank Fusion dapat ditambahkan setelah BM25 dan dense retrieval berfungsi, tetapi bukan prioritas utama proyek.

Jangan menambahkan RAG atau chatbot generatif tanpa kebutuhan yang jelas.

## 15. Pemisahan preprocessing

Gunakan dua jalur preprocessing yang sesuai dengan karakteristik metode.

### Lexical preprocessing

Pertimbangkan:

- Case folding.
- Normalisasi karakter dan Unicode.
- Tokenisasi.
- Penanganan tanda baca.
- Stopword removal yang tidak menghilangkan negasi penting.
- Stemming bahasa Indonesia menggunakan Sastrawi jika sesuai.

Lakukan pemrosesan yang konsisten terhadap dokumen dan kueri.

Jangan menghapus angka, satuan, atau istilah medis secara sembarangan.

### Dense preprocessing

Gunakan teks alami yang telah dibersihkan dari boilerplate dan gangguan struktural.

Jangan otomatis menggunakan hasil stemming atau stopword removal dari pipeline BM25 sebagai masukan model embedding.

Pertahankan hubungan antarkata, konteks kalimat, negasi, dan istilah medis.

Jika diperlukan, bandingkan beberapa konfigurasi preprocessing sebelum menentukan konfigurasi final.

## 16. Perancangan indexing pipeline

Rancang indexing pipeline dengan alur:

```text
Sumber artikel resmi
        |
Discovery dan crawling
        |
Raw dataset
        |
Extraction dan cleaning
        |
Validasi dan deduplikasi
        |
Final corpus
        |
        +--------------------------+
        |                          |
Lexical preprocessing      Dense preprocessing
        |                          |
BM25 index                  Sentence embedding
        |                          |
Lexical index               FAISS vector index
        |                          |
        +--------------------------+
```

Ketentuan:

- Kedua metode menggunakan versi korpus yang sama.
- Document ID konsisten.
- Indeks menyimpan pemetaan ID terhadap metadata artikel.
- Indeks dapat dibangun ulang melalui perintah yang terdokumentasi.
- Indexing tidak perlu dijalankan kembali setiap kueri.
- Simpan artefak indeks dan embedding secara efisien jika diperlukan.
- Catat versi dataset, model, dan konfigurasi yang digunakan untuk membangun indeks.

## 17. Perancangan query pipeline

Rancang query pipeline dengan alur:

```text
Kueri pengguna
        |
Validasi kueri
        |
        +---------------------------+
        |                           |
Lexical preprocessing       Dense preprocessing
        |                           |
BM25 retrieval              Query embedding
        |                           |
Lexical ranking             FAISS similarity search
        |                           |
        +---------------------------+
        |
Pemilihan top-k
        |
Pemetaan metadata artikel
        |
Judul, cuplikan, skor, dan sumber
```

Pastikan kedua metode dapat dibandingkan secara independen.

Sediakan antarmuka atau fungsi retrieval yang konsisten, misalnya menerima query, metode, dan top_k.

Jangan memperlakukan skor BM25 dan cosine similarity sebagai nilai yang langsung sebanding. Perbandingan utama dilakukan berdasarkan metrik evaluasi ranking.

## 18. Rancangan struktur program

Sesuaikan dengan repository yang tersedia.

Contoh struktur yang dapat dipertimbangkan:

```text
project/
├── config/
│   ├── sources.yaml
│   └── retrieval.yaml
├── data/
│   ├── raw/
│   ├── raw_html/
│   ├── processed/
│   └── evaluation/
├── scripts/
│   ├── crawl.py
│   ├── prepare_corpus.py
│   ├── analyze_corpus.py
│   ├── build_index.py
│   └── evaluate.py
├── src/
│   ├── preprocessing/
│   ├── retrieval/
│   └── evaluation/
├── artifacts/
│   ├── indexes/
│   └── embeddings/
├── reports/
├── docs/
├── tests/
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

Struktur tersebut merupakan referensi, bukan kewajiban untuk melakukan migrasi seluruh file. Jangan mengganti struktur yang sudah baik hanya agar menyerupai contoh.

---

# FASE C: RANCANGAN EVALUASI

## 19. Penyusunan kueri pengujian

Siapkan rancangan minimal 20 kueri evaluasi. Target internal adalah 30 kueri dengan variasi kebutuhan informasi.

Kategori kueri dapat mencakup:

- Gizi seimbang.
- Kekurangan zat gizi.
- Penyakit metabolik.
- Kesehatan anak.
- Stunting.
- Kesehatan ibu dan kehamilan.
- Pencegahan penyakit.
- Pola hidup sehat.
- Kesehatan pencernaan.
- Hubungan pola makan dengan kondisi kesehatan.

Contoh:

```text
Q001: makanan sumber zat besi untuk mencegah anemia
Q002: penyebab anak mengalami stunting
Q003: pola makan untuk penderita diabetes
Q004: perbedaan kolesterol baik dan kolesterol jahat
Q005: cara menjaga kesehatan sistem pencernaan
Q006: dampak kekurangan vitamin D
Q007: hubungan konsumsi garam dengan hipertensi
Q008: tanda kekurangan cairan tubuh
```

Tambahkan variasi kueri menggunakan sinonim, istilah medis, bahasa sehari-hari, dan kebutuhan informasi yang sama dengan kosakata berbeda.

Kueri harus representatif terhadap cakupan korpus, bukan sekadar menyalin judul artikel yang telah tersedia.

Simpan kueri dalam format terstruktur.

## 20. Relevance judgement dan pooling

Gunakan skema relevansi bertingkat:

- 0: Tidak relevan.
- 1: Relevan sebagian.
- 2: Sangat relevan.

Rancang pooling dengan menggabungkan hasil top-k dari BM25 dan dense retrieval untuk setiap kueri, kemudian menghapus duplikasi kandidat berdasarkan document ID.

Apabila memungkinkan, gunakan pool yang lebih dalam daripada cutoff evaluasi, misalnya top-20 dari masing-masing metode.

Sediakan file atau mekanisme penilaian manual yang memuat:

- Query ID.
- Teks kueri.
- Document ID.
- Judul artikel.
- Isi atau cuplikan artikel.
- URL sumber.
- Label relevansi.
- Catatan penilai apabila diperlukan.

Usahakan penilai tidak mengetahui metode yang menghasilkan kandidat dokumen agar mengurangi bias penilaian.

Jangan menganggap skor retrieval sebagai relevance judgement.

Jangan membuat label relevansi fiktif atau mengisi seluruh qrels secara otomatis tanpa validasi manusia. Jika menggunakan bantuan AI untuk penilaian awal, hasilnya harus diperiksa anggota kelompok dan penggunaannya didokumentasikan.

Gunakan label yang sama untuk mengevaluasi seluruh metode.

## 21. Metrik evaluasi

Siapkan rancangan evaluasi menggunakan:

- nDCG@10 sebagai metrik utama untuk graded relevance.
- MAP@10.
- MRR@10.
- Precision@10.

Untuk metrik yang membutuhkan relevansi biner, dokumentasikan threshold konversi dari label 0–2 menjadi relevan atau tidak relevan.

Gunakan pustaka evaluasi yang sesuai, misalnya ir_measures atau implementasi yang telah diuji.

Pastikan definisi cutoff, denominator, penanganan dokumen yang belum dinilai, dan agregasi skor konsisten.

Selain efektivitas retrieval, ukur:

- Waktu pembangunan indeks.
- Latensi pencarian per kueri.
- Rata-rata dan median latensi.
- Persentil ke-95 latensi jika memungkinkan.
- Ukuran artefak indeks.
- Penggunaan memori yang relevan.

Lakukan pengukuran pada kondisi perangkat, dataset, dan konfigurasi yang terdokumentasi.

Pisahkan waktu loading model dari waktu retrieval rutin.

Jika melakukan tuning parameter, hindari menggunakan kueri evaluasi final yang sama untuk memilih konfigurasi terbaik tanpa pemisahan yang jelas.

Uji signifikansi statistik dapat dipertimbangkan setelah relevance judgement dan eksperimen tersedia.

Jangan menghasilkan tabel performa, grafik evaluasi, atau klaim keunggulan metode apabila eksperimen belum dilakukan.

## 22. Etika, keamanan, dan antarmuka pencarian

Sistem merupakan mesin pencari artikel kesehatan, bukan alat diagnosis atau pemberi rekomendasi medis.

Untuk pengembangan antarmuka pada tahap berikutnya, rencanakan:

- Input kueri pengguna.
- Pemilihan metode retrieval.
- Pengaturan top-k.
- Judul artikel.
- Cuplikan artikel.
- Skor relevansi.
- Nama lembaga sumber.
- URL artikel asli.
- Tanggal publikasi atau peninjauan apabila tersedia.
- Disclaimer bahwa sistem bukan pengganti saran tenaga kesehatan.

Bahas risiko informasi kesehatan yang sudah kedaluwarsa, bias distribusi sumber, kesalahan retrieval, artikel yang tidak relevan, informasi yang kehilangan konteks, serta perbedaan antara relevansi pencarian dan kebenaran medis.

Jangan mengklaim bahwa artikel pasti benar atau mutakhir hanya karena berasal dari lembaga resmi.

---

# FASE D: DOKUMENTASI DAN BATASAN PENGERJAAN

## 23. Dokumentasi

Perbarui README dengan informasi berikut:

- Tujuan proyek.
- Struktur repository.
- Instalasi dependensi.
- Cara menjalankan crawler.
- Cara menambahkan sumber baru.
- Konfigurasi pagination.
- Mekanisme robots.txt dan politeness.
- Cara melakukan cleaning dan deduplikasi.
- Cara memeriksa jumlah korpus.
- Rancangan metode BM25 dan dense retrieval.
- Cara membangun indeks jika sudah tersedia.
- Rancangan evaluasi.
- Keterbatasan proyek.
- Sumber dan lisensi data.

Buat dokumentasi tambahan apabila dibutuhkan, misalnya:

```text
docs/corpus_sources.md
docs/system_design.md
docs/evaluation_protocol.md
```

Dokumentasi harus mencerminkan implementasi aktual dan membedakan komponen yang sudah selesai dari komponen yang masih direncanakan.

Sediakan diagram indexing pipeline dan query pipeline dalam Mermaid atau format dokumentasi lain yang dapat diperbarui.

Pastikan .gitignore menangani cache, artefak model, file indeks berukuran besar, environment lokal, kredensial, serta data yang tidak boleh didistribusikan.

## 24. Prioritas eksekusi

Laksanakan pekerjaan dengan urutan berikut:

**Prioritas 1: Pengumpulan korpus**

- Audit repository dan dataset aktual.
- Identifikasi penyebab crawler berhenti terlalu dini.
- Perbaiki pagination.
- Perbaiki penanganan kegagalan dan robots.txt.
- Verifikasi kandidat sumber artikel.
- Tambahkan konfigurasi sumber baru.
- Jalankan smoke test.
- Tambahkan statistik diagnostik.
- Lakukan pengumpulan data yang diizinkan.

**Prioritas 2: Persiapan korpus**

- Cleaning dan deduplikasi.
- Validasi skema dataset.
- Penghitungan jumlah artikel unik.
- Dataset manifest.
- EDA.

**Prioritas 3: Pemilihan metode dan perancangan sistem**

- Pemilihan BM25 dan dense retrieval.
- Justifikasi kandidat model.
- Rancangan preprocessing.
- Rancangan indexing pipeline.
- Rancangan query pipeline.
- Rancangan struktur modul.
- Dokumentasi arsitektur.

**Prioritas 4: Rancangan evaluasi**

- Penyusunan kueri uji.
- Skema relevance judgement.
- Format qrels.
- Mekanisme pooling.
- Pemilihan metrik.
- Protokol eksperimen.

Untuk sesi pengerjaan ini, selesaikan Prioritas 1 dan Prioritas 2 sejauh memungkinkan berdasarkan akses dan izin sumber. Lanjutkan Prioritas 3 dan Prioritas 4 pada tingkat perancangan, dokumentasi, serta kerangka program yang diperlukan.

Apabila korpus belum mencapai target, jangan menyatakan bahwa tahap pengumpulan selesai. Tetap laporkan progres aktual dan blocker.

Jangan langsung mengembangkan seluruh antarmuka, melakukan optimasi kompleks, atau menjalankan eksperimen final sebelum korpus dan rancangan evaluasi ditetapkan.

## 25. Laporan setelah pengerjaan

Setelah melakukan perubahan, berikan laporan teknis yang mencakup:

1. Hasil audit repository awal.
2. Daftar file yang dibuat dan diubah.
3. Penjelasan perubahan setiap file.
4. Penyebab crawler berhenti terlalu dini yang berhasil diidentifikasi.
5. Mekanisme pagination yang diterapkan.
6. Status akses, robots.txt, dan lisensi setiap sumber baru.
7. Jumlah aktual artikel mentah dan bersih dari setiap sumber.
8. Jumlah artikel gagal beserta alasannya.
9. Hasil pengujian program.
10. Perintah yang harus saya jalankan.
11. Rancangan metode dan arsitektur retrieval.
12. Rancangan evaluasi.
13. Kekurangan, blocker, dan pekerjaan berikutnya.

Jangan melakukan commit, push, atau perubahan remote repository tanpa instruksi saya.

Kerjakan secara sistematis, pertahankan pekerjaan anggota kelompok yang telah tersedia, dan utamakan ketepatan implementasi serta reprodusibilitas dibandingkan penambahan fitur yang tidak diperlukan.