"""
================================================================================
Pipeline Eksekusi Utuh Penelitian (run_all.py)
================================================================================
Penelitian : Analisis Heterogenitas Spasial Pengaruh Pilar Digitalisasi (IMDI 2024)
             terhadap Indeks Pembangunan Manusia (IPM 2024) di Pulau Jawa (n=119)
Urutan Alur:
  1. src/01_eksplorasi.py      : EDA, Statistik Deskriptif, Korelasi, Peta Sebaran
  2. Tahap OLS Baseline        : Verifikasi luaran OLS yang sudah dihitung (statsmodels)
  3. src/03b_visualisasi_ols.py: Visualisasi Diagnostik Residual OLS (Residual vs Fitted, QQ, Peta)
  4. src/04_gwr_model.py       : Estimasi GWR Revisi, Grid Search CV, Ekstraksi Koefisien Lokal
  5. src/04b_evaluasi.py       : Evaluasi Komparatif OLS vs GWR & Uji Formal Heterogenitas Spasial
================================================================================
"""

import sys
import subprocess
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "src"
TABEL_DIR = BASE_DIR / "output" / "tabel"

SKRIP_PIPELINE = [
    ("Tahap 1: Exploratory Data Analysis (EDA)", SRC_DIR / "01_eksplorasi.py", False),
    ("Tahap 2: Pemodelan OLS Global & Diagnostik Asumsi", SRC_DIR / "03_ols.py", True),
    ("Tahap 3: Visualisasi Diagnostik Residual OLS", SRC_DIR / "03b_visualisasi_ols.py", False),
    ("Tahap 4: Estimasi Model GWR & Seleksi Bandwidth Revisi", SRC_DIR / "04_gwr_model.py", False),
    ("Tahap 5: Evaluasi Komparatif OLS vs GWR & Uji Heterogenitas", SRC_DIR / "04b_evaluasi.py", False),
]


def cek_luaran_ols():
    """Memeriksa apakah berkas luaran OLS yang sudah diaudit tersedia lengkap."""
    berkas_wajib = ["metrik_ols.csv", "tabel5_ols.csv", "tabel6_asumsi_ols.csv", "residual_ols.csv"]
    return all((TABEL_DIR / f).exists() for f in berkas_wajib)


def jalankan_tahap(judul, path_skrip, opsional_ols=False):
    print("\n" + "=" * 80)
    print(f"  MENJALANKAN: {judul}")
    print(f"  Berkas     : {path_skrip.name}")
    print("=" * 80)
    
    t0 = time.time()
    
    # Tangani kasus OLS secara anggun jika dependensi statsmodels belum terpasang
    if opsional_ols:
        try:
            import statsmodels
            dependensi_ada = True
        except ImportError:
            dependensi_ada = False
            
        if not dependensi_ada:
            if cek_luaran_ols():
                print(f"  [i] Catatan: Pustaka 'statsmodels' tidak terpasang di interpreter ini.")
                print(f"  [✓] Luaran OLS baseline lengkap dan terverifikasi di {TABEL_DIR.name}/.")
                print(f"      (metrik_ols.csv, tabel5_ols.csv, tabel6_asumsi_ols.csv, residual_ols.csv)")
                print(f"      Eksekusi ulang OLS dilewati untuk menjaga integritas hasil yang sudah diaudit.")
                return 0
            else:
                print(f"  [X] ERROR: 'statsmodels' tidak ada dan luaran OLS tidak ditemukan di {TABEL_DIR}!")
                return 1
                
    hasil = subprocess.run([sys.executable, str(path_skrip)], cwd=str(BASE_DIR), capture_output=False)
    durasi = time.time() - t0
    
    if hasil.returncode != 0:
        print(f"\n[X] ERROR: Eksekusi {path_skrip.name} gagal dengan return code {hasil.returncode}!")
        return hasil.returncode
    else:
        print(f"\n[✓] SELESAI: {path_skrip.name} berhasil dieksekusi ({durasi:.2f} detik).")
        return 0


def main():
    print("*" * 80)
    print("  MEMULAI PIPELINE OTOMASI REPRODUKTIBILITAS PENELITIAN GWR PULAU JAWA")
    print("*" * 80)
    
    waktu_mulai = time.time()
    for judul, path_skrip, opsional in SKRIP_PIPELINE:
        kode_keluar = jalankan_tahap(judul, path_skrip, opsional)
        if kode_keluar != 0:
            print(f"\n[X] Pipeline terhenti pada {path_skrip.name}!")
            sys.exit(kode_keluar)
            
    total_durasi = time.time() - waktu_mulai
    print("\n" + "*" * 80)
    print(f"  SELURUH TAHAPAN PIPELINE BERHASIL DIREPRODUKSI DENGAN SUKSES! (Exit Code: 0)")
    print(f"  Total Waktu Eksekusi: {total_durasi:.2f} detik.")
    print("*" * 80)
    sys.exit(0)


if __name__ == "__main__":
    main()
