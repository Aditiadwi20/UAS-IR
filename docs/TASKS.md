# Status task proyek

| Tahap | Status | Hasil aktual |
|---|---|---|
| 0 | DONE | Audit repository, dataset dan panduan selesai. |
| A2 | REVIEW | 1262 artikel mentah terkumpul termasuk 1106 tambahan dalam ekspansi. Temuan dan batas tiap sumber ada pada status proyek. |
| A3 | REVIEW | 1198 artikel kandidat tervalidasi. Selisih terhadap 1.200 adalah 2 artikel. |
| Versi final A3 | TODO | Freeze setelah review kualitas dan privasi kelompok. |
| B · Perancangan metode | REVIEW | Rancangan BM25, E5, FAISS, pipeline dan protokol evaluasi tersedia berdasarkan korpus kandidat. [Rancangan](RETRIEVAL_DESIGN.md) |
| C–D | TODO | Implementasi dan evaluasi final tercatat pada backlog. |

## Riwayat A1

Backlog keseluruhan dan arti status tersedia di [task list proyek](task_list.md).

| Tugas | Status | Bukti penyelesaian atau dependensi |
|---|---|---|
| Reproduksi penghentian dini dan perbaikan discovery (03) | DONE | Fixture halaman kosong/berulang dan 5xx, pengujian page-number dan offset, serta laporan per sumber. |
| Perbaikan robots dan HTTP (04) | DONE | Pengujian penolakan akses, retry, crawl-delay, Retry-After dan redirect lintas host. |
| Kompatibilitas A1 | DONE | Tes resume JSONL, ID, cache, limit dan jalur CLI. |
| Review pengguna atas A1 | REVIEW | Periksa [hasil A1](PROJECT_STATUS.md) dan [keputusan teknis](DECISIONS.md). |
| Mengaitkan percobaan historis sekitar 50 artikel dengan sebab tertentu | BLOCKED | Membutuhkan log, argumen CLI, serta konfigurasi percobaan terkait. |
| Verifikasi dan tes langsung (05) | DONE | Keslan, Surabaya dan Sardjito diuji langsung. Bukti dan batas per kanal dicatat di status proyek. |
