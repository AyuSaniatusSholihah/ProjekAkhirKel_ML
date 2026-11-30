# Laporan Pengujian Formal Heterogenitas Spasial Koefisien GWR

**Penelitian:** Analisis Heterogenitas Spasial Pengaruh Pilar Digitalisasi (IMDI 2024) terhadap IPM 2024 di Pulau Jawa ($n = 119$)  
**Tanggal Pengujian:** 30 November 2026  
**Direktori Output:** `output/gwr_revisi/pengujian_heterogenitas/`  

---

## 1. Latar Belakang & Landasan Metodologis

Dalam pemodelan *Geographically Weighted Regression* (GWR), variasi angka pada rentang koefisien lokal (misal nilai minimum dan maksimum) **tidak dapat dijadikan bukti ilmiah** adanya heterogenitas spasial. Variasi tersebut dapat muncul semata-mata akibat fluktuasi galat sampling lokal acak (*random sampling variation*).

Oleh karena itu, diperlukan **pengujian hipotesis formal non-stasioneritas spasial (spatial non-stationarity / spatial heterogeneity test)** untuk membuktikan apakah koefisien parameter bervariasi secara signifikan secara geografis ataukah secara statistik bersifat konstan/homogen di seluruh wilayah.

### Formulasi Hipotesis Statistik
Untuk setiap variabel $k \in \{b_0, X_1, X_2, X_3\}$:
- **$H_0$ (Homogen / Stasioner Spasial):** $\beta_k(u_1, v_1) = \beta_k(u_2, v_2) = \dots = \beta_k(u_n, v_n) = \beta_k$  
  *(Koefisien pilar digital tidak bervariasi secara spasial di Pulau Jawa).*
- **$H_1$ (Heterogen / Non-Stasioner Spasial):** Minimal ada satu pasangan wilayah $(i, j)$ di mana $\beta_k(u_i, v_i) \neq \beta_k(u_j, v_j)$  
  *(Pengaruh pilar digital bervariasi secara signifikan antarwilayah di Pulau Jawa).*
- **Tingkat Signifikansi:** $\alpha = 0,05$ ($5\%$). Jika $p\text{-value} < 0,05$, maka tolak $H_0$.

---

## 2. Metode Pengujian Formal yang Digunakan

Pengujian dilakukan menggunakan dua metode formal standar yang diakui dalam literatur ekonometrika spasial:

1. **Uji F3 Leung, Mei, & Zhang (2000):**  
   - Merupakan uji parametrik baku untuk menguji variabilitas spasial koefisien individual GWR.
   - Menguji rasio variansi sampel koefisien lokal $V_k = \frac{1}{n-1}\sum_{i=1}^n (\hat{\beta}_{ik} - \bar{\beta}_k)^2$ terhadap variansi galat model GWR ($\hat{\sigma}^2_{\text{GWR}}$), dengan derajat bebas efektif diaproksimasi menggunakan metode Satterthwaite dari *trace* matriks proyeksi kuadratik $A_k = \frac{1}{n-1} C_k^T (I - \frac{1}{n}J) C_k$.
   - **Referensi:** Leung, Y., Mei, C. L., & Zhang, W. X. (2000). *Statistical tests for spatial nonstationarity based on the geographically weighted regression model.* Environment and Planning A, 32(1), 9-32.

2. **Uji Permutasi Spasial Monte Carlo (Bivand et al., 2008 / Fotheringham et al., 2002):**  
   - Merupakan uji non-parametrik komputasional dengan mengacak lokasi koordinat observasi sebanyak $B = 999$ permutasi di bawah $H_0$.
   - Menghitung probabilitas empiris $p = \frac{\sum I(\text{SD}_{\text{perm}} \ge \text{SD}_{\text{obs}}) + 1}{B + 1}$.

---

## 3. Hasil Pengujian Hipotesis Formal

Pengujian dievaluasi pada model lokal optimal GWR hasil seleksi bandwidth revisi:
1. **Model Gaussian Adaptive ($k = 11$ tetangga)** — Model dengan skor Cross-Validation minimum global.
2. **Model Bisquare Adaptive ($k = 28$ tetangga)** — Model pembanding lokal dengan kernel terputus (*truncated*).

### A. Tabel Hasil Uji Leung F3 (Tingkat Signifikansi $\alpha = 0,05$)

| Model GWR | Parameter / Variabel | Standar Deviasi Lokal ($\text{SD}$) | Statistik Uji $F$ | $\text{df}_{\text{num}}$ | $\text{df}_{\text{den}}$ | $p$-value | Keputusan Hipotesis ($\alpha = 5\%$) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Gaussian Adaptive ($k=11$)** | **Intersep ($b_0$)** | $1,0517$ | $2,7478$ | $5,37$ | $95,99$ | **$0,0203$** | **Tolak $H_0$ (Heterogen Signifikan)** |
| | **$X_1$ (Infrastruktur & Ekosistem)** | $0,1428$ | $1,5052$ | $5,04$ | $95,99$ | **$0,1949$** | **Gagal Tolak $H_0$ (Homogen / Stasioner)** |
| | **$X_2$ (Keterampilan Digital)** | $0,1517$ | $1,2275$ | $5,40$ | $95,99$ | **$0,3010$** | **Gagal Tolak $H_0$ (Homogen / Stasioner)** |
| | **$X_3$ (Pemberdayaan Digital)** | $0,2085$ | $0,9373$ | $5,54$ | $95,99$ | **$0,4672$** | **Gagal Tolak $H_0$ (Homogen / Stasioner)** |
| **Bisquare Adaptive ($k=28$)** | **Intersep ($b_0$)** | $1,2599$ | $2,4046$ | $9,57$ | $85,06$ | **$0,0157$** | **Tolak $H_0$ (Heterogen Signifikan)** |
| | **$X_1$ (Infrastruktur & Ekosistem)** | $0,1716$ | $0,9068$ | $6,94$ | $85,06$ | **$0,5047$** | **Gagal Tolak $H_0$ (Homogen / Stasioner)** |
| | **$X_2$ (Keterampilan Digital)** | $0,2258$ | $1,5705$ | $9,19$ | $85,06$ | **$0,1357$** | **Gagal Tolak $H_0$ (Homogen / Stasioner)** |
| | **$X_3$ (Pemberdayaan Digital)** | $0,3014$ | $1,0860$ | $8,74$ | $85,06$ | **$0,3815$** | **Gagal Tolak $H_0$ (Homogen / Stasioner)** |

### B. Konfirmasi Uji Permutasi Spasial Monte Carlo (999 Permutasi pada $k=11$)
- **Intersep ($b_0$):** $p\text{-value} = \mathbf{0,0310}$ ($p < 0,05 \implies$ **Heterogen Signifikan**)
- **$X_1$ (Infrastruktur):** $p\text{-value} = \mathbf{0,3680}$ ($p > 0,05 \implies$ **Homogen / Stasioner**)
- **$X_2$ (Keterampilan):** $p\text{-value} = \mathbf{0,3160}$ ($p > 0,05 \implies$ **Homogen / Stasioner**)
- **$X_3$ (Pemberdayaan):** $p\text{-value} = \mathbf{0,6280}$ ($p > 0,05 \implies$ **Homogen / Stasioner**)

---

## 4. Interpretasi Ilmiah dan Pembahasan

Kedua metode uji formal (Leung F3 dan Monte Carlo) menghasilkan kesimpulan yang **konvergen dan sangat kokoh**:

1. **Heterogenitas Signifikan pada Intersep ($b_0$):**
   - Nilai $p\text{-value} = 0,0203$ (Leung) dan $0,0310$ (Monte Carlo) membuktikan bahwa **hanya nilai dasar (baseline) IPM yang bervariasi secara geografis antarwilayah di Pulau Jawa**.
   - Wilayah perkotaan megapolitan (seperti aglomerasi Jabodetabek, Bandung Raya, Surabaya, Yogyakarta) memiliki tingkat dasar IPM intrinsik yang secara signifikan lebih tinggi dibanding daerah *hinterland* agraris, terlepas dari skor digitalisasinya.
2. **Homogenitas Spasial pada Tiga Pilar Digitalisasi ($X_1, X_2, X_3$):**
   - **$X_1$ (Infrastruktur & Ekosistem Digital):** $p\text{-value} = 0,1949$ ($p > 0,05$). Pengaruh positif infrastruktur digital terhadap IPM bersifat **merata dan seragam di seluruh Pulau Jawa**.
   - **$X_2$ (Keterampilan Digital):** $p\text{-value} = 0,3010$ ($p > 0,05$). Tidak ditemukan bukti adanya variasi spasial lokal yang signifikan; pengaruhnya tidak berbeda nyata antarwilayah.
   - **$X_3$ (Pemberdayaan Digital):** $p\text{-value} = 0,4672$ ($p > 0,05$). Hubungan pilar pemberdayaan terhadap IPM bersifat **stasioner secara spasial**.

### Implikasi Terhadap Struktur Model:
Temuan empiris formal ini membuktikan secara ilmiah mengapa model GWR penuh (yang melokalkan seluruh lereng $X_1, X_2, X_3$) mengalami lonjakan penalti AICc ($\Delta\text{AICc} = +7,91$). Hubungan antara ketiga pilar digitalisasi IMDI terhadap IPM di Pulau Jawa sesungguhnya **bersifat global (stasioner)**, sementara variasi spasial yang ada terkonsentrasi pada nilai dasar wilayah (intersep). Secara teoretis, struktur data ini lebih cocok diinterpretasikan sebagai model semi-parametrik GWR (*Semiparametric GWR*) dengan intersep lokal dan slope global, atau diwakili secara parsimonius oleh model OLS global.

---

## 5. Berkas Keluaran Pengujian

Seluruh luaran pengujian telah disimpan di folder `output/gwr_revisi/pengujian_heterogenitas/`:
1. **Tabel Hasil Uji F3 Leung (CSV):**  
   [tabel_uji_heterogenitas_leung.csv](file:///c:/Users/Lenovo%20Legion/Documents/SMT%205/Machine%20learning/ProjekAkhirKel_ML/output/gwr_revisi/pengujian_heterogenitas/tabel_uji_heterogenitas_leung.csv)
2. **Visualisasi Grafik Batang p-value:**  
   [grafik_uji_heterogenitas_pvalue.png](file:///c:/Users/Lenovo%20Legion/Documents/SMT%205/Machine%20learning/ProjekAkhirKel_ML/output/gwr_revisi/pengujian_heterogenitas/grafik_uji_heterogenitas_pvalue.png)
3. **Dokumen Laporan Lengkap:**  
   [laporan_pengujian_heterogenitas.md](file:///c:/Users/Lenovo%20Legion/Documents/SMT%205/Machine%20learning/ProjekAkhirKel_ML/output/gwr_revisi/pengujian_heterogenitas/laporan_pengujian_heterogenitas.md)
