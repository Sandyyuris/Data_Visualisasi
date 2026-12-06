import os
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

# ==============================================================================
# 1. KONFIGURASI HALAMAN, TEMA GRAFIK & CSS KUSTOM
# ==============================================================================

pio.templates.default = "plotly_white"

st.set_page_config(
    page_title="Dashboard Ketimpangan Sosial Ekonomi Indonesia (2018–2024)",
    layout="wide",
    initial_sidebar_state="expanded"
)

CUSTOM_CSS = """
<style>
[data-testid="stAppViewContainer"] {
    background-color: #F8FAFC;
}

[data-testid="stHeader"] {
    background-color: rgba(248, 250, 252, 0.9);
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #EDF2F8 0%, #E4ECF5 100%);
    border-right: 1px solid #D5DFEC;
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.2rem;
}

[data-testid="stSidebar"] [role="radiogroup"] label {
    padding: 0.45rem 0.7rem;
    border-radius: 8px;
    margin-bottom: 0.25rem;
    transition: background-color 0.2s ease, transform 0.2s ease;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background-color: rgba(31, 119, 180, 0.10);
    transform: translateX(2px);
}

div[class*="st-key-card_"] {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
    padding: 1.5rem 1.75rem;
    margin-bottom: 1.25rem;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
}

div[class*="st-key-card_"]:hover {
    transform: translateY(-4px);
    box-shadow: 0 14px 28px rgba(15, 23, 42, 0.09);
    border-color: #60A5FA;
}

[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 1rem 1.2rem;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    box-shadow: 0 12px 24px rgba(15, 23, 42, 0.09);
    border-color: #60A5FA;
}

h1 {
    color: #0F172A;
    font-weight: 700 !important;
    letter-spacing: -0.02em;
}

h2, h3 {
    color: #1E293B;
    font-weight: 600 !important;
}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

PALETTE_PULAU = {
    "Jawa": "#1f77b4",
    "Sumatera": "#2ca02c",
    "Kalimantan": "#ff7f0e",
    "Sulawesi": "#9467bd",
    "Bali & Nusa Tenggara": "#17becf",
    "Maluku & Papua": "#d62728"
}

PALETTE_TIPE = {
    "Kota": "#1f77b4",
    "Kabupaten": "#ff7f0e"
}

URUTAN_KATEGORI_IPM = [
    "Rendah (<60)",
    "Sedang (60-69.99)",
    "Tinggi (70-79.99)",
    "Sangat Tinggi (>=80)"
]

PALETTE_KATEGORI_IPM = {
    "Rendah (<60)": "#d73027",
    "Sedang (60-69.99)": "#fc8d59",
    "Tinggi (70-79.99)": "#91bfdb",
    "Sangat Tinggi (>=80)": "#4575b4"
}

LABEL_INDIKATOR = {
    "IPM": "Indeks Pembangunan Manusia (Poin)",
    "Persentase_Miskin": "Persentase Penduduk Miskin (%)",
    "TPT_Total": "Tingkat Pengangguran Terbuka (%)",
    "Pengeluaran_Per_Kapita": "Pengeluaran per Kapita (Ribu Rp/Thn)"
}

KOORDINAT_38_PROV = {
    "Aceh": (4.6951, 96.7494),
    "Sumatera Utara": (2.1154, 99.5451),
    "Sumatera Barat": (-0.7399, 100.8000),
    "Riau": (0.2933, 101.7068),
    "Jambi": (-1.6101, 103.6131),
    "Sumatera Selatan": (-3.3194, 103.9144),
    "Bengkulu": (-3.7928, 102.2608),
    "Lampung": (-4.5586, 105.4068),
    "Kepulauan Bangka Belitung": (-2.7411, 106.4406),
    "Kepulauan Riau": (3.9457, 108.1429),
    "DKI Jakarta": (-6.2088, 106.8456),
    "Jawa Barat": (-6.9175, 107.6191),
    "Jawa Tengah": (-7.1510, 110.1403),
    "DI Yogyakarta": (-7.7956, 110.3695),
    "Jawa Timur": (-7.5361, 112.2384),
    "Banten": (-6.4058, 106.0640),
    "Bali": (-8.4095, 115.1889),
    "Nusa Tenggara Barat": (-8.6529, 117.3616),
    "Nusa Tenggara Timur": (-8.6574, 121.0794),
    "Kalimantan Barat": (-0.2788, 111.4753),
    "Kalimantan Tengah": (-1.6815, 113.3824),
    "Kalimantan Selatan": (-3.0926, 115.2838),
    "Kalimantan Timur": (0.5387, 116.4194),
    "Kalimantan Utara": (3.0731, 116.0414),
    "Sulawesi Utara": (0.6247, 123.9750),
    "Sulawesi Tengah": (-1.4300, 121.4456),
    "Sulawesi Selatan": (-3.6688, 119.9741),
    "Sulawesi Tenggara": (-4.1449, 122.1746),
    "Gorontalo": (0.6999, 122.4467),
    "Sulawesi Barat": (-2.8441, 119.2321),
    "Maluku": (-3.2385, 130.1453),
    "Maluku Utara": (1.5709, 127.8088),
    "Papua Barat": (-1.3361, 133.1747),
    "Papua Barat Daya": (-1.1500, 131.5000),
    "Papua": (-2.5916, 139.5000),
    "Papua Selatan": (-7.5000, 139.8000),
    "Papua Tengah": (-3.6700, 136.5000),
    "Papua Pegunungan": (-4.1000, 139.2000)
}

# ==============================================================================
# 2. LOAD DATASET DENGAN CACHE
# ==============================================================================

@st.cache_data
def load_data():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(base_dir, "dataset_final_ipm_kemiskinan_tpt_2018_2024.csv")
    df = pd.read_csv(csv_path)
    df["Tahun"] = df["Tahun"].astype(int)
    return df


df = load_data()

# ==============================================================================
# 3. SIDEBAR: NAVIGASI DAN FILTER GLOBAL
# ==============================================================================

st.sidebar.title("Navigasi Dashboard")

halaman = st.sidebar.radio(
    "Pilih Halaman:",
    [
        "1. Overview (Ringkasan Nasional)",
        "2. Analysis (Ketimpangan & Korelasi)",
        "3. Geographic & Detail (Peta 38 Provinsi)"
    ]
)

st.sidebar.markdown("---")
st.sidebar.subheader("Filter Global")

daftar_tahun = sorted(df["Tahun"].unique())

tahun_pilih = st.sidebar.select_slider(
    "Pilih Tahun Fokus:",
    options=daftar_tahun,
    value=max(daftar_tahun)
)

daftar_pulau = sorted(df["Wilayah_Pulau"].unique())

pulau_pilih = st.sidebar.multiselect(
    "Gugus Pulau:",
    options=daftar_pulau,
    default=daftar_pulau
)

daftar_tipe = ["Kota", "Kabupaten"]

tipe_pilih = st.sidebar.multiselect(
    "Tipe Wilayah:",
    options=daftar_tipe,
    default=daftar_tipe
)

df_filtered_all_years = df[
    (df["Wilayah_Pulau"].isin(pulau_pilih)) &
    (df["Tipe_Wilayah"].isin(tipe_pilih))
].copy()

df_tahun = df_filtered_all_years[
    df_filtered_all_years["Tahun"] == tahun_pilih
].copy()

df_prev = df_filtered_all_years[
    df_filtered_all_years["Tahun"] == (tahun_pilih - 1)
].copy()

st.sidebar.markdown("---")

st.sidebar.caption(
    "**Sumber Data:** Badan Pusat Statistik (BPS), 2018–2024 (diolah).\n\n"
    "**Cakupan:** 514 Kabupaten/Kota di 38 Provinsi (3.598 baris).\n\n"
    "*Catatan: TPT Lombok Utara 2018 asli kosong dari rilis BPS.*"
)

if df_tahun.empty:
    st.warning(
        "Tidak ada data yang cocok. Pilih minimal satu Gugus Pulau "
        "dan satu Tipe Wilayah di sidebar."
    )
    st.stop()


# ==============================================================================
# HALAMAN 1: OVERVIEW (RINGKASAN NASIONAL)
# ==============================================================================

if halaman.startswith("1."):
    st.title("Overview Ketimpangan Sosial Ekonomi Indonesia (2018–2024)")

    st.markdown(
        f"Menampilkan rata-rata capaian **{len(df_tahun)} Kabupaten/Kota** "
        f"di **{df_tahun['Provinsi'].nunique()} Provinsi** untuk tahun **{tahun_pilih}** "
        f"(nilai merupakan rata-rata aritmetika antar wilayah terpilih)."
    )

    c1, c2, c3, c4 = st.columns(4)

    ipm_now = df_tahun["IPM"].mean()
    miskin_now = df_tahun["Persentase_Miskin"].mean()
    tpt_now = df_tahun["TPT_Total"].mean()
    peng_now = df_tahun["Pengeluaran_Per_Kapita"].mean()

    if not df_prev.empty:
        d_ipm = f"{ipm_now - df_prev['IPM'].mean():+.2f} poin"
        d_miskin = f"{miskin_now - df_prev['Persentase_Miskin'].mean():+.2f}%"
        d_tpt = f"{tpt_now - df_prev['TPT_Total'].mean():+.2f}%"
        d_peng = f"{peng_now - df_prev['Pengeluaran_Per_Kapita'].mean():+,.0f}"
    else:
        d_ipm = d_miskin = d_tpt = d_peng = "Tahun awal (2018)"

    c1.metric("Rata-Rata IPM", f"{ipm_now:.2f}", d_ipm)
    c2.metric(
        "Rata-Rata Kemiskinan (P0)",
        f"{miskin_now:.2f}%",
        d_miskin,
        delta_color="inverse"
    )
    c3.metric(
        "Rata-Rata TPT Total",
        f"{tpt_now:.2f}%",
        d_tpt,
        delta_color="inverse"
    )
    c4.metric("Pengeluaran/Kapita (Ribu Rp)", f"{peng_now:,.0f}", d_peng)

    st.write("")

    # --- Card 1: Tren Tahunan ---
    with st.container(key="card_ov_tren"):
        st.subheader("Tren Perkembangan Indikator (2018–2024)")

        indikator_tren = st.selectbox(
            "Pilih Indikator Tren:",
            options=list(LABEL_INDIKATOR.keys()),
            format_func=lambda k: LABEL_INDIKATOR[k],
            key="overview_tren"
        )

        tren_df = df_filtered_all_years.groupby(
            "Tahun",
            as_index=False
        )[indikator_tren].mean()

        fig_tren = px.line(
            tren_df,
            x="Tahun",
            y=indikator_tren,
            markers=True,
            labels={
                "Tahun": "Tahun",
                indikator_tren: LABEL_INDIKATOR[indikator_tren]
            },
            title=f"Tren Rata-Rata {LABEL_INDIKATOR[indikator_tren]}"
        )

        fig_tren.add_vrect(
            x0=2019.8,
            x1=2021.2,
            fillcolor="red",
            opacity=0.08,
            line_width=0,
            annotation_text="Pandemi COVID-19",
            annotation_position="top left"
        )

        fig_tren.update_traces(
            line=dict(width=3, color="#1f77b4"),
            marker=dict(size=8)
        )

        fig_tren.update_layout(
            height=420,
            xaxis=dict(dtick=1),
            hovermode="x unified",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=50, b=30)
        )

        st.plotly_chart(fig_tren, use_container_width=True)

    # --- Card 2: Komposisi Kategori IPM ---
    with st.container(key="card_ov_komp"):
        st.subheader("Pergeseran Komposisi Kategori IPM (2018–2024)")

        komp = (
            df_filtered_all_years.groupby(["Tahun", "Kategori_IPM"])
            .size()
            .reset_index(name="Jumlah_Wilayah")
        )

        total_per_tahun = komp.groupby("Tahun")[
            "Jumlah_Wilayah"
        ].transform("sum")

        komp["Proporsi (%)"] = (
            komp["Jumlah_Wilayah"] / total_per_tahun * 100
        ).round(2)

        fig_komp = px.bar(
            komp,
            x="Tahun",
            y="Proporsi (%)",
            color="Kategori_IPM",
            category_orders={
                "Kategori_IPM": URUTAN_KATEGORI_IPM
            },
            color_discrete_map=PALETTE_KATEGORI_IPM,
            hover_data={
                "Jumlah_Wilayah": True,
                "Proporsi (%)": ":.1f"
            },
            title="Proporsi Kabupaten/Kota Menurut Kategori IPM BPS (%)"
        )

        fig_komp.update_layout(
            height=420,
            barmode="stack",
            xaxis=dict(dtick=1),
            yaxis=dict(range=[0, 102]),
            legend_title="Kategori IPM",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=50, b=30)
        )

        st.plotly_chart(fig_komp, use_container_width=True)

    # --- Card 3: Ringkasan Antar Gugus Pulau ---
    with st.container(key="card_ov_pulau"):
        st.subheader(f"Ringkasan Indikator per Gugus Pulau ({tahun_pilih})")

        ringkasan_pulau = (
            df_tahun.groupby("Wilayah_Pulau", as_index=False)
            .agg(
                Jumlah_Wilayah=("Kabupaten_Kota", "count"),
                Rata2_IPM=("IPM", "mean"),
                Rata2_Miskin_Persen=("Persentase_Miskin", "mean"),
                Rata2_TPT_Persen=("TPT_Total", "mean"),
                Rata2_Pengeluaran=("Pengeluaran_Per_Kapita", "mean")
            )
            .round(2)
            .sort_values("Rata2_IPM", ascending=False)
        )

        st.dataframe(
            ringkasan_pulau,
            use_container_width=True,
            hide_index=True
        )


# ==============================================================================
# HALAMAN 2: ANALYSIS (KETIMPANGAN, KORELASI & SEGMENTASI)
# ==============================================================================

elif halaman.startswith("2."):
    st.title(f"Analisis Ketimpangan, Korelasi & Segmentasi ({tahun_pilih})")

    # --- Card 1: Scatter Plot Interaktif ---
    with st.container(key="card_an_scat"):
        st.subheader("Analisis Korelasi Dua Variabel Antar Kabupaten/Kota")

        col_opt1, col_opt2 = st.columns(2)

        with col_opt1:
            x_var = st.selectbox(
                "Variabel Sumbu X:",
                options=["IPM", "Pengeluaran_Per_Kapita"],
                format_func=lambda k: LABEL_INDIKATOR[k],
                index=0
            )

        with col_opt2:
            y_var = st.selectbox(
                "Variabel Sumbu Y:",
                options=[
                    "Persentase_Miskin",
                    "TPT_Total",
                    "Pengeluaran_Per_Kapita"
                ],
                format_func=lambda k: LABEL_INDIKATOR[k],
                index=0
            )

        df_scat = df_tahun.dropna(
            subset=[x_var, y_var, "Pengeluaran_Per_Kapita"]
        ).copy()

        r_text = ""
        slope = intercept = None

        if (
            len(df_scat) >= 2
            and df_scat[x_var].nunique() > 1
            and df_scat[y_var].nunique() > 1
        ):
            r_val = np.corrcoef(
                df_scat[x_var],
                df_scat[y_var]
            )[0, 1]

            slope, intercept = np.polyfit(
                df_scat[x_var],
                df_scat[y_var],
                1
            )

            r_text = f" | Korelasi Pearson r = {r_val:.3f}"

        fig_scat = px.scatter(
            df_scat,
            x=x_var,
            y=y_var,
            color="Wilayah_Pulau",
            size="Pengeluaran_Per_Kapita",
            size_max=22,
            color_discrete_map=PALETTE_PULAU,
            hover_name="Kabupaten_Kota",
            hover_data={
                "Provinsi": True,
                "Tipe_Wilayah": True,
                "IPM": ":.2f",
                "Persentase_Miskin": ":.2f",
                "TPT_Total": ":.2f",
                "Pengeluaran_Per_Kapita": ":,.0f"
            },
            labels={
                x_var: LABEL_INDIKATOR[x_var],
                y_var: LABEL_INDIKATOR[y_var]
            },
            title=(
                f"Hubungan {LABEL_INDIKATOR[x_var]} vs "
                f"{LABEL_INDIKATOR[y_var]} ({tahun_pilih}){r_text}"
            )
        )

        if slope is not None:
            x_line = np.linspace(
                df_scat[x_var].min(),
                df_scat[x_var].max(),
                100
            )

            fig_scat.add_trace(
                go.Scatter(
                    x=x_line,
                    y=intercept + slope * x_line,
                    mode="lines",
                    name=f"Garis Tren Linear (r={r_val:.2f})",
                    line=dict(
                        color="#222222",
                        dash="dash",
                        width=2
                    )
                )
            )

        fig_scat.update_layout(
            height=480,
            legend_title="Gugus Pulau",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(fig_scat, use_container_width=True)

    # --- Card 2: Peringkat Top 10 Tertinggi & Terendah ---
    with st.container(key="card_an_rank"):
        st.subheader(f"Peringkat Top 10 Tertinggi & Terendah ({tahun_pilih})")

        indikator_rank = st.selectbox(
            "Pilih Indikator Peringkat:",
            options=list(LABEL_INDIKATOR.keys()),
            format_func=lambda k: LABEL_INDIKATOR[k],
            index=1,
            key="rank_indikator"
        )

        df_rank_valid = df_tahun.dropna(
            subset=[indikator_rank]
        ).copy()

        df_rank_valid["Label_Wilayah"] = (
            df_rank_valid["Kabupaten_Kota"]
            + " ("
            + df_rank_valid["Provinsi"]
            + ")"
        )

        # 2a: 10 Wilayah Tertinggi
        top10 = (
            df_rank_valid.nlargest(10, indikator_rank)
            .sort_values(indikator_rank, ascending=True)
        )

        fig_top = px.bar(
            top10,
            x=indikator_rank,
            y="Label_Wilayah",
            color="Wilayah_Pulau",
            orientation="h",
            text=indikator_rank,
            color_discrete_map=PALETTE_PULAU,
            labels={
                indikator_rank: LABEL_INDIKATOR[indikator_rank],
                "Label_Wilayah": ""
            },
            title=(
                f"10 Wilayah Tertinggi — "
                f"{LABEL_INDIKATOR[indikator_rank]} ({tahun_pilih})"
            )
        )

        fig_top.update_traces(
            texttemplate="%{text:.2f}",
            textposition="outside"
        )

        fig_top.update_layout(
            height=450,
            showlegend=True,
            legend_title="Gugus Pulau",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=50, t=50, b=30)
        )

        st.plotly_chart(fig_top, use_container_width=True)

        st.markdown("---")

        # 2b: 10 Wilayah Terendah
        bot10 = (
            df_rank_valid.nsmallest(10, indikator_rank)
            .sort_values(indikator_rank, ascending=False)
        )

        fig_bot = px.bar(
            bot10,
            x=indikator_rank,
            y="Label_Wilayah",
            color="Wilayah_Pulau",
            orientation="h",
            text=indikator_rank,
            color_discrete_map=PALETTE_PULAU,
            labels={
                indikator_rank: LABEL_INDIKATOR[indikator_rank],
                "Label_Wilayah": ""
            },
            title=(
                f"10 Wilayah Terendah — "
                f"{LABEL_INDIKATOR[indikator_rank]} ({tahun_pilih})"
            )
        )

        fig_bot.update_traces(
            texttemplate="%{text:.2f}",
            textposition="outside"
        )

        fig_bot.update_layout(
            height=450,
            showlegend=True,
            legend_title="Gugus Pulau",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=50, t=50, b=30)
        )

        st.plotly_chart(fig_bot, use_container_width=True)

    # --- Card 3: Segmentasi Kota vs Kabupaten ---
    with st.container(key="card_an_box"):
        st.subheader("Kesenjangan Kota vs Kabupaten per Pulau")

        urutan_pulau = (
            df_tahun.groupby("Wilayah_Pulau")["IPM"]
            .median()
            .sort_values(ascending=False)
            .index.tolist()
        )

        fig_box = px.box(
            df_tahun,
            x="Wilayah_Pulau",
            y="IPM",
            color="Tipe_Wilayah",
            category_orders={
                "Wilayah_Pulau": urutan_pulau,
                "Tipe_Wilayah": ["Kota", "Kabupaten"]
            },
            color_discrete_map=PALETTE_TIPE,
            hover_name="Kabupaten_Kota",
            labels={
                "Wilayah_Pulau": "Gugus Pulau",
                "IPM": "IPM (Poin)",
                "Tipe_Wilayah": "Tipe Wilayah"
            },
            title=f"Distribusi IPM Kota vs Kabupaten ({tahun_pilih})"
        )

        fig_box.update_layout(
            height=460,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=50, b=30)
        )

        st.plotly_chart(fig_box, use_container_width=True)

    # --- Card 4: Ketimpangan Gender TPT per Pulau ---
    with st.container(key="card_an_gen"):
        st.subheader("Ketimpangan Gender TPT per Pulau")

        df_gen = (
            df_tahun.groupby("Wilayah_Pulau", as_index=False)[
                ["TPT_Laki", "TPT_Perempuan", "TPT_Total"]
            ]
            .mean()
            .sort_values("TPT_Total", ascending=False)
        )

        df_gen_melt = df_gen.melt(
            id_vars="Wilayah_Pulau",
            value_vars=["TPT_Laki", "TPT_Perempuan"],
            var_name="Jenis_Kelamin",
            value_name="TPT (%)"
        )

        df_gen_melt["Jenis_Kelamin"] = df_gen_melt[
            "Jenis_Kelamin"
        ].replace({
            "TPT_Laki": "Laki-Laki",
            "TPT_Perempuan": "Perempuan"
        })

        fig_gen = px.bar(
            df_gen_melt,
            x="Wilayah_Pulau",
            y="TPT (%)",
            color="Jenis_Kelamin",
            barmode="group",
            text="TPT (%)",
            color_discrete_map={
                "Laki-Laki": "#1f77b4",
                "Perempuan": "#e377c2"
            },
            labels={
                "Wilayah_Pulau": "Gugus Pulau",
                "TPT (%)": "Rata-Rata TPT (%)"
            },
            title=f"Perbandingan TPT Laki-Laki vs Perempuan ({tahun_pilih})"
        )

        fig_gen.update_traces(
            texttemplate="%{text:.2f}%",
            textposition="outside"
        )

        fig_gen.update_layout(
            height=460,
            legend_title="Jenis Kelamin",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=50, b=30)
        )

        st.plotly_chart(fig_gen, use_container_width=True)


# ==============================================================================
# HALAMAN 3: GEOGRAPHIC & DETAIL (PETA 38 PROVINSI & DRILL-DOWN KAB/KOTA)
# ==============================================================================

else:
    st.title(f"Peta Geospasial 38 Provinsi & Drill-Down Wilayah ({tahun_pilih})")

    # --- Card 1: Peta Interaktif 38 Provinsi ---
    with st.container(key="card_geo_map"):
        st.subheader("Sebaran Geospasial Tingkat Provinsi")

        indikator_peta = st.selectbox(
            "Pilih Indikator untuk Ditampilkan pada Peta:",
            options=list(LABEL_INDIKATOR.keys()),
            format_func=lambda k: LABEL_INDIKATOR[k],
            index=1
        )

        df_prov = (
            df_tahun.groupby(
                ["Provinsi", "Wilayah_Pulau"],
                as_index=False
            )
            .agg(
                Jumlah_KabKota=("Kabupaten_Kota", "count"),
                IPM=("IPM", "mean"),
                Persentase_Miskin=("Persentase_Miskin", "mean"),
                TPT_Total=("TPT_Total", "mean"),
                Pengeluaran_Per_Kapita=("Pengeluaran_Per_Kapita", "mean")
            )
            .round(2)
        )

        df_prov["Lat"] = df_prov["Provinsi"].map(
            lambda p: KOORDINAT_38_PROV[p][0]
        )

        df_prov["Lon"] = df_prov["Provinsi"].map(
            lambda p: KOORDINAT_38_PROV[p][1]
        )

        df_prov_map = df_prov.dropna(
            subset=[indikator_peta, "Lat", "Lon"]
        ).copy()

        skala_warna = (
            "YlOrRd"
            if indikator_peta in ["Persentase_Miskin", "TPT_Total"]
            else "YlGnBu"
        )

        map_kwargs = dict(
            data_frame=df_prov_map,
            lat="Lat",
            lon="Lon",
            color=indikator_peta,
            size=indikator_peta,
            size_max=28,
            color_continuous_scale=skala_warna,
            hover_name="Provinsi",
            hover_data={
                "Wilayah_Pulau": True,
                "Jumlah_KabKota": True,
                "IPM": ":.2f",
                "Persentase_Miskin": ":.2f",
                "TPT_Total": ":.2f",
                "Pengeluaran_Per_Kapita": ":,.0f",
                "Lat": False,
                "Lon": False
            },
            zoom=3.8,
            center={"lat": -2.2, "lon": 118.0},
            title=(
                f"Sebaran Geospasial Rata-Rata "
                f"{LABEL_INDIKATOR[indikator_peta]} — "
                f"{df_prov_map['Provinsi'].nunique()} Provinsi ({tahun_pilih})"
            )
        )

        if hasattr(px, "scatter_map"):
            fig_map = px.scatter_map(
                **map_kwargs,
                map_style="carto-positron"
            )
        else:
            fig_map = px.scatter_mapbox(
                **map_kwargs,
                mapbox_style="carto-positron"
            )

        fig_map.update_layout(
            height=520,
            paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=45, b=0)
        )

        st.plotly_chart(fig_map, use_container_width=True)

    # --- Card 2: Grafik Drill-Down Kabupaten/Kota per Provinsi ---
    with st.container(key="card_geo_det"):
        st.subheader("Drill-Down Detail Kabupaten/Kota per Provinsi")

        daftar_prov_tersedia = sorted(
            df_tahun["Provinsi"].unique()
        )

        default_idx = (
            daftar_prov_tersedia.index("Jawa Timur")
            if "Jawa Timur" in daftar_prov_tersedia
            else 0
        )

        prov_pilih = st.selectbox(
            "Pilih Provinsi untuk Melihat Rincian Kabupaten/Kota:",
            options=daftar_prov_tersedia,
            index=default_idx
        )

        df_detail = df_tahun[
            df_tahun["Provinsi"] == prov_pilih
        ].sort_values(
            indikator_peta,
            ascending=True
        )

        fig_det = px.bar(
            df_detail,
            x=indikator_peta,
            y="Kabupaten_Kota",
            color="Tipe_Wilayah",
            orientation="h",
            text=indikator_peta,
            color_discrete_map=PALETTE_TIPE,
            labels={
                indikator_peta: LABEL_INDIKATOR[indikator_peta],
                "Kabupaten_Kota": ""
            },
            title=(
                f"Peringkat {LABEL_INDIKATOR[indikator_peta]} "
                f"di Provinsi {prov_pilih} ({tahun_pilih})"
            )
        )

        fig_det.update_traces(
            texttemplate="%{text:.2f}",
            textposition="outside"
        )

        fig_det.update_layout(
            height=max(460, len(df_detail) * 26),
            legend_title="Tipe Wilayah",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=55, t=50, b=30)
        )

        st.plotly_chart(fig_det, use_container_width=True)

    # --- Card 3: Tabel Data Lengkap & Unduh CSV ---
    with st.container(key="card_geo_tbl"):
        st.subheader(f"Tabel Data Lengkap — {prov_pilih} ({tahun_pilih})")

        kolom_tampil = [
            "Kabupaten_Kota",
            "Tipe_Wilayah",
            "IPM",
            "Kategori_IPM",
            "Persentase_Miskin",
            "Pengeluaran_Per_Kapita",
            "TPT_Laki",
            "TPT_Perempuan",
            "TPT_Total"
        ]

        st.dataframe(
            df_detail[kolom_tampil].sort_values(
                indikator_peta,
                ascending=False
            ),
            use_container_width=True,
            hide_index=True,
            height=450
        )

        csv_bytes = df_detail[kolom_tampil].to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            label=f"Unduh Data {prov_pilih} ({tahun_pilih}) (.csv)",
            data=csv_bytes,
            file_name=(
                f"detail_{prov_pilih.lower().replace(' ', '_')}_{tahun_pilih}.csv"
            ),
            mime="text/csv"
        )