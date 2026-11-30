"""
Fungsi bersama untuk langkah OLS/GWR/Moran/EDA (src/utils.py).

Penelitian: Analisis OLS vs GWR Pengaruh Pilar Digitalisasi (IMDI 2024)
            terhadap Indeks Pembangunan Manusia (IPM 2024) di Pulau Jawa (n=119)
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config


def latlon_to_utm49s(lon, lat):
    """
    Transformasi analitis koordinat geografis WGS84 ke UTM Zone 49S (EPSG:32749).
    Mengembalikan koordinat dalam satuan Kilometer (km).
    """
    a = 6378137.0
    f = 1.0 / 298.257223563
    b = a * (1.0 - f)
    e2 = (a**2 - b**2) / (a**2)
    e_prime2 = (a**2 - b**2) / (b**2)
    k0 = 0.9996
    lon0 = 111.0  # Central Meridian Zone 49S

    phi = np.radians(lat)
    lam = np.radians(lon)
    lam0 = np.radians(lon0)

    N = a / np.sqrt(1.0 - e2 * np.sin(phi)**2)
    T = np.tan(phi)**2
    C = e_prime2 * np.cos(phi)**2
    A = (lam - lam0) * np.cos(phi)

    M = a * (
        (1.0 - e2 / 4.0 - 3.0 * e2**2 / 64.0 - 5.0 * e2**3 / 256.0) * phi
        - (3.0 * e2 / 8.0 + 3.0 * e2**2 / 32.0 + 45.0 * e2**3 / 1024.0) * np.sin(2.0 * phi)
        + (15.0 * e2**2 / 256.0 + 45.0 * e2**3 / 1024.0) * np.sin(4.0 * phi)
        - (35.0 * e2**3 / 3072.0) * np.sin(6.0 * phi)
    )

    x = k0 * N * (A + (1.0 - T + C) * A**3 / 6.0 + (5.0 - 18.0 * T + T**2 + 72.0 * C - 58.0 * e_prime2) * A**5 / 120.0) + 500000.0
    y = k0 * (M + N * np.tan(phi) * (A**2 / 2.0 + (5.0 - T + 9.0 * C + 4.0 * C**2) * A**4 / 24.0 + (61.0 - 58.0 * T + T**2 + 600.0 * C - 330.0 * e_prime2) * A**6 / 720.0)) + 10000000.0

    return x / 1000.0, y / 1000.0


def muat_data():
    """Baca data/data_jawa.csv, validasi, dan kembalikan (df, coords_km, y, X)."""
    path = config.PATH_DATA_CSV
    if not path.exists():
        sys.exit(f"[X] Berkas data tidak ditemukan: {path}")
    df = pd.read_csv(path, sep=config.CSV_SEP, decimal=config.CSV_DESIMAL)

    wajib = [config.KOL_PROVINSI, config.KOL_NAMA, config.KOL_Y] + config.KOL_X + [config.KOL_LAT, config.KOL_LON]
    hilang = [c for c in wajib if c not in df.columns]
    if hilang:
        sys.exit(f"[X] Kolom tidak ditemukan di CSV: {hilang}")
    if df[wajib].isnull().any().any():
        sys.exit("[X] Ada nilai kosong (NaN) pada kolom wajib. Perbaiki data, jangan diimputasi.")
    if len(df) != 119:
        sys.exit(f"[X] Jumlah baris = {len(df)}, seharusnya 119 (kab/kota se-Pulau Jawa).")

    # Hitung koordinat proyeksi UTM Zone 49S dalam km
    x_km, y_km = latlon_to_utm49s(df[config.KOL_LON].values, df[config.KOL_LAT].values)
    coords_km = np.column_stack([x_km, y_km])

    y = df[[config.KOL_Y]].values.reshape((-1, 1))
    X_raw = df[config.KOL_X].values
    X = X_raw - X_raw.mean(axis=0) if config.PUSATKAN_X else X_raw
    return df, coords_km, y, X


def bobot_knn(coords_km, k=None):
    """Bobot KNN (k = config.K_TETANGGA) pada koordinat km, baris distandarisasi."""
    try:
        import libpysal
        k = config.K_TETANGGA if k is None else k
        w = libpysal.weights.KNN.from_array(coords_km, k=k)
        w.transform = "r"
        return w
    except ImportError:
        # Fallback manual k-NN row-standardized weight matrix
        from scipy.spatial.distance import cdist
        k = config.K_TETANGGA if k is None else k
        n = len(coords_km)
        dists = cdist(coords_km, coords_km)
        W = np.zeros((n, n))
        for i in range(n):
            idx_neighbors = np.argsort(dists[i, :])[1:k + 1]
            W[i, idx_neighbors] = 1.0 / k
        return W


def moran(nilai, w, permutasi=999):
    """Moran's I dengan p-value normal dan permutasi Monte Carlo."""
    try:
        import esda
        np.random.seed(config.SEED)
        m = esda.Moran(np.asarray(nilai).ravel(), w, permutations=permutasi)
        return {
            "I": float(m.I), "E_I": float(m.EI), "z_norm": float(m.z_norm),
            "p_norm": float(m.p_norm), "p_sim": float(m.p_sim)
        }
    except ImportError:
        # Perhitungan eksak Moran's I NumPy
        z = np.asarray(nilai).ravel() - np.mean(nilai)
        s2 = np.sum(z**2)
        n = len(z)
        if hasattr(w, "full"):
            W, _ = w.full()
        else:
            W = w
        W_sum = np.sum(W)
        I = (n / W_sum) * (z.T @ W @ z) / s2
        E_I = -1.0 / (n - 1.0)
        
        # Permutasi Monte Carlo
        np.random.seed(config.SEED)
        perm_I = np.zeros(permutasi)
        for b in range(permutasi):
            z_p = np.random.permutation(z)
            perm_I[b] = (n / W_sum) * (z_p.T @ W @ z_p) / s2
        p_sim = (np.sum(np.abs(perm_I - E_I) >= np.abs(I - E_I)) + 1.0) / (permutasi + 1.0)
        z_norm = (I - E_I) / np.std(perm_I)
        p_norm = 2.0 * (1.0 - stats.norm.cdf(abs(z_norm)))
        return {
            "I": float(I), "E_I": float(E_I), "z_norm": float(z_norm),
            "p_norm": float(p_norm), "p_sim": float(p_sim)
        }


def aicc_gaussian(rss, n, k):
    """
    AIC dan AICc model Gaussian baku GWR (Fotheringham et al., 2002 hal 61 / Hurvich et al., 1998):
        llf  = -n/2 * (log(2*pi) + log(RSS/n)) - n/2
        AIC  = -2*llf + 2*(k + 1)
        AICc = -2*llf + 2*n*(k + 1)/(n - k - 2)
             = n*log(RSS/n) + n*log(2*pi) + n*(n + k)/(n - 2 - k)
    k = parameter termasuk intersep (OLS: k = 4; GWR: k = tr(S) = ENP).
    """
    llf = -n / 2.0 * (np.log(2.0 * np.pi) + np.log(rss / n)) - n / 2.0
    aic = -2.0 * llf + 2.0 * (k + 1.0)
    aicc = -2.0 * llf + 2.0 * n * (k + 1.0) / (n - k - 2.0)
    return float(aic), float(aicc)
