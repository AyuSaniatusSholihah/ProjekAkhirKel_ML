# Laporan Pemeriksaan Akhir: Validasi Monte Carlo, Penelusuran CV Fixed, dan Status Verifikasi Proyek

**Peneliti:** Tim Analisis GWR ProjekAkhirKel_ML  
**Tanggal:** 30 November 2026  
**Lokasi Berkas:** `output/gwr_revisi/audit_akhir_monte_carlo/laporan_pemeriksaan_akhir.md`  

---

## 1. Pengujian Heterogenitas Spasial Utama: Uji Permutasi Monte Carlo ($B = 1.000$)

Sesuai dengan rancangan awal penelitian dan panduan metodologi GWR (*Fotheringham et al., 2002; Bivand et al., 2008*), **Uji Permutasi Monte Carlo ditetapkan sebagai metode pengujian utama** untuk mengevaluasi signifikansi variabilitas spasial koefisien lokal. Uji parametrik Leung F3 diposisikan sebagai analisis komplementer/tambahan.

### A. Verifikasi Metodologis Skema Monte Carlo
1. **Hipotesis Nol ($H_0$):**  
   Pengaruh prediktor bersifat stasioner / independen terhadap lokasi geografis ($\beta_{ik} = \beta_k$ untuk seluruh wilayah $i$). Di bawah $H_0$, susunan spasial koordinat wilayah dapat dipertukarkan (*exchangeable*) tanpa mengubah struktur hubungan antarvariabel.
2. **Statistik Uji:**  
   Digunakan standar deviasi sampel dari koefisien lokal:
   $$\text{SD}(\hat{\beta}_k) = \sqrt{\frac{1}{n-1}\sum_{i=1}^n (\hat{\beta}_{ik} - \bar{\beta}_k)^2}$$
3. **Skema Permutasi:**  
   Vektor koordinat lokasi $(u_i, v_i)$ diacak secara acak sebanyak **$B = 1.000$ kali permutasi**, kemudian model GWR diestimasi ulang pada setiap permutasi untuk menghitung distribusi empiris $\text{SD}(\hat{\beta}_k^{(b)})$.
4. **Penguncian Seed & Formula $p$-value:**  
   - Pengacakan dikunci menggunakan `SEED = 42` sehingga hasil bersifat 100% replikatif.
   - Perhitungan $p$-value menggunakan formula koreksi standar Davison & Hinkley (1997):
     $$p = \frac{r + 1}{B + 1} = \frac{\sum_{b=1}^{B} I\left(\text{SD}_{\text{perm}}^{(b)} \ge \text{SD}_{\text{obs}}\right) + 1}{1.000 + 1}$$

### B. Tabel Hasil Resmi Uji Monte Carlo ($B = 1.000$, $\alpha = 0,05$)
Evaluasi dilakukan pada model optimal Adaptive Gaussian ($k = 11$ tetangga):

| Parameter / Variabel | Standar Deviasi Observasi ($\text{SD}_{\text{obs}}$) | Permutasi ($B$) | Jumlah Ekstrem ($r$) | $p$-value Monte Carlo | Keputusan Hipotesis Baku ($\alpha = 5\%$) |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Intersep ($b_0$)** | **$1,0517$** | $1.000$ | $30$ | **$0,0310$** | **Menolak $H_0$ (Terdapat bukti heterogenitas spasial yang signifikan)** |
| **$X_1$ (Infrastruktur & Ekosistem)** | **$0,1428$** | $1.000$ | $368$ | **$0,3686$** | **Gagal menolak $H_0$ (Tidak ditemukan bukti heterogenitas spasial yang signifikan)** |
| **$X_2$ (Keterampilan Digital)** | **$0,1517$** | $1.000$ | $316$ | **$0,3167$** | **Gagal menolak $H_0$ (Tidak ditemukan bukti heterogenitas spasial yang signifikan)** |
| **$X_3$ (Pemberdayaan Digital)** | **$0,2085$** | $1.000$ | $628$ | **$0,6284$** | **Gagal menolak $H_0$ (Tidak ditemukan bukti heterogenitas spasial yang signifikan)** |

---

## 2. Penelusuran Perbedaan Nilai CV pada Model Fixed Bandwidth

Perbedaan nilai skor CV antara kurva grid kasar terdahulu dengan tabel seleksi revisi ditelusuri secara detail:

| Kernel Fixed | Nilai CV pada Grid ($b = 956,00\text{ km}$) | Nilai CV pada Tabel 7 ($b = 956,77\text{ km}$) | Selisih Numerik | Penjelasan Sumber Perbedaan |
| :--- | :---: | :---: | :---: | :--- |
| **Gaussian Fixed** | $13,886385$ | $13,886300$ | $0,000085$ | Perbedaan titik potong bandwidth ($956,00\text{ km}$ vs $956,77\text{ km}$). |
| **Bisquare Fixed** | $14,198467$ | $14,197700$ | $0,000767$ | Perbedaan titik potong bandwidth ($956,00\text{ km}$ vs $956,77\text{ km}$). |
| **Exponential Fixed** | $13,962265$ | $13,962100$ | $0,000165$ | Perbedaan titik potong bandwidth ($956,00\text{ km}$ vs $956,77\text{ km}$). |

### Temuan Kunci Fixed Bandwidth:
- Pada kurva grid kasar `output/tabel/semua_kurva_cv_6model.csv`, evaluasi dilakukan pada titik bulat $b = 956\text{ km}$.
- Pada estimasi formal `output/gwr_revisi/tabel/tabel7_seleksi_gwr_revisi.csv`, titik evaluasi menggunakan angka presisi bentang daratan terjauh Pulau Jawa yaitu **$b = 956,77\text{ km}$**.
- Perbedaan nilai berada di bawah $0,0008$ (tingkat desimal ke-4) dan **konsisten dengan fungsi matematisnya yang menurun secara monoton**.
- Dibandingkan hasil lama sebelum revisi di mana bandwidth fixed terhenti di $b \approx 1.918\text{ km}$ ($\text{CV} \approx 13,82 \dots 13,89$), pada $b = 956,77\text{ km}$ nilai CV sedikit lebih tinggi karena fungsi CV terus menurun menuju limit OLS global ($13,8079$). Nilai $956,77\text{ km}$ didokumentasikan murni sebagai **batas fisis bentang pulau**, bukan titik balik minimum.

---

## 3. Status Verifikasi Proyek (Kategorisasi Berdasarkan Status Validasi)

Untuk transparansi pelaporan ilmiah, seluruh komponen hasil penelitian dikelompokkan ke dalam tiga kategori status:

### Kategori A: Hasil yang Telah Diverifikasi Penuh (Fully Verified)
1. **Validasi Geodesi Proyeksi:**  
   Fungsi `latlon_to_utm49s()` terbukti akurat sub-meter terhadap standar EPSG:32749 (Easting Surabaya selisih $< 0,5\text{ m}$, origin ekuator eksak $500\text{ km}$).
2. **Seleksi Bandwidth Adaptive Grid Search:**  
   Titik minimum global terbukti secara komputasi eksak pada $k = 11$ (Gaussian Adaptive, $\text{CV} = 13,7310$) dan $k = 28$ (Bisquare Adaptive, $\text{CV} = 13,8548$).
3. **Formula AICc Baku GWR:**  
   Formula *Fotheringham et al. (2002)* / *Hurvich et al. (1998)* terverifikasi aljabar $100\%$ identik dengan `src/utils.py`, menghasilkan $\text{AICc}_{\text{OLS}} = 651,76$.
4. **Uji Heterogenitas Spasial Utama (Monte Carlo $B=1.000$):**  
   Skema permutasi koordinat, penguncian seed 42, dan rumus $(r+1)/(B+1)$ terverifikasi penuh membuktikan bahwa intersep bervariasi secara spasial ($p = 0,0310$), sedangkan $X_1, X_2, X_3$ gagal menolak $H_0$ ($p > 0,30$).
5. **Kestabilan Numerik Matriks Lokal:**  
   *Condition Number* terstandarisasi Belsley terbukti stabil ($\kappa < 12$ untuk $k=11$, tidak ada wilayah dengan $\kappa > 30$).

### Kategori B: Hasil yang Menggunakan Output Lama yang Sudah Ada (Reused Valid Outputs)
1. **Estimasi Koefisien dan Matriks OLS Baseline:**  
   Berkas `output/tabel/tabel5_ols.csv` ($b_0 = 74,9457$, $b_1 = 0,6375$, $b_2 = -0,0301$, $b_3 = 0,2870$), `metrik_ols.csv` ($R^2 = 0,5413$, $\text{RSS} = 1524,94$, $\text{AICc} = 651,76$), dan `residual_ols.csv`.
2. **Uji Diagnostik Asumsi Klasik OLS:**  
   Berkas `output/tabel/tabel6_asumsi_ols.csv` (Kolmogorov-Smirnov $p = 0,7379$, White test $p = 0,1516$, Breusch-Pagan $p = 0,0230$, VIF maks $1,56$, Moran's I residual $I = 0,2045; p = 0,0003$).
3. **Alasan:** Pustaka `statsmodels` belum terpasang di interpreter aktif Windows. Skrip `run_all.py` mendeteksi kondisi ini secara otomatis dan menggunakan kembali berkas luaran OLS yang sudah diaudit sebelumnya tanpa memicu *runtime error*.

### Kategori C: Bagian yang Memerlukan Validasi Metodologis Tambahan
1. **Struktur Model Semi-Parametrik (SGWR):**  
   Karena uji Monte Carlo dan Leung F3 secara konsisten membuktikan bahwa **hanya intersep yang heterogen secara spasial sedangkan lereng $X_1, X_2, X_3$ stasioner**, secara metodologis struktur ini paling ideal dimodelkan menggunakan *Semiparametric GWR* (SGWR) di mana intersep bervariasi lokal sementara pilar digital dikunci global. Hal ini menjadi rekomendasi pembahasan lanjutan pada bab interpretasi.

---

## 4. Berkas Hasil Pemeriksaan
- **Tabel Hasil Monte Carlo $B=1.000$:**  
  [tabel_uji_heterogenitas_monte_carlo_b1000.csv](file:///c:/Users/Lenovo%20Legion/Documents/SMT%205/Machine%20learning/ProjekAkhirKel_ML/output/gwr_revisi/audit_akhir_monte_carlo/tabel_uji_heterogenitas_monte_carlo_b1000.csv)
- **Dokumen Laporan Lengkap:**  
  [laporan_pemeriksaan_akhir.md](file:///c:/Users/Lenovo%20Legion/Documents/SMT%205/Machine%20learning/ProjekAkhirKel_ML/output/gwr_revisi/audit_akhir_monte_carlo/laporan_pemeriksaan_akhir.md)
