# Dashboard Eksplorasi Data Sekolah Indonesia

Proyek Kelompok UAS — Analisis Eksplorasi dan Visualisasi Data (Pertemuan 11), tema Pendidikan.

## Pertanyaan studi kasus
1. Provinsi mana yang jumlah sekolahnya paling banyak?
2. Jenjang apa yang jumlah sekolahnya paling banyak?
3. Bagaimana perbandingan sekolah negeri dan swasta?
4. Di jenjang/usia berapa anak Indonesia mulai berhenti sekolah, dan provinsi mana yang tertinggal? (BPS APS/RLS)

## Data
- Sumber: Kaggle "School Dataset IDN" oleh Greg Titan — https://www.kaggle.com/datasets/greegtitan/school-dataset-idn
- Data mentah: 215.372 sekolah (SD, SMP, SMA, SMK, SLB) seluruh Indonesia, 13 kolom.
- `data.csv` di folder ini adalah hasil agregasi per provinsi × kabupaten/kota × jenjang × status
  (4.823 baris, 7 kolom: propinsi, kabupaten_kota, jenjang, status, jumlah_sekolah, lintang, bujur),
  supaya ringan di-deploy. Kolom lintang/bujur adalah rata-rata koordinat sekolah di kelompok itu.
- Data kosong: 14 baris tanpa koordinat (ditampilkan pemeriksaannya di aplikasi).
- `bps_aps.csv`: Angka Partisipasi Sekolah BPS (Susenas) per provinsi × kelompok umur (7-12, 13-15, 16-18, 19-24),
  2021–2023, 34 provinsi, 408 baris. Tabel asal: https://www.bps.go.id/id/statistics-table/2/MzAxIzI=/angka-partisipasi-sekolah-aps-menurut-provinsi.html
- `bps_rls.csv`: Rata-rata Lama Sekolah penduduk 15 tahun ke atas BPS per provinsi, 2021–2025, 178 baris
  (34 provinsi 2021–2023, 38 provinsi 2024–2025 sesudah pemekaran Papua).
  Tabel asal: https://www.bps.go.id/id/statistics-table/2/MTQyOSMy/rata-rata-lama-sekolah-penduduk-umur-15-tahun-ke-atas-menurut-provinsi.html
  Catatan: lompatan Papua/Papua Barat 2023→2024 adalah perubahan batas wilayah, bukan kenaikan pendidikan;
  seri ini RLS usia 15+, bukan RLS IPM usia 25+.

## Fitur
- Sidebar: filter provinsi, jenjang, status + pencarian kabupaten/kota (ketik nama daerah, mis. "Tegal").
- 3 metric mengikuti filter: total sekolah, jumlah kabupaten/kota, jumlah provinsi (format angka Indonesia).
- Pemeriksaan data kosong dalam panel lipat (expander).
- 3 grafik mengikuti filter (15 provinsi terbanyak, per jenjang, negeri vs swasta) + peta lokasi
  (titik = rata-rata koordinat per kabupaten/kota × jenjang × status, bukan lokasi tiap sekolah).
- Tab "Ketimpangan (BPS)": APS usia 16-18 per provinsi (pilih tahun), rata-rata APS menurut kelompok umur,
  RLS 2025 per provinsi, dan tren rata-rata RLS 2021–2025. Data BPS bersifat nasional, tidak mengikuti filter sidebar;
  rata-rata APS/RLS adalah rata-rata antarprovinsi tanpa bobot penduduk, bukan angka nasional BPS.
- Kesimpulan poin 1–3 dihitung otomatis dari hasil filter; poin 4–5 dari data BPS nasional.
- Fitur eksplorasi di luar materi: grafik interaktif Plotly, navigasi tab, unduh hasil filter, pencarian, dan peta lokasi.

## Kesimpulan
1. Sekolah terbanyak di Jawa Barat (29.532), terkonsentrasi di Jawa.
2. Jenjang terbanyak SD (148.479); negeri 77% vs swasta 23%.
3. APS 2023 hampir merata di usia 7–12 (rata-rata antarprovinsi 98,8%), anjlok di 16–18 (75,5%;
   DI Yogyakarta 91,17% vs Papua 64,15%) dan 19–24 (28,3%) — anak mulai berhenti sesudah SMP.
4. RLS 2025 tertinggi DKI Jakarta 11,58 tahun, terendah Papua Pegunungan 4,76 tahun (selisih 6,82 tahun).

## Cara menjalankan lokal
```
pip install -r requirements.txt
streamlit run app.py
```

## Langkah GitHub + deploy (belum dilakukan, menunggu perintah)
1. Buat repo GitHub baru, misalnya `uas-eda-pendidikan`.
2. Upload `app.py`, `data.csv`, `bps_aps.csv`, `bps_rls.csv`, `requirements.txt`, `README.md`,
   dan `.streamlit/config.toml` (tema warna) ke repo itu.
3. Buka https://share.streamlit.io, login dengan GitHub, klik "New app".
4. Pilih repo, branch `main`, main file `app.py`, lalu Deploy.
5. Kumpulkan tautan GitHub + tautan aplikasi + file presentasi sebelum presentasi.
