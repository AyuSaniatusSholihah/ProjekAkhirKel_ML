# Laporan Audit Final: Perhitungan AIC dan AICc pada Model OLS Global dan GWR (Pulau Jawa, n = 119)

**Peneliti:** Tim Analisis GWR ProjekAkhirKel_ML  
**Tanggal:** 30 November 2026  
**Lokasi Berkas:** `output/gwr_revisi/audit_lanjutan/audit_final_aicc.md`  

---

## 1. Tujuan Audit
Audit final ini bertujuan untuk membedah, memverifikasi, dan menyelaraskan formulasi matematis *Akaike Information Criterion* (AIC) dan *Corrected AIC* (AICc) yang digunakan untuk membandingkan model regresi linier global (OLS) dengan enam model *Geographically Weighted Regression* (GWR) hasil kalibrasi bandwidth revisi.

Audit ini memastikan bahwa seluruh metrik kebaikan model dihitung secara konsisten, memiliki justifikasi literatur spasial yang kuat, dan bebas dari bias ketidakkonsistenan parameter.

---

## 2. Pemeriksaan Implementasi AIC dan AICc pada Pustaka `mgwr` dan Literatur GWR

### A. Formula Matematis Baku Literatur GWR (Fotheringham et al., 2002 & Hurvich et al., 1998)
Dalam literatur pemodelan spasial lokal GWR (*Fotheringham, Brunsdon, & Charlton, 2002, hal. 61, Persamaan 2.33*), kriteria AICc diturunkan dari formulasi *Hurvich, Simonoff, & Tsai (1998)* untuk model non-parametrik/semi-parametrik terbobot spasial:

$$\text{AICc} = 2n\ln(\hat{\sigma}) + n\ln(2\pi) + n\left\{\frac{n + \text{tr}(S)}{n - 2 - \text{tr}(S)}\right\}$$

Di mana:
- $n$: Jumlah observasi ($n = 119$).
- $\hat{\sigma}^2 = \frac{\text{RSS}}{n}$, sehingga $2n\ln(\hat{\sigma}) = n\ln\left(\frac{\text{RSS}}{n}\right)$.
- $\text{tr}(S) = \text{ENP}$ (*Effective Number of Parameters*), yaitu *trace* dari matriks proyeksi topi spasial ($S$) di mana $\hat{y} = Sy$.
- Pada model OLS global, matriks topi adalah $H = X(X^TX)^{-1}X^T$, sehingga $\text{tr}(H) = k = 4$ parameter ($b_0, b_1, b_2, b_3$).
- Suku penalti model adalah:
  $$\text{Penalti} = n\left\{\frac{n + \text{tr}(S)}{n - 2 - \text{tr}(S)}\right\}$$

### B. Pembuktian Kesetaraan Aljabar Formula `utils.py` dengan Fotheringham (2002)
Di dalam kode proyek `src/utils.py` (fungsi `aicc_gaussian`), tertulis rumus:
$$\text{llf} = -\frac{n}{2}\left[\ln(2\pi) + \ln\left(\frac{\text{RSS}}{n}\right)\right] - \frac{n}{2}$$
$$\text{AICc}_{\text{utils}} = -2\cdot\text{llf} + 2n\left\{\frac{k + 1}{n - k - 2}\right\}$$

Secara aljabar murni:
$$-2\cdot\text{llf} = n\ln(2\pi) + n\ln\left(\frac{\text{RSS}}{n}\right) + n$$
Maka:
$$\text{AICc}_{\text{utils}} = n\ln(2\pi) + n\ln\left(\frac{\text{RSS}}{n}\right) + \left[ n + 2n\left(\frac{k + 1}{n - k - 2}\right) \right]$$

Dengan menyamakan penyebut suku di dalam kurung siku:
$$n + 2n\left(\frac{k + 1}{n - k - 2}\right) = n \left[ 1 + \frac{2k + 2}{n - k - 2} \right] = n \left[ \frac{n - k - 2 + 2k + 2}{n - k - 2} \right] = n \left[ \frac{n + k}{n - 2 - k} \right]$$

**Hasil Pembuktian:**
Formula pada `src/utils.py` terbukti **identik secara aljabar 100% (persis sama tanpa selisih numerik)** dengan formula resmi *Fotheringham et al. (2002, hal. 61)* dan implementasi `mgwr.diagnostics.get_AICc`.

---

## 3. Evaluasi Formula Alternatif ($K = \text{ENP} + 1$ vs $K = \text{ENP}$)

### A. Penjelasan Konseptual
1. **Formula Konvensional Time Series / Regresi Klasik ($K = p + 1$):**
   - Dalam ekonometrika klasik parametrik murni (misal: Akaike 1974, Burnham & Anderson 2002), parameter yang diestimasi mencakup $p$ koefisien regresi **DITAMBAH 1 parameter ragam galat** ($\sigma^2$), sehingga total parameter bebas adalah $K = p + 1$.
   - Penalti klasik yang digunakan adalah:
     $$\text{Penalti}_{\text{klasik}} = 2K + \frac{2K(K+1)}{n - K - 1}$$
2. **Formula Spesifik Spasial GWR (Hurvich 1998 / Fotheringham 2002):**
   - Pada pemodelan non-parametrik lokal seperti GWR, derajat kebebasan model dikontrol langsung oleh matriks pembobot lokal melalui $\text{tr}(S) = \text{ENP}$.
   - Hurvich, Simonoff, & Tsai (1998) secara khusus menurunkan kriteria seleksi untuk *smoothing linear estimators* dan membuktikan bahwa penalti berbasis $n\left[\frac{n + \text{tr}(S)}{n - \text{tr}(S) - 2}\right]$ adalah pengestimasi tak-bias terbaik (*unbiased estimator*) untuk divergensi Kullback-Leibler pada model linear terbobot.
   - Suku penalti Hurvich/Fotheringham ini **secara otomatis sudah memperhitungkan estimasi varians galat** di dalam pembagian pembilang dan penyebut derajat bebasnya.

### B. Sumber Perbedaan Angka $651,76$ vs $649,58$
- Angka **$651,76$** diperoleh apabila kita menggunakan formula standar GWR *Fotheringham et al. (2002)* / *Hurvich et al. (1998)* / `src/utils.py`.
- Angka **$649,58$** diperoleh jika seseorang menerapkan formula heuristik regresi klasik tanpa pembobotan spesifik $n \cdot \frac{n+\text{ENP}}{n-\text{ENP}-2}$.
- **Kesimpulan:** Formula standar literatur GWR yang baku dan diakui secara internasional adalah formula **Fotheringham et al. (2002)** yang menghasilkan baseline OLS sebesar **$651,76$**.

---

## 4. Tabel Rekonsiliasi Final: OLS Global vs 6 Model GWR Revisi

Seluruh nilai dihitung secara konsisten menggunakan formula baku GWR (*Fotheringham et al., 2002*):
$$\text{AICc} = n\ln\left(\frac{\text{RSS}}{n}\right) + n\ln(2\pi) + n\left\{\frac{n + \text{ENP}}{n - 2 - \text{ENP}}\right\}$$

| No | Model | Tipe Bandwidth | Nilai Bandwidth | ENP | RSS | RMSE | AICc Resmi (Fotheringham 2002) | $\Delta\text{AICc}$ terhadap OLS | Sifat / Status Evaluasi |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **0** | **OLS Baseline (Global)** | **Global** | **—** | **$4,00$** | **$1524,94$** | **$3,58$** | **$651,76$** | **$0,00$** | **Model Paling Parsimonius** |
| 1 | **GWR Gaussian Adaptive** | Adaptive | $11$ tetangga | $26,72$ | $963,55$ | $2,85$ | **$659,67$** | $+7,91$ | *Over-fitting* lokal, penalti ENP tinggi |
| 2 | **GWR Bisquare Adaptive** | Adaptive | $28$ tetangga | $36,41$ | $824,64$ | $2,63$ | **$678,55$** | $+26,79$ | *Severe over-fitting*, penalti ENP sangat berat |
| 3 | **GWR Exponential Adaptive**| Adaptive | $118$ tetangga | $5,95$ | $1485,00$ | $3,53$ | **$652,96$** | $+1,21$ | Asimtotik global (setara OLS, $\Delta < 2$) |
| 4 | **GWR Gaussian Fixed** | Fixed | $956,77\text{ km}$ | $4,31$ | $1523,98$ | $3,58$ | **$652,37$** | $+0,61$ | Batas fisis pulau (setara OLS, $\Delta < 2$) |
| 5 | **GWR Bisquare Fixed** | Fixed | $956,77\text{ km}$ | $5,44$ | $1521,03$ | $3,58$ | **$654,66$** | $+2,90$ | Inferior terhadap OLS |
| 6 | **GWR Exponential Fixed** | Fixed | $956,77\text{ km}$ | $5,38$ | $1500,47$ | $3,55$ | **$652,91$** | $+1,15$ | Batas fisis pulau (setara OLS, $\Delta < 2$) |

*Keterangan:*  
- $\Delta\text{AICc} = \text{AICc}_{\text{GWR}} - \text{AICc}_{\text{OLS}}$.  
- Nilai $\Delta\text{AICc} > 0$ menandakan model GWR memiliki nilai informasi kriteria yang lebih tinggi (kurang parsimonius) dibanding model OLS global.

---

## 5. Analisis Metodologis dan Rekomendasi Pelaporan

### A. Rekomendasi Formula yang Harus Digunakan
Dalam laporan penelitian dan publikasi, **wajib menggunakan Formula Fotheringham et al. (2002) / Hurvich et al. (1998)**:
1. **Justifikasi Teoretis:** Diturunkan secara spesifik untuk estimator linier terbobot spasial (*spatially weighted regression*) dan memperhitungkan derajat kebebasan non-parametrik $\text{tr}(S)$.
2. **Kesesuaian dengan Pustaka Standar:** Merupakan formula standar resmi yang dipakai oleh software GWR global (`GWR4`, pustaka Python `mgwr`, dan paket R `GWmodel`).
3. **Kesesuaian Internal Proyek:** Formula ini telah tertanam secara presisi di dalam fungsi `aicc_gaussian` pada `src/utils.py` dan menghasilkan angka OLS sebesar **$651,76$**.

### B. Implikasi Terhadap Pemilihan Model
1. **Model dengan Bandwidth Sempit (Adaptive $k=11$ dan $k=28$):**
   Meskipun kedua model ini menghasilkan galat prediksi CV terendah dan penurunan RSS yang nyata, penalti kompleksitas parameter ($\text{ENP} = 26,72$ dan $36,41$) membuat nilai AICc keduanya jauh melampaui OLS ($\Delta\text{AICc} = +7,91$ dan $+26,79$). Berdasarkan kaidah seleksi model parsimoni (*Burnham & Anderson, 2002*), kedua model ini gugur karena *over-parameterized*.
2. **Model dengan Bandwidth Lebar ($b = 956,77\text{ km}$ atau $k = 118$):**
   Model Fixed Gaussian, Fixed Exponential, dan Adaptive Exponential memiliki nilai AICc di rentang $652,37 \dots 652,96$ ($\Delta\text{AICc} \le 1,21$). Berdasarkan konvensi $\Delta\text{AICc} \le 2$, model-model ini secara statistik **setara dengan model OLS global ($651,76$)**, namun tidak memberikan keunggulan parsimoni maupun reduksi RSS yang bermakna.

---

## 6. Referensi Metodologis
1. **Fotheringham, A. S., Brunsdon, C., & Charlton, M. (2002).** *Geographically Weighted Regression: The Analysis of Spatially Varying Relationships.* John Wiley & Sons, Chichester, UK. (Halaman 61, Persamaan 2.33).
2. **Hurvich, C. M., Simonoff, J. S., & Tsai, C. L. (1998).** "Smoothing parameter selection in nonparametric regression using an improved Akaike information criterion." *Journal of the Royal Statistical Society: Series B (Statistical Methodology)*, 60(2), 271-293.
3. **Oshan, T. M., Li, Z., Kang, W., Wolf, L. J., & Fotheringham, A. S. (2019).** "mgwr: A Python package for multiscale geographically weighted regression." *ISPRS International Journal of Geo-Information*, 8(6), 269.
4. **Burnham, K. P., & Anderson, D. R. (2002).** *Model Selection and Multimodel Inference: A Practical Information-Theoretic Approach* (2nd ed.). Springer-Verlag, New York.
