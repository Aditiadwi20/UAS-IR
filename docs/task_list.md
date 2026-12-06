# Audit dan rencana kerja Final Project Information Retrieval

Status terbaru A2–A3 dan hasil verifikasi sumber tercatat di [status proyek](PROJECT_STATUS.md) dan [tugas proyek](TASKS.md). Tabel audit berikut mempertahankan baseline perencanaan.

**Pembaruan setelah audit:** Tahap A1 berstatus REVIEW. Lihat [status proyek](PROJECT_STATUS.md), [tugas A1](TASKS.md) dan [keputusan teknis](DECISIONS.md). Temuan pada bagian kondisi repository di bawah merekam keadaan sebelum perbaikan.

**Snapshot 6 Desember 2026.** Baca dokumen ini bersama [master plan asli](master_plan.md). Master plan menyimpan usulan dan instruksi historis kelompok. Sesi audit hanya mencakup pembacaan, pemeriksaan lokal, dan dokumentasi. Setiap tahap implementasi menunggu instruksi pengguna.

## Tujuan dan acuan akademik

Pengguna mencari artikel gizi dan kesehatan berbahasa Indonesia dari lembaga resmi. Unit hasil pencarian dan penilaian adalah artikel. Kelompok akan membandingkan BM25 dengan dense retrieval pada korpus, kueri, dan penilaian relevansi yang sama. Setiap hasil perlu menyertakan sumber asli, dan antarmuka perlu menyatakan bahwa sistem bukan pengganti saran tenaga kesehatan.

| Panduan Final Project | Implikasi bagi kelompok |
|---|---|
| Hlm. 1–3, topik 3.f dan ketentuan kelompok | Kelompok 3–4 orang, persetujuan topik/proposal, pembagian tugas yang adil dan kontribusi Git tiap anggota. |
| Hlm. 3–4, batasan teknis | Python 3 modular, pipeline lengkap sampai antarmuka top-k dengan skor dan sumber. Kisaran 1.000–10.000 dokumen adalah anjuran akademik. Sasaran internal 1.200–1.500 artikel unik dan bersih. |
| Hlm. 4–5, evaluasi dan etika | Minimal 20 kueri berlabel dan dua metrik ranking. Bahas kesalahan, latensi, memori, bias, privasi/PDP, keamanan dan risiko informasi menyesatkan. Uji signifikansi sangat disarankan. Dokumentasikan sumber, lisensi, alat AI, parameter, seed dan cara reproduksi. |
| Hlm. 5–7, keluaran dan jadwal | Minggu 2 menargetkan korpus bersih, diagram indeks/kueri dan rencana evaluasi. Minggu 3–5 mencakup implementasi dan evaluasi awal. Minggu 6 progres formatif dan antarmuka, minggu 7 demo (10%), minggu 8 pengumpulan (40%). Tugas Kelompok 2 minggu 4 dinilai terpisah. |
| Hlm. 5–7, laporan dan rubrik EAS | Laporan kelompok memuat diagram, bukti kode, tangkapan layar, hasil dan analisis, pustaka, lampiran jobdesc dan tautan repo. Tiap anggota menyerahkan refleksi 1–2 halaman. Bobot internal EAS untuk pipeline/leksikal/modern/evaluasi/analisis/laporan adalah 20/15/25/20/10/10 persen. |

## Kondisi repository

Checkout proyek berada di `UAS-IR/`, di dalam workspace yang juga memiliki Git tersendiri. Semua path selanjutnya relatif terhadap checkout proyek. Branch lokal `main`, HEAD `a3d944a`, origin terkonfigurasi ke `Aditiadwi20/UAS-IR`. Sebelum audit sudah ada perubahan belum di-stage di [README](../README.md), [konfigurasi sumber](../config/sources.yaml), dan [crawler](../scripts/crawl.py). Penilaian di bawah memakai isi working tree, termasuk ketiga perubahan itu. Audit tidak melakukan fetch. Salinan panduan di induk workspace dan lampiran Downloads memiliki SHA-256 yang sama.

| Sumber lokal | JSONL mentah | Cache HTML | Discovery dalam konfigurasi | Temuan kualitas |
|---|---:|---:|---|---|
| RS Kemenkes Surabaya | 94 | 94 | Nomor halaman mulai 1, maksimum 60 | Tanggal publikasi terisi 94/94. Sebanyak 39 tanpa penulis dan 47 tanpa referensi. Sampel masih memuat metadata staf dan ajakan pendaftaran di badan teks. |
| Ditjen Keslan Kemenkes | 5 | 5 | Offset mulai 0, langkah 4, maksimum 1.000 halaman daftar | Kelima artikel memiliki referensi dan tidak memiliki tanggal publikasi di JSONL. Nama sumber aktual adalah `keslan_kemenkes`. |
| WHO Indonesia | 5 | 5 | Satu halaman berita, URL berita dan feature | Satu sampel meliput konferensi SDM kesehatan. Kriteria inklusi perlu membedakan edukasi kesehatan dari berita kelembagaan. |
| **Total** | **104** | **104** | | **Jumlah bersih belum diketahui.** |

Seluruh baris di `data/raw/*.jsonl` dapat dibaca sebagai JSON UTF-8. Masing-masing memiliki 13 field yang tercantum di README, judul dan teks terisi, serta file HTML pasangan di `data/raw_html/<source>/<id>.html`. Ditemukan 104 ID unik, 104 URL literal unik, dan 104 teks berbeda bahkan setelah spasi dinormalisasi. Pemeriksaan itu belum mencakup URL kanonis, kemiripan antarartikel, relevansi, privasi, atau hak penggunaan. Jika seluruh 104 artikel lolos, masih dibutuhkan sedikitnya 1.096 artikel untuk sasaran bawah kelompok.

| Komponen master plan | Kondisi yang ditemukan | Implikasi |
|---|---|---|
| Discovery dan pagination | `discover` sudah mendukung nomor halaman dan offset dengan `page_step` bawaan 1. Tautan di-resolve dan fragmen dihapus. Satu fetch gagal atau satu halaman tanpa URL baru langsung menghentikan discovery. | Uji implementasi yang ada dengan fixture. Penyebab historis berhenti di sekitar 50 belum diketahui. Cek limit, resume, regex, halaman berulang, akses dan batas halaman lewat penghitung terpisah. |
| Fetch, cache, resume | Jeda per origin, crawl-delay, timeout 20 detik, maksimal tiga percobaan untuk fetch artikel/daftar, cache HTML dan resume via URL sudah diimplementasikan. | Status robots selain 200/401/403 masuk ke `allow_all`, termasuk 429/5xx. Redirect otomatis tidak mengecek aturan host tujuan lebih dahulu. Retry-After belum dibaca. Kontak bot masih placeholder. |
| Ekstraksi dan penyimpanan | Selector per sumber, fallback ke body, pemisahan referensi dan ambang 300 karakter. JSONL ditambahkan per artikel, ID dari hash URL. | Fallback bisa meloloskan menu panjang. Ambang panjang tidak menjamin judul, relevansi atau ketepatan tanggal. Cache tersedia untuk memeriksa selector secara offline. |
| Cakupan dan hak sumber | Surabaya, Keslan dan WHO sudah menghasilkan data lokal. Sardjito dan Ayo Sehat belum dikonfigurasi. Catatan hak penggunaan/tautan ketentuan ada di YAML. | Belum ada bukti verifikasi izin per penggunaan. Cek pengambilan, penyimpanan, dan distribusi ulang secara terpisah. Status robots saat ini belum diperiksa. |
| Reprodusibilitas | README mencakup instalasi, crawl, resume dan penambahan sumber. `requirements.txt` berisi requests, beautifulsoup4, lxml, pyyaml dengan versi minimum. `.gitignore` mengecualikan data mentah dan cache kecuali placeholder. | Belum ada laporan diagnostik per tahap, fixture pengujian, versi lingkungan eksperimen atau seed. Clone baru tidak membawa data lokal. |
| Korpus siap eksperimen dan mesin pencari | Belum ditemukan korpus bersih, manifest, EDA, pipeline praproses retrieval, indeks BM25/vektor, antarmuka, kueri uji, qrels, run evaluasi atau laporan hasil. | Belum ada dasar menyatakan sistem end-to-end berfungsi atau membandingkan performanya. |

## Daftar tugas menurut dependensi

**Status:** TODO = belum dikerjakan · IN PROGRESS = sedang dikerjakan · BLOCKED = terdapat kendala · REVIEW = membutuhkan pemeriksaan · DONE = selesai dan telah diverifikasi. Status REVIEW di bawah menandai pekerjaan yang memiliki kode atau data awal. Tidak ada implementasi yang sedang berjalan pada snapshot ini.

| ID / prioritas | Status | Pekerjaan dan bukti selesai | Bergantung pada |
|---|---|---|---|
| 00 · Audit | DONE | Panduan dan master plan dibaca, working tree dan artefak dihitung, kesenjangan dan urutan kerja disimpan di docs. | — |
| 01 · P1 | REVIEW | Kelompok meninjau tiga perubahan lokal, menetapkan kontak bot, PIC, dan cakupan artikel Indonesia. Catat keputusan tentang berita WHO serta status proposal dan jadwal aktual. | 00 |
| 02 · P1 | TODO | Catat per sumber URL daftar, tanggal pemeriksaan, aturan robots, ketentuan dan dasar penggunaan. Prioritaskan Surabaya dan Keslan yang sudah ada, lalu Sardjito dan Ayo Sehat. Pakai sumber cadangan bila perlu. | 01 |
| 03 · P1 | DONE | Uji discovery dan selector yang ada memakai fixture. Bedakan batas konfigurasi, limit artikel baru, URL resume, pola URL gagal, halaman berulang/kosong, penolakan akses dan kegagalan sementara. Catat alasan berhenti serta penghitung discovery, fetch, ekstraksi dan validasi per sumber. | 00 |
| 04 · P1 | DONE | Perbaiki penanganan robots 429/5xx/timeout dan kebijakan 404, retry terbatas, Retry-After dan redirect lintas host. Uji perilaku yang diharapkan untuk tiap respons sebelum akses lebih luas. | 03 |
| 05 · P1 | TODO | Untuk sumber yang lolos pemeriksaan, uji 3 lalu hingga 20 artikel. Verifikasi perpindahan halaman, resume tanpa duplikasi, kecocokan judul/isi dengan HTML asli dan konsistensi penghitung. Tambah selector atau mekanisme discovery hanya sesuai bukti. | 02–04 |
| 06 · P1 | BLOCKED | Perluas pengumpulan per batch setelah dasar akses dan hasil smoke test tersedia. Laporkan jumlah aktual dan alasan selesai per sumber. Kuota tambahan Keslan 800, Sardjito 250, Ayo Sehat 150 dalam master plan adalah perkiraan. | 02, 05 |
| 07 · P2 | TODO | Rancang cleaning dari sampel lokal sambil menunggu sumber. Pisahkan teks mentah, bersih dan alasan eksklusi. Validasi skema, URL kanonis, hash teks bersih, topik, privasi, negasi, angka/satuan dan referensi. Periksa near-duplicate bila dibutuhkan. | 00, 01 |
| 08 · P2 | TODO | Terapkan aturan pada batch yang sah. Bekukan manifest versi beserta ID stabil, jumlah raw/lolos/ditolak per sumber, izin dan konfigurasi. EDA mencakup panjang, kosakata, term, tanggal, duplikasi dan metadata. Jika di bawah target, laporkan selisih dan tinjau sumber. | 06, 07 |
| 09 · P3 | TODO | Gambar indexing pipeline dan query pipeline. Tetapkan preprocessing leksikal vs teks alami untuk dense, model/versi/lisensi, batas input, biaya CPU/RAM dan agregasi chunk ke ID artikel. Justifikasi parameter dan pemetaan metadata. | 07, profil awal korpus |
| 10 · P4, rancangan evaluasi | TODO | Susun ≥20 kebutuhan informasi berdasarkan cakupan korpus. Tetapkan penilai, label 0–2, threshold biner, cutoff, denominator MAP, perlakuan dokumen tak dinilai dan pemisahan tuning/evaluasi sebelum eksperimen final. | 07, 09 |
| 11 · Implementasi retrieval | TODO | Bangun BM25 dan dense pada snapshot identik. Uji pencarian top-k, pemetaan ID dan pembangunan ulang indeks. Nilai E5 multilingual-small dengan prefix query/passage dan exact search vektor ternormalisasi sebagai kandidat. | 08, 09 |
| 12 · Penilaian | TODO | Gabung top-20 masing-masing metode per kueri, deduplikasi ID dan sembunyikan asal metode dari penilai. Simpan qrels yang diperiksa manusia serta kebijakan menangani perbedaan label. | 10, 11 |
| 13 · Antarmuka | TODO | Tampilkan pilihan metode dan k, judul, cuplikan, skor, lembaga, tautan artikel, tanggal jika tersedia, serta pernyataan batas penggunaan medis. Uji kueri kosong dan navigasi ke sumber. | 11 |
| 14 · Eksperimen | TODO | Bandingkan nDCG@10, MAP@10, MRR@10 dan P@10. Catat latensi (pisahkan pemuatan model), waktu indexing, ukuran indeks dan memori pada perangkat yang sama. Bahas kesalahan per kueri, risiko informasi kedaluwarsa/menyesatkan, bias, privasi dan keamanan. | 11, 12 |
| 15 · Penyerahan | TODO | Uji reproduksi dari README, dokumentasikan seed, model, dependensi, perolehan data, dan batas distribusi artefak. Lengkapi demo, laporan kelompok beserta lampiran, kontribusi Git, refleksi individu, dan atribusi AI. | 13, 14 |

## Keputusan yang perlu dikonfirmasi kelompok

- Siapa pemilik perubahan lokal, pemilik kontak crawler, penilai kueri, dan penanggung jawab setiap luaran? Tanggal pengumpulan aktual serta persetujuan proposal belum tampak di checkout.
- Apakah berita kelembagaan masuk korpus, dan bagaimana menilai artikel campuran? Gunakan contoh WHO dan Surabaya sebelum menerapkan aturan ke seluruh data.
- Bukti izin apa yang sudah dimiliki kelompok di luar repo, dan artefak mana yang boleh dibagikan? Jika sebuah sumber tidak tersedia atau dasar penggunaannya belum jelas, catat keputusan dan alihkan pengumpulan ke sumber lain yang memenuhi syarat.
- Perangkat apa yang dipakai untuk membangun indeks dan demo? Uji kapasitas model, panjang input, dan latensi sebelum menetapkan chunking atau memilih indeks vektor.
- Adakah log percobaan sekitar 50 artikel, opsi CLI dan versi konfigurasi saat itu? Tanpa bukti tersebut, perbaikan dapat diuji terhadap kasus yang teramati, tetapi penyebab historis tetap terbuka.
