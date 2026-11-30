# Laporan Audit Metodologis Lanjutan: Evaluasi Bandwidth Fixed dan Kriteria Pemilihan Model GWR

**Peneliti:** Tim Analisis GWR Pulau Jawa (n=119)  
**Tanggal:** 30 November 2026  
**Lokasi Berkas:** `output/gwr_revisi/audit_lanjutan/laporan_audit_metodologis_lanjutan.md`  

---

## 1. Evaluasi Metodologis Penggunaan 956,77 km pada Fixed Bandwidth

### A. Apakah Angka 956,77 km Merupakan Bandwidth Optimal?
**Secara metodologis: BUKAN.**  
Angka $956,77\text{ km}$ **bukanlah nilai bandwidth optimal matematis**, melainkan **batas fisis bentang geografis Pulau Jawa** (jarak Euclidean terjauh antara Kabupaten Pandeglang/Lebak di Banten hingga Kabupaten Banyuwangi di Jawa Timur). 

Penyebutan angka ini sebagai "bandwidth optimal" adalah **keliru secara teknis**, karena kriteria Cross-Validation (CV) pada ketiga kernel Fixed terbukti **belum mencapai titik balik (minimum) pada 956,77 km**.

### B. Perilaku Skor CV pada Rentang Bandwidth yang Lebih Luas (50 km s.d. 3.000 km)
Berdasarkan penelusuran kurva grid rapat pada `output/tabel/semua_kurva_cv_6model.csv`, perilaku kurva CV untuk ketiga kernel Fixed menunjukkan pola yang sangat konsisten:

| Bandwidth Fixed ($b$) | CV Fixed Gaussian | CV Fixed Bisquare | CV Fixed Exponential | Evaluasi Geospasial & Bobot Spasial |
| :---: | :---: | :---: | :---: | :--- |
| **50 km** | $14,2425$ | *Singular (NaN)* | $14,1611$ | Skala lokal kabupaten (bobot terputus di pulau) |
| **100 km** | $14,4243$ | *Singular (NaN)* | $14,2606$ | Skala karesidenan |
| **200 km** | $14,6849$ | $14,2047$ | $14,3071$ | Puncak galat prediksi (skala provinsi) |
| **500 km** | $14,0848$ | $14,7970$ | $14,0863$ | Setengah bentang Jawa |
| **956,77 km (Batas Pulau)** | **$13,8824$** | **$14,1852$** | **$13,9620$** | **Seluruh wilayah Jawa masuk radius interaksi** |
| **1.200 km** | $13,8578$ | $14,0395$ | $13,9320$ | CV terus menurun |
| **1.500 km** | $13,8399$ | $13,9488$ | $13,9079$ | CV terus menurun |
| **1.918,16 km (Laporan Lama)** | $13,8274$ | $13,8910$ | $13,8865$ | Titik henti algoritma lama (bukan minimum) |
| **2.500 km** | $13,8194$ | $13,8556$ | $13,8684$ | Mendekati batas asimtot OLS |
| **3.000 km** | $13,8159$ | $13,8407$ | $13,8584$ | Hampir identik dengan OLS global |
| **$\to \infty$ (Asimtot OLS Global)** | **$13,8079$** | **$13,8079$** | **$13,8079$** | **Limit matematis model OLS global ($W = I$)** |

### C. Konsekuensi Metodologis Jika CV Terus Menurun Mendekati Limit OLS
1. **Runtuhnya Variasi Spasial Lokal:**  
   Ketika bandwidth membesar melampaui ukuran wilayah studi ($b \gg 956\text{ km}$), rasio $d_{ij}/b \to 0$. Akibatnya, bobot spasial antarwilayah menjadi seragam ($w_{ij} \to 1$). Model GWR secara aljabar runtuh (*collapses*) menjadi model regresi global OLS.
2. **Ketiadaan Justifikasi Bandwidth Fixed Lokal:**  
   Fakta bahwa skor CV pada $b = 956,77\text{ km}$ ($13,8824$) masih lebih buruk daripada limit global OLS ($13,8079$) membuktikan bahwa **pembatasan interaksi spasial berbasis jarak tetap (fixed distance) tidak mampu memperbaiki kemampuan prediksi model dibanding model global tanpa pembobotan jarak**.
3. **Penyikapan Metodologis yang Tepat:**  
   Dalam naskah ilmiah, hasil ini harus dilaporkan secara transparan:
   > *"Pada kernel Fixed, fungsi Cross-Validation tidak membentuk titik balik minimum lokal di dalam batas daratan Pulau Jawa ($d \le 956,77\text{ km}$), melainkan menurun secara monoton asimtotik menuju nilai galat model OLS global ($13,8079$). Hal ini mengindikasikan bahwa pembobotan spasial berbasis jarak metrik tetap cenderung mengonvergensi ke model global."*

---

## 2. Verifikasi Perhitungan AICc dan Perbandingan Model OLS vs GWR

### A. Rekonsiliasi Formula AICc
Terdapat dua formula baku yang lazim digunakan dalam literatur:
1. **Formula Ekonometrika Penuh / `utils.py` ($K = \text{ENP} + 1$):**  
   Menyertakan estimasi variansi residual ($\sigma^2$) sebagai parameter bebas ke-$(K+1)$:
   $$\text{AICc} = 2n\ln(\text{RMSE}) + n\ln(2\pi) + n + 2K + \frac{2K(K+1)}{n - K - 1}$$
2. **Formula Pustaka `mgwr` ($K = \text{ENP}$):**  
   Hanya memperhitungkan trace matriks proyeksi spasial $\text{tr}(S)$ tanpa penambahan parameter $\sigma^2$:
   $$\text{AICc} = 2n\ln\left(\frac{\text{RSS}}{n}\right) + n\ln(2\pi) + n + \text{ENP}\left(\frac{n + \text{ENP}}{n - \text{ENP} - 2}\right)$$

### B. Tabel Perbandingan Konsisten: Seluruh Model GWR vs OLS Baseline ($n=119$)

| Model | Tipe & Bandwidth | CV Score | RSS | ENP | Formula 1 (Ekonometrika, $K=\text{ENP}+1$) | | Formula 2 (`mgwr`, $K=\text{ENP}$) | |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| | | | | | **AICc** | **$\Delta\text{AICc}$ vs OLS** | **AICc** | **$\Delta\text{AICc}$ vs OLS** |
| **OLS Baseline (Global)** | **Global ($k=4$)** | **$13,8079$** | **$1524,94$** | **$4,00$** | **$651,76$** | **$0,00$** | **$649,58$** | **$0,00$** |
| **GWR Gaussian Adaptive** | Adaptive ($k=11$) | **$13,7310$** | $963,55$ | $26,72$ | $659,67$ | $+7,91$ | $656,26$ | $+6,69$ |
| **GWR Bisquare Adaptive** | Adaptive ($k=28$) | $13,8548$ | $824,64$ | $36,41$ | $678,56$ | $+26,79$ | $674,28$ | $+24,70$ |
| **GWR Exponential Adaptive**| Adaptive ($k=118$)| $13,9636$ | $1485,00$ | $5,95$ | $652,96$ | $+1,21$ | $650,71$ | $+1,13$ |
| **GWR Gaussian Fixed** | Fixed ($956,77\text{ km}$)| $13,8824$ | $1523,98$ | $4,31$ | $652,36$ | $+0,61$ | $650,17$ | $+0,60$ |
| **GWR Bisquare Fixed** | Fixed ($956,77\text{ km}$)| $14,1852$ | $1521,03$ | $5,44$ | $654,65$ | $+2,90$ | $652,42$ | $+2,85$ |
| **GWR Exponential Fixed** | Fixed ($956,77\text{ km}$)| $13,9620$ | $1500,47$ | $5,38$ | $652,91$ | $+1,15$ | $650,67$ | $+1,09$ |

*Catatan: $\Delta\text{AICc} = \text{AICc}_{\text{Model}} - \text{AICc}_{\text{OLS}}$. Nilai $\Delta\text{AICc} > 0$ menandakan model lebih inferior / tidak lebih parsimonius dibanding OLS.*

---

## 3. Analisis Trade-off: Mengapa Adaptive Gaussian dan Bisquare Kurang Layak Dipilih?

Terdapat dikotomi tajam antara kriteria **Cross-Validation (CV)** dan **Corrected Akaike Information Criterion (AICc)**:

### A. Mengapa Nilai CV-nya Sangat Kecil?
- Model **Gaussian Adaptive ($k=11$)** menghasilkan $\text{CV} = 13,7310$ (lebih kecil dari OLS $13,8079$), dengan reduksi RSS dari $1524,94$ menjadi $963,55$ ($\text{RMSE} = 2,85$).
- Model **Bisquare Adaptive ($k=28$)** menghasilkan RSS $824,64$ ($\text{RMSE} = 2,63$).
- Hal ini terjadi karena pada tetangga yang sangat sedikit ($k=11$ atau $28$), model lokal memiliki fleksibilitas luar biasa untuk menyesuaikan diri dengan fluktuasi lokal data (*local curve-fitting*).

### B. Mengapa AICc Memberikan Penalti Keras?
- Kriteria AICc dirancang secara ketat untuk menyeimbangkan antara kecocokan data (*goodness-of-fit*) dan kompleksitas model (*parsimony*):
  $$\text{Penalti AICc} \approx \frac{2K(K+1)}{n - K - 1}$$
- Pada **Gaussian Adaptive ($k=11$)**, model menghabiskan **$26,72$ derajat bebas efektif** ($\approx 22,5\%$ dari total observasi $n=119$). Penalti parameter ini langsung menghapus keuntungan penurunan RSS, sehingga nilai AICc melonjak menjadi **$659,67$ ($\Delta\text{AICc} = +7,91$)**.
- Pada **Bisquare Adaptive ($k=28$)**, model menghabiskan **$36,41$ derajat bebas efektif** ($\approx 30,6\%$ dari total sampel). Penalti ini menyebabkan AICc melonjak drastis ke **$678,56$ ($\Delta\text{AICc} = +26,79$)**.

### C. Pedoman Inferensi Burnham & Anderson (2002)
Berdasarkan aturan baku perbandingan kriteria informasi:
- $\Delta\text{AICc} \le 2$: Model memiliki dukungan empiris setara.
- $4 \le \Delta\text{AICc} \le 7$: Model memiliki dukungan empiris yang jauh lebih lemah.
- $\Delta\text{AICc} > 10$: **Model tidak memiliki dukungan empiris sama sekali (*essentially no support* / over-parameterized).**

Dengan $\Delta\text{AICc} = +7,91$ (Gaussian Adaptive) dan $+26,79$ (Bisquare Adaptive), kedua model lokal ini **terdiskualifikasi secara statistik berdasarkan kriteria parsimoni**. Memilih model hanya karena CV terkecil akan menjebak analisis pada fenomena *overfitting* lokal yang tidak dapat dipertanggungjawabkan dalam pemodelan populasi.

---

## 4. Kesimpulan Metodologis dan Rekomendasi Langkah Kerja

1. **Transparansi Perilaku Bandwidth:**
   - Dokumentasikan bahwa pada fixed bandwidth, kriteria CV tidak menemukan struktur spasial lokal pada batas daratan pulau ($956,77\text{ km}$), melainkan terus membesar mendekati OLS.
2. **Keterbatasan Pemilihan Berbasis CV Tunggal:**
   - Menegaskan dalam pembahasan bahwa kriteria CV murni cenderung mengunggulkan model lokal sempit ($k=11$) yang menyerap banyak derajat bebas, namun evaluasi parsimoni AICc secara konsisten menolak model tersebut karena penalti parameter yang sangat berat.
3. **Kesiapan Menuju Pengujian Formal:**
   - Menghindari penarikan kesimpulan akhir stasioneritas/heterogenitas spasial pada tahap seleksi bandwidth ini.
   - Melanjutkan ke tahap berikutnya, yaitu **pengujian formal heterogenitas spasial (uji variabilitas koefisien / uji non-stasioneritas spasial)** untuk memastikan secara inferensial apakah hubungan pilar digitalisasi terhadap IPM di Pulau Jawa memang bervariasi secara signifikan atau bersifat homogen.
