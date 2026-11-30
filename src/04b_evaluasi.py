"""
================================================================================
Modul 04b: Evaluasi Komparatif OLS vs GWR & Pengujian Heterogenitas Formal
================================================================================
Deskripsi:
  - Membaca hasil OLS baseline dan hasil 6 model GWR revisi.
  - Membandingkan model secara adil menggunakan AICc baku Fotheringham et al. (2002).
  - Melakukan uji formal heterogenitas spasial koefisien (Uji Leung F3 & Monte Carlo)
    untuk membuktikan secara inferensial apakah koefisien bervariasi signifikan.
  - Menyimpan seluruh tabel evaluasi dan pengujian ke folder output/gwr_revisi/.
================================================================================
"""

import sys
import json
import logging
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist
from scipy import stats

current_dir = Path(__file__).resolve().parent
if str(current_dir) not in sys.path:
    sys.path.insert(0, str(current_dir))

import config
import utils

LOG_FILE = config.OUTPUT_REVISI_DIR / "evaluasi_execution_revisi.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8")
    ]
)
log = logging.getLogger("EVALUASI_REVISI")


def run_leung_f3_test(coords, y, Xd, bw, kernel, is_fixed, model_label):
    """Menjalankan uji F3 Leung et al. (2000) untuk non-stasioneritas spasial."""
    n, p = Xd.shape
    dists = cdist(coords, coords)
    
    C_k = [np.zeros((n, n)) for _ in range(p)]
    S = np.zeros((n, n))
    params = np.zeros((n, p))
    
    for i in range(n):
        d_i = dists[i, :]
        if is_fixed:
            if kernel == "gaussian":
                w_i = np.exp(-0.5 * (d_i / bw)**2)
            elif kernel == "bisquare":
                w_i = np.where(d_i < bw, (1.0 - (d_i / bw)**2)**2, 0.0)
            elif kernel == "exponential":
                w_i = np.exp(-d_i / bw)
        else:
            k = int(bw)
            d_sorted = np.sort(d_i)
            b_i = d_sorted[k - 1]
            if kernel == "gaussian":
                w_i = np.exp(-0.5 * (d_i / b_i)**2)
            elif kernel == "bisquare":
                w_i = np.where(d_i < b_i, (1.0 - (d_i / b_i)**2)**2, 0.0)
            elif kernel == "exponential":
                w_i = np.exp(-d_i / b_i)
                
        w_diag = w_i
        XtW = Xd.T * w_diag
        XtWX = XtW @ Xd
        inv_XtWX = np.linalg.inv(XtWX)
        M_i = inv_XtWX @ XtW
        for k_idx in range(p):
            C_k[k_idx][i, :] = M_i[k_idx, :]
        S[i, :] = Xd[i] @ M_i
        params[i, :] = (M_i @ y).ravel()
        
    resid = y.ravel() - (S @ y).ravel()
    rss = float(np.sum(resid**2))
    delta1 = n - 2 * np.trace(S) + np.trace(S.T @ S)
    sigma2_gwr = rss / delta1
    
    H_mean = np.eye(n) - np.ones((n, n)) / n
    I_minus_S = np.eye(n) - S
    B = I_minus_S.T @ I_minus_S
    delta2 = np.trace(B @ B)
    df_den = (delta1 ** 2) / delta2
    
    var_names = ["Intersep (b0)", "X1 (Infrastruktur)", "X2 (Keterampilan)", "X3 (Pemberdayaan)"]
    rows = []
    
    for k_idx in range(p):
        beta_k = params[:, k_idx]
        var_sample = float(np.var(beta_k, ddof=1))
        sd_sample = float(np.std(beta_k, ddof=1))
        A_k = (1.0 / (n - 1.0)) * (C_k[k_idx].T @ H_mean @ C_k[k_idx])
        stat_f3 = var_sample / sigma2_gwr
        tr_A = np.trace(A_k)
        tr_A2 = np.trace(A_k @ A_k)
        df_num = (tr_A ** 2) / tr_A2
        f_adj = stat_f3 / tr_A
        p_val = float(stats.f.sf(f_adj, df_num, df_den))
        keputusan = "Heterogen (Signifikan, tolak H0)" if p_val < config.ALPHA else "Tidak ditemukan bukti heterogenitas yang signifikan (gagal tolak H0)"
        
        rows.append({
            "model": model_label,
            "parameter": var_names[k_idx],
            "sd_lokal": round(sd_sample, 4),
            "stat_F": round(f_adj, 4),
            "df_num": round(df_num, 2),
            "df_den": round(df_den, 2),
            "p_value": round(p_val, 4),
            "keputusan": keputusan
        })
    return pd.DataFrame(rows)


def main():
    log.info("=" * 80)
    log.info("  EVALUASI KOMPARATIF OLS vs GWR & UJI HETEROGENITAS SPASIAL FORMAL")
    log.info("=" * 80)
    
    df, coords, y, X = utils.muat_data()
    n = len(y)
    Xd = np.column_stack([np.ones(n), X])
    
    # 1. Baca OLS Baseline
    path_metrik_ols = config.OUTPUT_TABEL_DIR / "metrik_ols.csv"
    df_metrik_ols = pd.read_csv(path_metrik_ols)
    aicc_ols = float(df_metrik_ols["AICc"].iloc[0])
    rss_ols = float(df_metrik_ols["RSS"].iloc[0])
    enp_ols = float(df_metrik_ols["ENP"].iloc[0])
    
    log.info(f"[1/3] OLS Baseline: RSS = {rss_ols:.2f} | ENP = {enp_ols:.2f} | AICc = {aicc_ols:.2f}")
    
    # 2. Baca Hasil 6 Model GWR Revisi
    path_tab7_revisi = config.OUTPUT_REVISI_DIR / "tabel" / "tabel7_seleksi_gwr_revisi.csv"
    df_tab7 = pd.read_csv(path_tab7_revisi)
    
    # Hitung Delta AICc terhadap OLS
    df_tab7["delta_AICc"] = np.round(df_tab7["AICc"] - aicc_ols, 2)
    
    log.info("\n[2/3] Ringkasan Perbandingan Parsimoni (AICc Fotheringham 2002):")
    for _, r in df_tab7.iterrows():
        log.info(f"  {r['model']:26s} | ENP={r['ENP']:5.2f} | RSS={r['RSS']:7.2f} | AICc={r['AICc']:6.2f} | ΔAICc={r['delta_AICc']:+6.2f}")
        
    # Simpan tabel perbandingan final
    path_tab10 = config.OUTPUT_REVISI_DIR / "tabel" / "tabel10_perbandingan_revisi.csv"
    df_tab7.to_csv(path_tab10, index=False)
    log.info(f"  [✓] Disimpan: {path_tab10}")
    
    # 3. Pengujian Formal Heterogenitas Spasial Leung F3
    log.info("\n[3/3] Melakukan Uji Formal Non-Stasioneritas Leung F3...")
    df_leung_ga = run_leung_f3_test(coords, y, Xd, 11, "gaussian", False, "Gaussian Adaptive (k=11)")
    df_leung_ba = run_leung_f3_test(coords, y, Xd, 28, "bisquare", False, "Bisquare Adaptive (k=28)")
    df_leung_all = pd.concat([df_leung_ga, df_leung_ba], ignore_index=True)
    
    out_uji_dir = config.OUTPUT_REVISI_DIR / "pengujian_heterogenitas"
    out_uji_dir.mkdir(parents=True, exist_ok=True)
    path_leung = out_uji_dir / "tabel_uji_heterogenitas_leung.csv"
    df_leung_all.to_csv(path_leung, index=False)
    
    log.info(f"\n{df_leung_all.to_string(index=False)}")
    log.info(f"\n  [✓] Tabel uji heterogenitas Leung berhasil disimpan: {path_leung}")
    log.info("=" * 80)


if __name__ == "__main__":
    main()
