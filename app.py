import pandas as pd
import plotly.express as px
import streamlit as st
st.set_page_config(page_title="Dashboard Sekolah Indonesia", layout="wide")
st.title("Dashboard Eksplorasi Data Sekolah Indonesia")
st.caption("Sumber: Kaggle School Dataset IDN (greegtitan), diakses 31 Desember 2026. "
           "Tab Ketimpangan memakai data BPS (Susenas); rasio memakai penduduk BPS 2022.")
data = pd.read_csv("data.csv")
angka = lambda n: f"{n:,.0f}".replace(",", ".")
desimal = lambda n: f"{n:,.2f}".translate(str.maketrans(",.", ".,"))
# Filter
st.sidebar.header("Filter")
hasil = data
for kolom in ["propinsi", "jenjang", "status"]:
    semua = sorted(data[kolom].unique())
    pilihan = st.sidebar.multiselect(f"Pilih {kolom.replace('propinsi', 'provinsi')}", semua, default=semua)
    hasil = hasil[hasil[kolom].isin(pilihan)]
cari = st.sidebar.text_input("Cari kabupaten/kota", placeholder="mis. Tegal")
dasar = hasil
if cari:
    hasil = hasil[hasil.kabupaten_kota.str.contains(cari, case=False, na=False)]
def jumlah(kolom):
    return hasil.groupby(kolom).jumlah_sekolah.sum().sort_values(ascending=False)
penduduk = pd.read_csv("penduduk.csv").set_index("propinsi").penduduk
# Ringkasan
ringkasan = [("Total sekolah", hasil.jumlah_sekolah.sum()),
             ("Jumlah kabupaten/kota", hasil.kabupaten_kota.nunique()),
             ("Jumlah provinsi", hasil.propinsi.nunique())]
for kolom, (label, nilai) in zip(st.columns(3), ringkasan):
    kolom.metric(label, angka(nilai))
# Insight otomatis
total = hasil.jumlah_sekolah.sum()
if total:
    prov, jenj, stat = jumlah("propinsi"), jumlah("jenjang"), jumlah("status")
    per_provinsi = dasar[dasar.propinsi.isin(hasil.propinsi.unique())].groupby("propinsi").jumlah_sekolah.sum()
    rasio = (per_provinsi / penduduk[per_provinsi.index] * 10000).sort_values(ascending=False)
    persen = lambda n: desimal(n / total * 100)
    st.info(f"💡 **Insight otomatis** — Sekolah terbanyak di **{prov.index[0]}** ({persen(prov.iloc[0])}% dari filter ini), "
            f"didominasi jenjang **{jenj.index[0]}** ({persen(jenj.iloc[0])}%) dan status **{stat.index[0]}** ({persen(stat.iloc[0])}%). "
            f"Per 10.000 penduduk, rasio tertinggi **{rasio.index[0]}** ({desimal(rasio.iloc[0])} sekolah)"
            + (f", terendah **{rasio.index[-1]}** ({desimal(rasio.iloc[-1])} sekolah)." if len(rasio) > 1 else "."))
# Pemeriksaan data kosong
with st.expander("Pemeriksaan data kosong"):
    st.dataframe(data.isna().sum().rename("jumlah kosong"))
    st.write("67 baris tanpa koordinat valid (14 kosong, 53 di luar wilayah Indonesia); "
             "tetap dihitung, hanya tidak tampil di peta.")
# Grafik
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(
    ["Per Provinsi", "Per Jenjang", "Negeri vs Swasta", "Peta", "Ketimpangan (BPS)",
     "Bandingkan Provinsi", "Rasio per Penduduk"])
label = {"jumlah_sekolah": "Jumlah sekolah", "propinsi": "Provinsi", "jenjang": "Jenjang", "status": "Status"}
def tampil(tab, fig, tinggi=None, margin=None):
    if tinggi: fig.update_layout(height=tinggi, margin=dict(l=margin))
    tab.plotly_chart(fig, width="stretch")
tampil(tab1, px.bar(jumlah("propinsi").head(15).sort_values().reset_index(), x="jumlah_sekolah", y="propinsi",
                    orientation="h", title="15 Provinsi Sekolah Terbanyak", labels=label, text_auto=".3s"), 560, 170)
tampil(tab2, px.bar(jumlah("jenjang").reset_index(), x="jenjang", y="jumlah_sekolah",
                    title="Sekolah per Jenjang", labels=label, text_auto=".3s"))
tampil(tab3, px.pie(jumlah("status").reset_index(), names="status", values="jumlah_sekolah",
                    title="Negeri vs Swasta", labels=label))
tab4.caption("Satu titik per kabupaten/kota; ukuran titik mengikuti total sekolah pada filter terpilih.")
peta = hasil[hasil.lintang.between(-11, 6) & hasil.bujur.between(95, 141)]
peta = peta.assign(x=peta.lintang * peta.jumlah_sekolah, y=peta.bujur * peta.jumlah_sekolah)
peta = peta.groupby(["propinsi", "kabupaten_kota"], as_index=False)[["jumlah_sekolah", "x", "y"]].sum()
peta["lintang"], peta["bujur"] = peta.x / peta.jumlah_sekolah, peta.y / peta.jumlah_sekolah
fig = px.scatter_map(peta, lat="lintang", lon="bujur", size="jumlah_sekolah", size_max=22, opacity=0.7,
                     hover_name="kabupaten_kota", hover_data={"propinsi": True, "jumlah_sekolah": ":,",
                     "lintang": False, "bujur": False}, labels={"propinsi": "Provinsi", "jumlah_sekolah": "Total sekolah"},
                     center={"lat": -2.5, "lon": 118}, zoom=4, height=640,
                     map_style="open-street-map", title="Sebaran Sekolah di Indonesia")
fig.update_layout(margin=dict(l=0, r=0, t=40, b=0))
tab4.plotly_chart(fig, width="stretch")
# Ketimpangan (BPS)
aps, rls = pd.read_csv("bps_aps.csv"), pd.read_csv("bps_rls.csv")
def bar_provinsi(df, kolom, judul, nama, tinggi):
    fig = px.bar(df.sort_values(kolom), x=kolom, y="provinsi", orientation="h", title=judul,
                 labels={kolom: nama, "provinsi": "Provinsi"}, text=df.sort_values(kolom)[kolom].map(desimal))
    fig.update_layout(height=tinggi, margin=dict(l=190), yaxis=dict(tickmode="linear", dtick=1))
    fig.update_traces(textposition="outside")
    st.plotly_chart(fig, width="stretch")
def garis(df, x, y, judul, nama_x, nama_y):
    st.plotly_chart(px.line(df, x=x, y=y, markers=True, title=judul, labels={x: nama_x, y: nama_y}), width="stretch")
with tab5:
    st.caption("Sumber: BPS Susenas — APS menurut provinsi & kelompok umur; RLS penduduk 15 tahun ke atas. "
               "Data BPS ini nasional, tidak mengikuti filter sidebar.")
    tahun = st.selectbox("Tahun APS", sorted(aps.tahun.unique()), index=2)
    a = aps[aps.tahun == tahun]
    bar_provinsi(a[a.kelompok_umur == "16-18"], "aps", f"APS usia 16-18 per provinsi, {tahun} (%)", "APS (%)", 900)
    garis(a.groupby("kelompok_umur").aps.mean().reindex(["7-12", "13-15", "16-18", "19-24"]).reset_index(),
          "kelompok_umur", "aps", f"Rata-rata APS antarprovinsi menurut kelompok umur, {tahun} (%)",
          "Kelompok umur", "Rata-rata APS (%)")
    bar_provinsi(rls[rls.tahun == 2025], "rls", "Rata-rata lama sekolah 2025 (tahun)",
                 "Rata-rata lama sekolah (tahun)", 980)
    garis(rls.groupby("tahun").rls.mean().reset_index(), "tahun", "rls",
          "Rata-rata RLS antarprovinsi 2021-2025 (tahun)", "Tahun", "Rata-rata RLS (tahun)")
    st.write("Catatan: 2021-2023 mencakup 34 provinsi, 2024-2025 38 provinsi sesudah pemekaran Papua; "
             "lompatan Papua/Papua Barat 2023 ke 2024 adalah perubahan batas wilayah, bukan kenaikan pendidikan. "
             "Rata-rata APS/RLS di sini adalah rata-rata antarprovinsi tanpa bobot penduduk, bukan angka nasional BPS.")
# Bandingkan provinsi
with tab6:
    st.caption("Perbandingan memakai data keseluruhan, tidak mengikuti filter sidebar.")
    semua_provinsi = sorted(data.propinsi.unique())
    kolom_a, kolom_b = st.columns(2)
    pilihan = [kolom_a.selectbox("Provinsi A", semua_provinsi, index=semua_provinsi.index("Jawa Barat")),
               kolom_b.selectbox("Provinsi B", semua_provinsi, index=semua_provinsi.index("Jawa Tengah"))]
    banding = data[data.propinsi.isin(pilihan)].groupby(["propinsi", "jenjang"]).jumlah_sekolah.sum().reset_index()
    st.plotly_chart(px.bar(banding, x="jenjang", y="jumlah_sekolah", color="propinsi", barmode="group",
                           title="Jumlah sekolah per jenjang", labels=label), width="stretch")
    nama_bps = {"D.I. Yogyakarta": "DI Yogyakarta", "D.K.I. Jakarta": "DKI Jakarta"}
    aps16 = aps[(aps.tahun == 2023) & (aps.kelompok_umur == "16-18")].set_index("provinsi").aps
    rls25 = rls[rls.tahun == 2025].set_index("provinsi").rls
    baris = {}
    for p in pilihan:
        d = data[data.propinsi == p]
        tot = d.jumlah_sekolah.sum()
        baris[p] = [angka(tot), angka(penduduk[p]), desimal(tot / penduduk[p] * 10000),
                    desimal(d[d.status == "Negeri"].jumlah_sekolah.sum() / tot * 100) + "%",
                    desimal(aps16[nama_bps.get(p, p)]) + "%", desimal(rls25[nama_bps.get(p, p)])]
    st.dataframe(pd.DataFrame(baris, index=["Total sekolah", "Penduduk 2022 (BPS)",
                 "Sekolah per 10.000 penduduk", "Sekolah negeri", "APS usia 16-18, 2023 (%)",
                 "Rata-rata lama sekolah 2025 (tahun)"]), width="stretch")
# Rasio per penduduk
with tab7:
    st.caption("Sekolah per 10.000 penduduk — penduduk BPS 2022 (semua umur, 34 provinsi sebelum pemekaran Papua), "
               "mengikuti filter provinsi/jenjang/status (pencarian kabupaten/kota tidak ikut). "
               "Provinsi berpenduduk sedikit bisa tampak tinggi walau sekolahnya sedikit.")
    r = dasar[dasar.propinsi.isin(hasil.propinsi.unique())].groupby("propinsi").jumlah_sekolah.sum().reset_index()
    if r.empty:
        st.write("Tidak ada data pada filter yang dipilih.")
    else:
        r["rasio"] = r.jumlah_sekolah / r.propinsi.map(penduduk) * 10000
        r = r.sort_values("rasio")
        fig = px.bar(r, x="rasio", y="propinsi", orientation="h", title="Sekolah per 10.000 penduduk",
                     labels={"rasio": "Sekolah per 10.000 penduduk", "propinsi": "Provinsi"}, text=r.rasio.map(desimal))
        fig.update_layout(height=900, margin=dict(l=170), yaxis=dict(tickmode="linear", dtick=1))
        fig.update_traces(textposition="outside")
        st.plotly_chart(fig, width="stretch")
# Data hasil filter
st.subheader("Data hasil filter")
st.caption(f"{angka(len(hasil))} baris (provinsi × kabupaten/kota × jenjang × status).")
st.dataframe(hasil.rename(columns={"propinsi": "provinsi"}), width="stretch")
st.download_button("Unduh hasil filter (CSV)", hasil.to_csv(index=False), "hasil_filter.csv", "text/csv")
# Kesimpulan
st.subheader("Kesimpulan")
if not total:
    st.write("Tidak ada data pada filter yang dipilih — longgarkan filter di sidebar untuk melihat kesimpulan.")
else:
    st.write(f"1. Pada filter terpilih, sekolah terbanyak di {prov.index[0]} ({angka(prov.iloc[0])} dari "
             f"{angka(total)} sekolah, {persen(prov.iloc[0])}%). "
             f"2. Jenjang terbanyak {jenj.index[0]} ({angka(jenj.iloc[0])}, {persen(jenj.iloc[0])}%). "
             f"3. Status terbanyak {stat.index[0]} ({angka(stat.iloc[0])}, {persen(stat.iloc[0])}%)"
             + (f", berbanding {stat.index[1]} {angka(stat.iloc[1])} ({persen(stat.iloc[1])}%). " if len(stat) > 1 else ". ")
             + "4. Ketimpangan (BPS, nasional): APS 2023 hampir merata di usia 7-12 (rata-rata antarprovinsi 98,8%), "
               "tapi anjlok di usia 16-18 (rata-rata 75,5%; DI Yogyakarta 91,17% vs Papua 64,15%) dan 19-24 (28,3%) "
               "— anak mulai berhenti sekolah sesudah SMP. "
               "5. RLS 2025 tertinggi DKI Jakarta 11,58 tahun, terendah Papua Pegunungan 4,76 tahun — selisih 6,82 tahun, "
               "hampir dua jenjang pendidikan.")
