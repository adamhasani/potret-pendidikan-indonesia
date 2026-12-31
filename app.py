import pandas as pd
import plotly.express as px
import streamlit as st

WARNA = ["#2563EB", "#F97316", "#16A34A", "#9333EA", "#E11D48", "#0891B2", "#CA8A04", "#DB2777",
         "#65A30D", "#4F46E5", "#0D9488", "#EA580C", "#7C3AED", "#0284C7", "#BE185D"]
px.defaults.color_discrete_sequence = WARNA
WARNA_JENJANG = dict(zip(["SD", "SMP", "SMA", "SMK", "SLB", "SDLB", "SMPLB", "SMLB"], WARNA))
WARNA_STATUS = {"Negeri": "#2563EB", "Swasta": "#F97316"}
st.set_page_config(page_title="Potret Pendidikan Indonesia", layout="wide")
st.title("Potret Pendidikan Indonesia")
st.caption("Dashboard eksplorasi data sekolah Indonesia. Sumber: Kaggle School Dataset IDN (greegtitan), "
           "diakses 31 Desember 2026; tab Ketimpangan memakai data BPS (Susenas), rasio memakai penduduk BPS 2022.")
data = pd.read_csv("data.csv")
aps, rls = pd.read_csv("bps_aps.csv"), pd.read_csv("bps_rls.csv")
penduduk = pd.read_csv("penduduk.csv").set_index("propinsi").penduduk
angka = lambda n: f"{n:,.0f}".replace(",", ".")
desimal = lambda n: f"{n:,.2f}".translate(str.maketrans(",.", ".,"))
JENJANG = ["SD", "SMP", "SMA", "SMK", "SLB", "SDLB", "SMPLB", "SMLB"]
# Filter
st.sidebar.header("Filter")
hasil = data
for kolom, nama in [("propinsi", "provinsi"), ("jenjang", "jenjang"), ("status", "status")]:
    semua = [j for j in JENJANG if j in data.jenjang.values] if kolom == "jenjang" else sorted(data[kolom].unique())
    hasil = hasil[hasil[kolom].isin(st.sidebar.multiselect(f"Pilih {nama}", semua, default=semua))]
dasar = hasil
cari = st.sidebar.text_input("Cari kabupaten/kota", placeholder="mis. Tegal")
if cari:
    hasil = hasil[hasil.kabupaten_kota.str.contains(cari, case=False, na=False)]
def jumlah(kolom):
    return hasil.groupby(kolom).jumlah_sekolah.sum().sort_values(ascending=False)
per_provinsi = dasar[dasar.propinsi.isin(hasil.propinsi.unique())].groupby("propinsi").jumlah_sekolah.sum()
rasio_prov = (per_provinsi / penduduk[per_provinsi.index] * 10000).sort_values(ascending=False)
total = hasil.jumlah_sekolah.sum()
# Ringkasan
ringkasan = [("Total sekolah", total), ("Jumlah kabupaten/kota", hasil.kabupaten_kota.nunique()),
             ("Jumlah provinsi", hasil.propinsi.nunique())]
for kolom, (label, nilai) in zip(st.columns(3), ringkasan):
    kolom.metric(label, angka(nilai))
# Insight otomatis
if total:
    prov, jenj, stat = jumlah("propinsi"), jumlah("jenjang"), jumlah("status")
    persen = lambda n: desimal(n / total * 100)
    st.info(f"💡 **Insight otomatis** — Sekolah terbanyak di **{prov.index[0]}** ({persen(prov.iloc[0])}% dari filter ini), "
            f"didominasi jenjang **{jenj.index[0]}** ({persen(jenj.iloc[0])}%) dan status **{stat.index[0]}** ({persen(stat.iloc[0])}%). "
            f"Per 10.000 penduduk, rasio tertinggi **{rasio_prov.index[0]}** ({desimal(rasio_prov.iloc[0])} sekolah)"
            + (f", terendah **{rasio_prov.index[-1]}** ({desimal(rasio_prov.iloc[-1])} sekolah)." if len(rasio_prov) > 1 else "."))
# Pemeriksaan data kosong
with st.expander("Pemeriksaan data kosong"):
    st.dataframe(data.isna().sum().rename("Jumlah kosong").rename_axis("Kolom"))
    st.write("Sebagian koordinat baris rusak atau nyasar jauh dari kabupatennya (14 kosong, 53 di luar wilayah "
             "Indonesia, sisanya menyimpang di dalam wilayah). Titik peta memakai median koordinat tiap "
             "kabupaten/kota dari baris di dalam wilayah Indonesia, jadi tidak ikut nyasar; total sekolah "
             "tetap dihitung dari semua baris.")
# Grafik
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(
    ["Per Provinsi", "Per Jenjang", "Negeri vs Swasta", "Peta", "Ketimpangan (BPS)",
     "Bandingkan Provinsi", "Rasio per Penduduk"])
label = {"jumlah_sekolah": "Jumlah sekolah", "propinsi": "Provinsi", "jenjang": "Jenjang", "status": "Status"}
def tampil(tab, fig, tinggi=500, margin=40):
    fig.update_layout(height=tinggi, margin=dict(l=margin, r=30, t=50, b=40), separators=",.")
    tab.plotly_chart(fig, width="stretch")
prov15 = jumlah("propinsi").head(15).sort_values().reset_index()
fig = px.bar(prov15, x="jumlah_sekolah", y="propinsi", orientation="h", labels=label, color="propinsi",
             title="15 Provinsi Sekolah Terbanyak", text=prov15.jumlah_sekolah.map(angka))
fig.update_traces(textposition="inside", insidetextanchor="end")
fig.update_layout(showlegend=False)
tampil(tab1, fig, 560, 170)
per_jenjang = jumlah("jenjang").reindex(JENJANG).dropna().reset_index()
fig = px.bar(per_jenjang, x="jenjang", y="jumlah_sekolah", labels=label, color="jenjang", color_discrete_map=WARNA_JENJANG,
             title="Sekolah per Jenjang", text=per_jenjang.jumlah_sekolah.map(angka))
fig.update_traces(textposition="outside")
fig.update_layout(showlegend=False)
tampil(tab2, fig)
per_status = jumlah("status").reset_index()
fig = px.pie(per_status, names="status", values="jumlah_sekolah", title="Negeri vs Swasta", labels=label, hole=0.45,
             color="status", color_discrete_map=WARNA_STATUS)
fig.update_traces(text=[desimal(n / total * 100) + "%" if total else "" for n in per_status.jumlah_sekolah],
                  textinfo="text")
tampil(tab3, fig)
# Peta
tab4.caption("Satu titik per kabupaten/kota; posisi titik adalah median koordinat kabupaten/kota itu, "
             "ukuran dan totalnya mengikuti filter terpilih.")
titik = (data[data.lintang.between(-11, 6) & data.bujur.between(95, 141)]
         .groupby(["propinsi", "kabupaten_kota"], as_index=False)[["lintang", "bujur"]].median())
peta = (hasil.groupby(["propinsi", "kabupaten_kota"], as_index=False).jumlah_sekolah.sum()
        .merge(titik, on=["propinsi", "kabupaten_kota"], how="left").dropna(subset=["lintang", "bujur"]))
fig = px.scatter_map(peta, lat="lintang", lon="bujur", size="jumlah_sekolah", color="jumlah_sekolah", color_continuous_scale="Turbo", size_max=24, opacity=0.8,
                     hover_name="kabupaten_kota", center={"lat": -2.5, "lon": 118}, zoom=4, height=640,
                     hover_data={"propinsi": True, "jumlah_sekolah": ":,", "lintang": False, "bujur": False},
                     labels={"propinsi": "Provinsi", "jumlah_sekolah": "Total sekolah"},
                     map_style="open-street-map", title="Sebaran Sekolah di Indonesia")
fig.update_layout(margin=dict(l=0, r=0, t=40, b=0), separators=",.")
tab4.plotly_chart(fig, width="stretch")
# Ketimpangan (BPS)
def bar_provinsi(df, kolom, judul, nama, tinggi):
    df = df.sort_values(kolom)
    fig = px.bar(df, x=kolom, y="provinsi", orientation="h", title=judul, text=df[kolom].map(desimal), color="provinsi",
                 labels={kolom: nama, "provinsi": "Provinsi"})
    fig.update_layout(height=tinggi, margin=dict(l=190, r=70, t=50, b=40), separators=",.",
                      yaxis=dict(tickmode="linear", dtick=1), showlegend=False)
    fig.update_traces(textposition="outside")
    st.plotly_chart(fig, width="stretch")
def garis(df, x, y, judul, nama_x, nama_y):
    fig = px.line(df, x=x, y=y, markers=True, title=judul, labels={x: nama_x, y: nama_y})
    fig.update_traces(line=dict(color="#2563EB", width=3), marker=dict(size=11, color=WARNA[:len(df)], line=dict(color="white", width=1)))
    fig.update_layout(height=420, margin=dict(l=60, r=30, t=50, b=40), separators=",.")
    if x == "tahun":
        fig.update_xaxes(dtick=1, tickformat="d")
    st.plotly_chart(fig, width="stretch")
with tab5:
    st.caption("Sumber: BPS Susenas — APS menurut provinsi & kelompok umur; RLS penduduk 15 tahun ke atas. "
               "Data BPS ini nasional, tidak mengikuti filter sidebar.")
    tahun_list = sorted(aps.tahun.unique())
    tahun = st.columns(3)[0].selectbox("Tahun APS", tahun_list, index=len(tahun_list) - 1)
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
    fig = px.bar(banding, x="jenjang", y="jumlah_sekolah", color="propinsi", barmode="group", labels=label, color_discrete_sequence=["#2563EB", "#F97316"],
                 title="Jumlah sekolah per jenjang", category_orders={"jenjang": JENJANG})
    fig.update_layout(height=500, margin=dict(l=60, r=30, t=50, b=40), separators=",.", bargap=0.35, bargroupgap=0.1)
    st.plotly_chart(fig, width="stretch")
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
    if rasio_prov.empty:
        st.write("Tidak ada data pada filter yang dipilih.")
    else:
        r = rasio_prov.rename("rasio").rename_axis("provinsi").reset_index()
        bar_provinsi(r, "rasio", "Sekolah per 10.000 penduduk", "Sekolah per 10.000 penduduk", 900)
# Data hasil filter
st.subheader("Data hasil filter")
st.caption(f"{angka(len(hasil))} baris (provinsi × kabupaten/kota × jenjang × status).")
tabel = hasil.rename(columns={"propinsi": "Provinsi", "kabupaten_kota": "Kabupaten/Kota", "jenjang": "Jenjang",
                              "status": "Status", "jumlah_sekolah": "Jumlah sekolah",
                              "lintang": "Lintang", "bujur": "Bujur"}).copy()
tabel[["Lintang", "Bujur"]] = tabel[["Lintang", "Bujur"]].round(4)
st.dataframe(tabel, width="stretch", hide_index=True)
st.download_button("Unduh hasil filter (CSV)", hasil.to_csv(index=False), "hasil_filter.csv", "text/csv")
# Kesimpulan
st.subheader("Kesimpulan")
if not total:
    st.write("Tidak ada data pada filter yang dipilih — longgarkan filter di sidebar untuk melihat kesimpulan.")
else:
    st.markdown(f"""
1. Pada filter terpilih, sekolah terbanyak di **{prov.index[0]}** ({angka(prov.iloc[0])} dari {angka(total)} sekolah, {persen(prov.iloc[0])}%).
2. Jenjang terbanyak **{jenj.index[0]}** ({angka(jenj.iloc[0])}, {persen(jenj.iloc[0])}%).
3. Status terbanyak **{stat.index[0]}** ({angka(stat.iloc[0])}, {persen(stat.iloc[0])}%){f", berbanding {stat.index[1]} {angka(stat.iloc[1])} ({persen(stat.iloc[1])}%)" if len(stat) > 1 else ""}.
4. Ketimpangan (BPS, nasional): APS 2023 hampir merata di usia 7-12 (rata-rata antarprovinsi 98,8%), tapi anjlok di usia 16-18 (rata-rata 75,5%; DI Yogyakarta 91,17% vs Papua 64,15%) dan 19-24 (28,3%) — anak mulai berhenti sekolah sesudah SMP.
5. RLS 2025 tertinggi DKI Jakarta 11,58 tahun, terendah Papua Pegunungan 4,76 tahun — selisih 6,82 tahun, hampir dua jenjang pendidikan.
""")
