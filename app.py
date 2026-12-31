import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Dashboard Sekolah Indonesia", layout="wide")
st.title("Dashboard Eksplorasi Data Sekolah Indonesia")
st.caption("Sumber: Kaggle School Dataset IDN (greegtitan), diakses 31 Desember 2026. "
           "Tab Ketimpangan memakai data BPS (Susenas).")

data = pd.read_csv("data.csv")  # path relatif, satu folder dengan app.py
angka = lambda n: f"{n:,.0f}".replace(",", ".")          # 215372 -> 215.372
desimal = lambda n: f"{n:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")  # 91.17 -> 91,17

# Filter sidebar: provinsi, jenjang, status + pencarian kabupaten/kota
st.sidebar.header("Filter")
hasil = data
for kolom, label in [("propinsi", "Provinsi"), ("jenjang", "Jenjang"), ("status", "Status")]:
    semua = sorted(data[kolom].unique())
    pilihan = st.sidebar.multiselect(f"Pilih {label.lower()}", semua, default=semua)
    hasil = hasil[hasil[kolom].isin(pilihan)]
cari = st.sidebar.text_input("Cari kabupaten/kota", placeholder="mis. Tegal")
if cari:
    hasil = hasil[hasil.kabupaten_kota.str.contains(cari, case=False, na=False)]

# 3 ringkasan angka (mengikuti filter)
a, b, c = st.columns(3)
a.metric("Total sekolah", angka(hasil.jumlah_sekolah.sum()))
b.metric("Jumlah kabupaten/kota", angka(hasil.kabupaten_kota.nunique()))
c.metric("Jumlah provinsi", angka(hasil.propinsi.nunique()))

# Pemeriksaan data kosong (dilipat, tidak menghalangi grafik)
with st.expander("Pemeriksaan data kosong"):
    st.dataframe(data.isna().sum().rename("jumlah kosong"))
    st.write("14 baris tanpa koordinat peta; tetap dihitung, hanya tidak tampil di peta.")

# 3 grafik mengikuti filter + peta, dalam tab
tab1, tab2, tab3, tab4, tab5 = st.tabs(["Per Provinsi", "Per Jenjang", "Negeri vs Swasta", "Peta", "Ketimpangan (BPS)"])
label_sekolah = {"jumlah_sekolah": "Jumlah sekolah", "propinsi": "Provinsi", "jenjang": "Jenjang", "status": "Status"}
per_provinsi = hasil.groupby("propinsi").jumlah_sekolah.sum().nlargest(15).sort_values().reset_index()
fig = px.bar(per_provinsi, x="jumlah_sekolah", y="propinsi", orientation="h",
             title="15 Provinsi Sekolah Terbanyak", labels=label_sekolah, text_auto=".3s")
fig.update_layout(height=560, margin=dict(l=170))
tab1.plotly_chart(fig, width='stretch')
per_jenjang = hasil.groupby("jenjang").jumlah_sekolah.sum().sort_values(ascending=False).reset_index()
tab2.plotly_chart(px.bar(per_jenjang, x="jenjang", y="jumlah_sekolah", title="Sekolah per Jenjang",
                         labels=label_sekolah, text_auto=".3s"), width='stretch')
tab3.plotly_chart(px.pie(hasil.groupby("status").jumlah_sekolah.sum().reset_index(), names="status",
                         values="jumlah_sekolah", title="Negeri vs Swasta", labels=label_sekolah),
                  width='stretch')
tab4.caption("Titik adalah rata-rata koordinat sekolah per kabupaten/kota × jenjang × status, bukan lokasi tiap sekolah.")
tab4.map(hasil.dropna(subset=["lintang", "bujur"]).rename(columns={"lintang": "lat", "bujur": "lon"})[["lat", "lon"]])

# Tab BPS: APS 2021-2023 (34 provinsi) + RLS 2021-2025 (34 lalu 38 provinsi)
aps, rls = pd.read_csv("bps_aps.csv"), pd.read_csv("bps_rls.csv")
with tab5:
    st.caption("Sumber: BPS Susenas — APS menurut provinsi & kelompok umur; RLS penduduk 15 tahun ke atas. "
               "Data BPS ini nasional, tidak mengikuti filter sidebar.")
    tahun = st.selectbox("Tahun APS", sorted(aps.tahun.unique()), index=2)
    a = aps[aps.tahun == tahun]
    aps1618 = a[a.kelompok_umur == "16-18"].sort_values("aps")
    fig = px.bar(aps1618, x="aps", y="provinsi", orientation="h",
                 title=f"APS usia 16-18 per provinsi, {tahun} (%)",
                 labels={"aps": "APS (%)", "provinsi": "Provinsi"}, text=aps1618.aps.map(desimal))
    fig.update_layout(height=900, margin=dict(l=190), yaxis=dict(tickmode="linear", dtick=1))
    fig.update_traces(textposition="outside")
    st.plotly_chart(fig, width='stretch')
    rata_aps = a.groupby("kelompok_umur").aps.mean().reindex(["7-12", "13-15", "16-18", "19-24"]).reset_index()
    st.plotly_chart(px.line(rata_aps, x="kelompok_umur", y="aps", markers=True,
                            title=f"Rata-rata APS antarprovinsi menurut kelompok umur, {tahun} (%)",
                            labels={"aps": "Rata-rata APS (%)", "kelompok_umur": "Kelompok umur"}),
                    width='stretch')
    r25 = rls[rls.tahun == 2025].sort_values("rls")
    fig = px.bar(r25, x="rls", y="provinsi", orientation="h", title="Rata-rata lama sekolah 2025 (tahun)",
                 labels={"rls": "Rata-rata lama sekolah (tahun)", "provinsi": "Provinsi"},
                 text=r25.rls.map(desimal))
    fig.update_layout(height=980, margin=dict(l=190), yaxis=dict(tickmode="linear", dtick=1))
    fig.update_traces(textposition="outside")
    st.plotly_chart(fig, width='stretch')
    st.plotly_chart(px.line(rls.groupby("tahun").rls.mean().reset_index(), x="tahun", y="rls", markers=True,
                            title="Rata-rata RLS antarprovinsi 2021-2025 (tahun)",
                            labels={"rls": "Rata-rata RLS (tahun)", "tahun": "Tahun"}),
                    width='stretch')
    st.write("Catatan: 2021-2023 mencakup 34 provinsi, 2024-2025 38 provinsi sesudah pemekaran Papua; "
             "lompatan Papua/Papua Barat 2023 ke 2024 adalah perubahan batas wilayah, bukan kenaikan pendidikan. "
             "Rata-rata APS/RLS di sini adalah rata-rata antarprovinsi tanpa bobot penduduk, bukan angka nasional BPS.")

# Tabel + unduh hasil filter
st.subheader("Data hasil filter")
st.caption(f"{angka(len(hasil))} baris (provinsi × kabupaten/kota × jenjang × status).")
st.dataframe(hasil.rename(columns={"propinsi": "provinsi"}), width='stretch')
st.download_button("Unduh hasil filter (CSV)", hasil.to_csv(index=False), "hasil_filter.csv", "text/csv")

# Kesimpulan: poin 1-3 dihitung dari hasil filter, poin 4-5 dari data BPS nasional
st.subheader("Kesimpulan")
if hasil.empty or hasil.jumlah_sekolah.sum() == 0:
    st.write("Tidak ada data pada filter yang dipilih — longgarkan filter di sidebar untuk melihat kesimpulan.")
else:
    total = hasil.jumlah_sekolah.sum()
    prov = hasil.groupby("propinsi").jumlah_sekolah.sum().sort_values(ascending=False)
    jenj = hasil.groupby("jenjang").jumlah_sekolah.sum().sort_values(ascending=False)
    stat = hasil.groupby("status").jumlah_sekolah.sum().sort_values(ascending=False)
    st.write(f"1. Pada filter terpilih, sekolah terbanyak di {prov.index[0]} ({angka(prov.iloc[0])} dari "
             f"{angka(total)} sekolah, {desimal(prov.iloc[0] / total * 100)}%). "
             f"2. Jenjang terbanyak {jenj.index[0]} ({angka(jenj.iloc[0])}, {desimal(jenj.iloc[0] / total * 100)}%). "
             f"3. Status terbanyak {stat.index[0]} ({angka(stat.iloc[0])}, {desimal(stat.iloc[0] / total * 100)}%)"
             + (f", berbanding {stat.index[1]} {angka(stat.iloc[1])} ({desimal(stat.iloc[1] / total * 100)}%). "
                if len(stat) > 1 else ". ")
             + "4. Ketimpangan (BPS, nasional): APS 2023 hampir merata di usia 7-12 (rata-rata antarprovinsi 98,8%), "
               "tapi anjlok di usia 16-18 (rata-rata 75,5%; DI Yogyakarta 91,17% vs Papua 64,15%) dan 19-24 (28,3%) "
               "— anak mulai berhenti sekolah sesudah SMP. "
               "5. RLS 2025 tertinggi DKI Jakarta 11,58 tahun, terendah Papua Pegunungan 4,76 tahun — selisih 6,82 tahun, "
               "hampir dua jenjang pendidikan.")
