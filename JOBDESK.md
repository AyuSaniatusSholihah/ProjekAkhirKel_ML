# Pembagian Tugas (JOBDESK.md) - Analisis OLS vs GWR Pulau Jawa 2024

Proyek: Analisis Heterogenitas Spasial Hubungan Pilar Digitalisasi IMDI 2024 terhadap Indeks Pembangunan Manusia (IPM) 2024 di 119 Kabupaten/Kota se-Pulau Jawa.

---

## 1. Naya — Model OLS, Data, EDA & Diagnostik Asumsi (Langkah 1–4)
- **Skrip:** `src/01_eksplorasi.py`, `src/03_ols.py`, `src/03b_visualisasi_ols.py`
- **Output Serah Terima:**
  - `data/data_jawa.csv` (119 baris, WGS84)
  - `output/eda/` (Tabel deskriptif, matriks korelasi, histogram distribusi, peta sebaran titik)
  - `output/tabel/tabel5_ols.csv` (Estimasi parameter OLS & VIF)
  - `output/tabel/metrik_ols.csv` (R², Adj R², F-stat, AIC, AICc, RMSE)
  - `output/tabel/tabel6_asumsi_ols.csv` (Uji KS, Shapiro-Wilk, White, Moran's I residual)
  - `output/tabel/residual_ols.csv` (Nilai fitted & residual per wilayah)
  - `output/ols/` (Plot diagnostik residual vs fitted, Q-Q plot residual, peta residual)

---

## 2. Nia — Model GWR & Seleksi Bandwidth (Langkah 5 & 6)
- **Skrip:** `src/04_gwr_model.py`
- **Tugas:**
  - Estimasi 6 kombinasi kernel spasial (Gaussian, Bisquare, Exponential) $\times$ tipe bandwidth (Fixed km & Adaptive NN).
  - Optimasi bandwidth Leave-One-Out Cross-Validation (CV) minimum via *Exhaustive Grid Search* k = 10 s.d. 118.
  - Evaluasi Fixed bandwidth pada batas bentang fisis maksimum Pulau Jawa (956,77 km).
  - Transformasi koordinat analitis ke UTM Zone 49S WGS84 (EPSG:32749, satuan km).
- **Output Serah Terima:**
  - `output/tabel/semua_kurva_cv_6model.csv` (Data kurva evaluasi CV seluruh 6 model)
  - `output/gwr_revisi/tabel/koef_lokal_gwr_gaussian_adaptive.csv` (Koefisien lokal b0–b3, SE, t-stat, p-value dua sisi, Condition Number)
  - `output/gwr_revisi/tabel/tabel7_seleksi_gwr_revisi.csv` (Ringkasan perbandingan parameter 6 model GWR)

---

## 3. April — Evaluasi Model & Uji Hipotesis (Langkah 7)
- **Skrip:** `src/04b_evaluasi.py`
- **Tugas:**
  - Seleksi model terbaik berbasis parsimoni AICc (Formula baku Fotheringham et al., 2002 / Hurvich et al., 1998).
  - Uji Heterogenitas Spasial formal per variabel menggunakan **Monte Carlo Permutasi Spasial** ($B = 1.000$ permutasi, `seed = 42`, koreksi p-value `(r+1)/(B+1)`).
  - Uji komparasi tambahan: ANOVA Leung et al. (2000) uji F3.
  - Perhitungan Local R² terboboti WLS untuk model terpilih (Gaussian Adaptive k=11).
- **Output Serah Terima:**
  - `output/gwr_revisi/tabel/local_r2_gaussian_adaptive_k11.csv` (Local R² per kabupaten/kota)
  - `output/gwr_revisi/tabel/tabel10_perbandingan_revisi.csv` (Perbandingan OLS vs GWR terbaik)
  - `output/gwr_revisi/audit_akhir_monte_carlo/` (Laporan pengujian hipotesis Monte Carlo B=1000)
  - `output/gwr_revisi/audit_lanjutan/` (Laporan audit formula AICc & perilaku Fixed bandwidth)

---

## 4. Nisa — Interpretasi & Visualisasi Spasial (Langkah 8)
- **Skrip:** `src/05_peta.py` (Peta Titik) dan `src/05_peta_choropleth.py` (Peta Choropleth Poligon BIG)
- **Tugas:**
  - Membuat Gambar 2–8 peta titik koordinat dan kurva evaluasi CV akademik.
  - Membuat peta choropleth berbasis poligon batas administrasi resmi BIG skala 1:50.000 untuk koefisien lokal X1, X2, X3, dan Local R².
  - Mengaplikasikan standar kartografi akademik: wilayah tidak signifikan ($p \ge 0,05$) diarsir abu-abu netral (`#C5C5C5`), wilayah signifikan diberi gradasi warna kontras, disertai catatan inferensial membedakan signifikansi lokal dengan hasil uji global Monte Carlo.
- **Output Serah Terima:**
  - `output/gambar/gambar2_3_persebaran.png` s.d. `gambar8_local_r2.png` (Peta titik & kurva CV)
  - `output/gambar/choropleth_koef_x1_revisi.png` (Choropleth X1, YlOrRd sekuensial)
  - `output/gambar/choropleth_koef_x2_revisi.png` (Choropleth X2, abu-abu n=113, merah n=6)
  - `output/gambar/choropleth_koef_x3_revisi.png` (Choropleth X3, abu-abu n=104, merah n=15)
  - `output/gambar/choropleth_local_r2.png` (Choropleth Local R², YlGnBu sekuensial)
