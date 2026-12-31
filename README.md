<div align="center">

# 🎓 Sekolah Banyak, Anak Tetap Berhenti

### Potret Pendidikan Indonesia dalam Data

Dashboard interaktif untuk menjelajahi **215.372 sekolah** di seluruh Indonesia —
dan menemukan di titik mana anak Indonesia mulai berhenti sekolah.

![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Interaktif-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)

| 🏫 Sekolah | 🗺️ Kabupaten/Kota | 📍 Provinsi | 📊 Baris Data BPS |
|:---:|:---:|:---:|:---:|
| **215.372** | **520** | **34** | **586** |

</div>

---

## 👀 Gambaran Dashboard

![Dashboard utama — filter provinsi, jenjang, dan status, lengkap dengan ringkasan dan grafik sekolah per provinsi](assets/dashboard-utama.svg)

*Halaman utama: saring berdasarkan provinsi, jenjang, dan status negeri/swasta — semua angka dan grafik ikut berubah.*

![Tab Ketimpangan BPS — Angka Partisipasi Sekolah dan Rata-rata Lama Sekolah per provinsi](assets/ketimpangan-bps.svg)

*Tab Ketimpangan (BPS): di provinsi mana anak mulai berhenti sekolah, dan seberapa jauh jarak antarprovinsi.*

---

## 🔍 Temuan Kunci

> **Gedung sekolahnya ada. Yang putus adalah perjalanan anaknya.**

1. **Sekolah terkonsentrasi di Jawa.** Jawa Barat terbanyak dengan **29.532 sekolah** dari total 215.372 sekolah se-Indonesia.
2. **SD mendominasi.** Jenjang SD mencapai **148.479 sekolah**, jauh di atas SMP, SMA, dan SMK.
3. **Negeri masih tulang punggung.** Sekolah negeri **77%**, swasta **23%**.
4. **Anak mulai berhenti sesudah SMP.** Angka Partisipasi Sekolah (APS) 2023 hampir merata di usia 7–12 tahun (**98,8%**), lalu anjlok di usia 16–18 tahun menjadi **75,5%**, dan tinggal **28,3%** di usia 19–24 tahun.
5. **Ketimpangan antarprovinsi itu nyata.** APS usia 16–18 tahun di DI Yogyakarta **91,17%**, sedangkan di Papua **64,15%**. Rata-rata Lama Sekolah 2025 tertinggi di DKI Jakarta (**11,58 tahun**) dan terendah di Papua Pegunungan (**4,76 tahun**) — selisih **6,82 tahun**, hampir setara tamat SD lawan nyaris tamat SMA.

---

## ✨ Fitur

- 🎛️ **Filter sidebar** — provinsi, jenjang, dan status negeri/swasta, plus pencarian kabupaten/kota (coba ketik *"Tegal"*).
- 🔢 **Ringkasan angka langsung** — total sekolah, kabupaten/kota, dan provinsi yang mengikuti filter, dengan format angka Indonesia.
- 📈 **Grafik interaktif Plotly** — 15 provinsi terbanyak, per jenjang, dan negeri vs swasta; arahkan kursor untuk detailnya.
- 🗺️ **Peta sebaran sekolah** — satu titik per kabupaten/kota (520 titik), posisinya median koordinat kabupaten/kota itu, ukuran dan totalnya mengikuti filter.
- ⚖️ **Tab Ketimpangan (BPS)** — APS per provinsi dan kelompok umur, Rata-rata Lama Sekolah per provinsi, serta trennya dari tahun ke tahun.
- 🧹 **Pemeriksaan data kosong** — hasil cek ditampilkan terbuka di dalam aplikasi, bukan disembunyikan.
- 💡 **Insight otomatis** — aplikasi menulis sendiri temuan dari filter yang dipilih: provinsi terbanyak, jenjang dominan, status dominan, dan rasio per penduduk tertinggi/terendah.
- 🆚 **Bandingkan dua provinsi** — pilih provinsi A dan B, lihat grafik per jenjang plus tabel total sekolah, penduduk, rasio, persen negeri, APS, dan RLS berdampingan.
- ⚖️ **Rasio sekolah per penduduk** — sekolah per 10.000 penduduk (BPS 2022), biar provinsi berpenduduk banyak tidak otomatis menang.
- 📝 **Kesimpulan otomatis** — temuan utama dihitung ulang mengikuti filter yang dipilih.
- ⬇️ **Unduh hasil filter** — bawa pulang datanya dalam format CSV.

---

## ❓ Pertanyaan yang Dijawab

1. Provinsi mana yang jumlah sekolahnya paling banyak?
2. Jenjang apa yang jumlah sekolahnya paling banyak?
3. Bagaimana perbandingan sekolah negeri dan swasta?
4. Di usia berapa anak Indonesia mulai berhenti sekolah, dan provinsi mana yang tertinggal?
5. Provinsi mana yang sekolahnya paling banyak per 10.000 penduduk?
6. Bagaimana perbandingan dua provinsi pilihan pengguna?

---

## ▶️ Cara Menjalankan Lokal

```bash
git clone https://github.com/adamhasani/potret-pendidikan-indonesia.git
cd potret-pendidikan-indonesia
pip install -r requirements.txt
streamlit run app.py
```

Lalu buka alamat yang muncul di terminal, biasanya `http://localhost:8501`.

---

## 🗂️ Struktur Proyek

```text
potret-pendidikan-indonesia/
├── app.py                  # aplikasi Streamlit (satu file)
├── data.csv                # data sekolah teragregasi, 4.823 baris
├── bps_aps.csv             # Angka Partisipasi Sekolah BPS, 408 baris
├── bps_rls.csv             # Rata-rata Lama Sekolah BPS, 178 baris
├── penduduk.csv            # penduduk per provinsi BPS 2022, 34 baris
├── requirements.txt        # streamlit, pandas, plotly
├── assets/                 # screenshot dashboard untuk README ini
│   ├── dashboard-utama.svg
│   └── ketimpangan-bps.svg
└── .streamlit/
    └── config.toml         # tema warna aplikasi
```

---

## 📚 Sumber Data

| Data | Sumber | Isi |
|---|---|---|
| Sekolah se-Indonesia | [Kaggle — School Dataset IDN](https://www.kaggle.com/datasets/greegtitan/school-dataset-idn) oleh Greg Titan | 215.372 sekolah SD–SMK/SLB, diagregasi menjadi 4.823 baris per provinsi × kabupaten/kota × jenjang × status |
| Angka Partisipasi Sekolah | [BPS (Susenas)](https://www.bps.go.id/id/statistics-table/2/MzAxIzI=/angka-partisipasi-sekolah-aps-menurut-provinsi.html) | APS per provinsi × kelompok umur 7–12, 13–15, 16–18, 19–24 tahun, 2021–2023 |
| Penduduk per provinsi | [BPS — Sensus Penduduk 2022](https://sensus.bps.go.id/topik/tabular/sp2022/189/1/1) | Jumlah penduduk 34 provinsi tahun 2022, total 275.773.774 jiwa, untuk rasio sekolah per 10.000 penduduk |
| Rata-rata Lama Sekolah | [BPS](https://www.bps.go.id/id/statistics-table/2/MTQyOSMy/rata-rata-lama-sekolah-penduduk-umur-15-tahun-ke-atas-menurut-provinsi.html) | RLS penduduk 15 tahun ke atas per provinsi, 2021–2025 |

### Catatan kejujuran data

- Kolom koordinat adalah **rata-rata lokasi sekolah** dalam satu kelompok wilayah, bukan titik tiap sekolah. Sebagian koordinat baris rusak atau nyasar jauh dari kabupatennya (14 kosong, 53 di luar wilayah Indonesia, sisanya menyimpang di dalam wilayah), jadi titik peta memakai **median koordinat tiap kabupaten/kota** dari baris di dalam wilayah Indonesia agar tidak ikut nyasar; total sekolah tetap dihitung dari semua baris, dan pemeriksaannya ditampilkan di aplikasi.
- Rata-rata APS/RLS di dashboard adalah **rata-rata antarprovinsi tanpa bobot penduduk**, bukan angka nasional resmi BPS.
- Jumlah provinsi berubah dari 34 menjadi 38 pada data RLS 2024–2025 karena pemekaran Papua; lompatan nilai Papua/Papua Barat pada 2023→2024 adalah perubahan batas wilayah, bukan kenaikan pendidikan mendadak.
- Rasio per penduduk memakai **penduduk semua umur tahun 2022** dan batas 34 provinsi lama (sebelum pemekaran Papua), sejajar dengan data sekolah; bukan rasio per anak usia sekolah.
- Seri RLS yang dipakai adalah penduduk **15 tahun ke atas**, bukan RLS IPM usia 25 tahun ke atas.

---

<div align="center">

Dibuat dengan Streamlit, Pandas, dan Plotly — dari data terbuka Indonesia, untuk melihat Indonesia lebih jernih. 🇮🇩

</div>
