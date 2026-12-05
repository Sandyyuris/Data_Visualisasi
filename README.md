# Dashboard Ketimpangan Sosial Ekonomi Indonesia (2018–2024)

Dashboard interaktif berbasis **Streamlit** dan **Plotly** untuk memvisualisasikan perkembangan serta ketimpangan indikator sosial ekonomi di **514 Kabupaten/Kota pada 38 Provinsi di Indonesia** periode **2018–2024**.

## Indikator Utama

1. **Indeks Pembangunan Manusia (IPM)** — metode baru (poin) dan kategori standar BPS.
2. **Persentase Penduduk Miskin (P0)** — persentase penduduk di bawah garis kemiskinan (%).
3. **Pengeluaran per Kapita Disesuaikan** — daya beli riil masyarakat (ribu rupiah/orang/tahun).
4. **Tingkat Pengangguran Terbuka (TPT)** — total serta rincian menurut jenis kelamin (laki-laki dan perempuan) (%).

## Fitur Dashboard (3 Halaman)

1. **Overview (Ringkasan Nasional):** Kartu KPI tahunan dengan perubahan dari tahun sebelumnya, tren nasional 2018–2024 (dilengkapi penanda periode pandemi COVID-19), pergeseran komposisi kategori IPM, dan tabel ringkasan per gugus pulau.
2. **Analysis (Ketimpangan & Korelasi):** *Scatter plot* interaktif antar variabel dengan garis tren linear dan nilai korelasi Pearson ($r$), peringkat Top 10 tertinggi & terendah kabupaten/kota, *boxplot* kesenjangan Kota vs Kabupaten, serta perbandingan TPT laki-laki vs perempuan per gugus pulau.
3. **Geographic & Detail (Peta 38 Provinsi):** Peta interaktif sebaran indikator di seluruh 38 provinsi Indonesia (termasuk 4 provinsi pemekaran Papua), panel *drill-down* peringkat kabupaten/kota per provinsi, tabel data lengkap, dan tombol unduh data hasil filter (`.csv`).

## Struktur Folder Proyek

Pastikan struktur file dalam folder proyek tersusun seperti berikut:

```text
dashboard_interaktif/
├── .streamlit/
│   └── config.toml
├── app.py
├── dataset_final_ipm_kemiskinan_tpt_2018_2024.csv
├── requirements.txt
└── README.md
```

## Prasyarat

- **Python** versi 3.10 hingga 3.12 (disarankan).
- **pip** (manajer paket Python, biasanya sudah terpasang bersama Python).
- Koneksi internet (hanya dibutuhkan saat instalasi library pertama kali dan untuk memuat peta dasar `carto-positron`).

## Cara Menjalankan Secara Lokal (`localhost`)

### 1. Unduh atau Clone Repository
Jika menggunakan Git, jalankan perintah berikut di Terminal / Command Prompt:

```bash
git clone https://github.com/<username-github>/<nama-repository>.git
cd <nama-repository>
```

Atau jika file sudah ada di komputer (misalnya di folder `dashboard_interaktif`), buka Terminal / Command Prompt lalu arahkan ke folder tersebut:

```bash
cd "D:\Semester 5\Data Visualisasi\dashboard_interaktif"
```

### 2. Buat Virtual Environment (Opsional, Disarankan)
Langkah ini mencegah bentrok versi library dengan proyek Python lainnya.

**Windows (Command Prompt / PowerShell):**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instal Library yang Dibutuhkan
Jalankan perintah berikut untuk menginstal `streamlit`, `pandas`, `numpy`, dan `plotly`:

```bash
pip install -r requirements.txt
```

### 4. Jalankan Aplikasi Streamlit
Jalankan perintah berikut dari dalam folder proyek:

```bash
streamlit run app.py
```

### 5. Buka di Browser
Setelah server aktif, browser biasanya akan terbuka otomatis. Jika tidak terbuka otomatis, salin dan buka alamat berikut di browser (Chrome/Edge/Firefox):

```text
http://localhost:8501
```

### 6. Menghentikan Server Lokal
Kembali ke jendela Terminal / Command Prompt tempat Streamlit berjalan, lalu tekan **`Ctrl + C`**.

## Catatan Troubleshooting

- **Perintah `streamlit` tidak dikenali:** Jalankan menggunakan modul Python secara langsung:
  ```bash
  python -m streamlit run app.py
  ```

## Sumber Data

- **Sumber:** Badan Pusat Statistik (BPS) Republik Indonesia, periode 2018–2024 (diolah).
- **Cakupan:** 3.598 baris observasi (514 Kabupaten/Kota x 7 tahun) pada 38 Provinsi dan 6 Gugus Pulau.
- **Catatan Integritas Data:** Terdapat 1 nilai kosong (`NaN`) pada indikator TPT Kabupaten Lombok Utara tahun 2018 yang memang tidak tersedia pada rilis resmi BPS dan dipertahankan apa adanya.