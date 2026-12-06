# Keputusan teknis Tahap A1

## Kebijakan penggunaan pada A2–A3

Korpus teks lengkap disimpan untuk tugas IR akademik nonkomersial internal. Pipeline menggunakan preprocessing, indexing, retrieval dan evaluasi dengan model embedding pralatih. Kelompok mengonfirmasi belum memiliki izin tertulis khusus. Untuk sumber yang sesuai, kelompok memakai dasar penggunaan pendidikan dan penelitian pada UU 28/2014 Pasal 44 ayat (1) huruf a dengan atribusi lengkap dan memperhatikan kepentingan wajar pemegang hak. Ketentuan spesifik situs dan robots berlaku dalam keputusan pengumpulan. Status lisensi publik dicatat tersendiri. Raw, cache dan korpus hasil preprocessing dikecualikan dari Git. [Naskah UU Hak Cipta](https://jdih.kemenkeu.go.id/api/download/fulltext/2014/28TAHUN2014UU.pdf#page=21)

| Kasus | Perilaku dan alasan |
|---|---|
| Halaman daftar terputus | Setelah retry jaringan/5xx habis, atau jika halaman 404, catat halaman tersebut dan coba nomor/offset berikutnya selama batas halaman macet belum tercapai. Celah tetap terlihat pada laporan. Jalankan ulang untuk memeriksa celah. |
| Halaman kosong atau berulang | Dua halaman tanpa kemajuan berturut-turut mengakhiri discovery secara default. Halaman tanpa kecocokan pola bisa berarti akhir arsip atau perubahan markup. Laporan mempertahankan bukti per halaman untuk review. |
| robots.txt | 200 diproses oleh RobotFileParser, 404 diperlakukan sebagai ketiadaan aturan dengan jeda tetap aktif. Untuk 401/403, redirect robots dan status lain yang tidak dikenal, tolak akses. Untuk 429, 5xx dan kegagalan jaringan, retry terbatas lalu tolak jika belum pulih. Simpan keputusan per origin selama pengumpulan sumber tersebut. |
| Penjadwalan HTTP | Jeda mengikuti nilai terbesar dari konfigurasi dan crawl-delay yang dipahami parser. Untuk kegagalan sementara gunakan backoff dan Retry-After (detik atau tanggal HTTP). Jika sisa cooldown server lebih dari 60 detik, tangguhkan sumber agar worker tidak menunggu lama. Sebelum menjalankan ulang, hormati waktu tunggu server. |
| Redirect konten | Matikan redirect otomatis. Periksa robots dan jeda tujuan sebelum setiap hop, batasi rantai, dan tolak loop. Pertahankan URL awal sebagai identitas artikel agar ID, cache, dan resume lama tetap kompatibel. |
| Batas A1 | Gunakan fixture HTTP dan cache lokal. Smoke test sumber publik, verifikasi izin, ekspansi korpus, dan cleaning menunggu review serta instruksi tahap berikutnya. |
