# Tahap B · Rancangan sistem retrieval

**Status REVIEW.** Rancangan menggunakan kandidat A3 untuk uji teknis awal. Eksperimen komparatif memakai satu versi korpus final dengan hash yang dikunci sebelum pooling.

## Metode dan unit pencarian

| Metode | Rancangan awal |
|---|---|
| BM25 | Baseline leksikal pencocokan istilah dengan normalisasi panjang. Indeks artikel memakai judul sekali diikuti badan. Terapkan NFC, casefold dan tokenisasi Unicode yang mempertahankan istilah medis, angka, negasi, dan satuan. Mulai dengan `k1=1.5` dan `b=0.75`. Catat pustaka dan versinya. Jika melakukan tuning, gunakan kueri pengembangan terpisah. |
| Dense | Pilih `intfloat/multilingual-e5-small` sebagai kandidat utama. Model multibahasa menghasilkan 384 dimensi dan menerima prefiks `query: ` dan `passage: `. Sematkan revisi model dan tokenizer pada implementasi. Jalankan inferensi lokal. [Kartu model E5](https://huggingface.co/intfloat/multilingual-e5-small) |
| Indeks vektor | Gunakan FAISS `IndexFlatIP` dengan vektor `float32` ternormalisasi L2 untuk pencarian cosine eksak. Simpan peta passage ke ID artikel. [Dokumentasi FAISS](https://github.com/facebookresearch/faiss/wiki/MetricType-and-distances) |

Artikel adalah unit hasil dan penilaian untuk kedua metode. Untuk dense, pecah badan dengan tokenizer E5 pada batas paragraf atau kalimat jika tersedia. Pakai jendela awal 320 token badan dengan overlap 48 token. Tambahkan judul, prefiks, dan token khusus dalam anggaran maksimum 512. Jika satu segmen panjang melampaui batas, potong pada jendela token. Gunakan skor passage maksimum per artikel dan ID artikel sebagai urutan tie-break yang tetap. Pada skala target, ambil skor exact untuk semua passage sebelum agregasi, sehingga artikel dengan banyak passage tidak mengurangi jumlah artikel unik di top-k. Ukur jumlah passage dan periksa waktu serta RAM pada laptop kelompok.

## Alur indeks dan kueri

```mermaid
flowchart LR
    A[JSONL bersih dan manifest] --> B[Periksa hash dan ID]
    B --> C[Judul dan teks per artikel]
    C --> D[Tokenisasi BM25]
    C --> E[Chunking dan embedding E5]
    D --> F[Indeks BM25]
    E --> G[FAISS dan pemetaan passage]
    H[Kueri pengguna] --> I[Pilih metode]
    I --> F
    I --> G
    F --> J[Top-k artikel]
    G --> J
    J --> K[Judul, cuplikan, skor, sumber dan tautan]
```

Setiap indeks mencatat versi korpus, hash, versi kode dan dependensi, konfigurasi, revisi model, serta jumlah artikel atau passage. Hasil menampilkan tautan asli, sumber dan batasan penggunaan untuk informasi kesehatan. Cuplikan berasal dari artikel. Teks dan artefak indeks disimpan lokal.

## Kueri dan protokol evaluasi

Rancang sekurangnya 20 kueri berbahasa Indonesia setelah melihat cakupan korpus final. Kuota awal 24 kueri mencakup enam topik dengan empat kebutuhan informasi per topik. Contoh berikut adalah rancangan awal untuk diperiksa bersama berdasarkan cakupan aktual.

| Topik | Empat rancangan kebutuhan informasi |
|---|---|
| Gizi | anemia dan konsumsi teh, gizi seimbang anak, obesitas pada anak, sumber zat besi |
| Ibu dan anak | diabetes saat hamil, menyusui dini, tanda dehidrasi anak, imunisasi rutin |
| Penyakit metabolik | gejala awal diabetes, perawatan luka kaki diabetik, risiko kolesterol, aktivitas setelah makan |
| Pencegahan dan deteksi | tanda stroke, waktu skrining kanker, perbedaan infeksi dan penyakit TBC, manfaat vaksin |
| Gejala dan layanan | nyeri dada, batuk lama, nyeri lutut, kapan mencari pertolongan untuk nyeri perut |
| Sinonim dan istilah awam | gula darah tinggi saat hamil, cuci darah di rumah, mata juling pada anak, anak terlambat bicara |

Rumuskan variasi bahasa awam dan medis sebelum meninjau ranking final. Tetapkan `query_id`, teks kueri dan intent. Ambil top-20 artikel unik dari tiap metode, buat gabungan kandidat per kueri, lalu acak urutan dengan seed tetap. Sembunyikan nama metode, posisi dan skor dari penilai. Dua penilai memberi label 0 untuk tidak relevan, 1 untuk sebagian relevan, dan 2 untuk relevan. Catat alasan dan selesaikan ketidaksepakatan sebelum menghitung metrik. Simpan qrels `query_id, doc_id, relevance` dan run `query_id, doc_id, rank, score, method` secara terpisah.

Gunakan nDCG@10 sebagai metrik utama dengan gain `2^rel−1`. Bentuk IDCG dari sepuluh label tertinggi pada qrels setiap kueri. Laporkan MAP@10, MRR@10 dan P@10 sebagai metrik pendamping dengan label ≥1 dihitung relevan. Untuk AP@10, bagi jumlah precision pada posisi relevan dengan nilai minimum antara 10 dan jumlah artikel relevan pada qrels. Hitung metrik per kueri dan agregasi makro. Beri gain nol untuk artikel tanpa label dan laporkan proporsi top-10 yang dinilai. Kueri yang tidak memiliki artikel relevan diberi skor nol dan dilaporkan tersendiri agar cakupan pool bisa diperiksa. Catat waktu pembangunan indeks, ukuran artefak, latensi kueri setelah pemanasan, serta perangkat uji. Analisis pola kesalahan terkait sinonim, negasi, bahasa awam, jumlah passage per artikel, dan persebaran sumber.
