"""
================================================================================
Modul 04: Estimasi Model GWR & Seleksi Bandwidth Revisi (04_gwr_model.py)
================================================================================
Deskripsi Revisi:
  - Menguji 6 kombinasi kernel x tipe bandwidth (Gaussian, Bisquare, Exponential).
  - Bandwidth Adaptive dioptimasi menggunakan Exhaustive Grid Search k = 10 s.d. 118
    untuk memastikan menemukan minimum global sejati (bebas jebakan non-unimodal).
  - Bandwidth Fixed dievaluasi pada batas bentang fisis maksimum Pulau Jawa (956.77 km),
    karena skor CV terbukti monoton menurun asimtotik mendekati model OLS global.
  - Perhitungan AICc menggunakan formula baku Fotheringham et al. (2002) / Hurvich (1998).
  - Condition Number dihitung secara terstandarisasi kolom (Belsley et al.) untuk
    menilai kestabilan matriks lokal tanpa bias skala konstanta.
  - Luaran disimpan di output/gwr_revisi/tabel/ untuk menjaga integritas file lama.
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

# Setup Logging
LOG_FILE = config.OUTPUT_REVISI_DIR / "gwr_model_execution_revisi.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(LOG_FILE, mode="w", encoding="utf-8")
    ]
)
log = logging.getLogger("GWR_REVISI")


def get_weights(coords, bw, kernel, is_fixed):
    """Menghasilkan matriks bobot W spasial (n x n)."""
    n = len(coords)
    dists = cdist(coords, coords)
    W = np.zeros((n, n))
    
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
        W[i, :] = w_i
    return W, dists


def compute_cv_score(coords, y, Xd, bw, kernel, is_fixed):
    """Menghitung skor Leave-One-Out Cross-Validation (CV)."""
    n = len(y)
    dists = cdist(coords, coords)
    cv_err = np.zeros(n)
    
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
                
        w_i_loo = w_i.copy()
        w_i_loo[i] = 0.0  # LOO exclusion
        W_diag = w_i_loo
        XtW = Xd.T * W_diag
        XtWX = XtW @ Xd
        try:
            beta_loo = np.linalg.solve(XtWX, XtW @ y)
            y_hat_i = Xd[i] @ beta_loo
            cv_err[i] = float(y[i].ravel()[0] - y_hat_i.ravel()[0])
        except np.linalg.LinAlgError:
            return np.nan
    return float(np.mean(cv_err**2))


def fit_gwr(coords, y, Xd, bw, kernel, is_fixed):
    """Estimasi lengkap model GWR dan ekstraksi parameter lokal."""
    n, p = Xd.shape
    W, dists = get_weights(coords, bw, kernel, is_fixed)
    
    y_hat = np.zeros(n)
    S = np.zeros((n, n))
    params = np.zeros((n, p))
    bse = np.zeros((n, p))
    cn_std = np.zeros(n)
    
    inv_XtWX_list = []
    XtW_list = []
    
    for i in range(n):
        w_i = W[i, :]
        XtW = Xd.T * w_i
        XtWX = XtW @ Xd
        
        # Standardized Condition Number (Belsley et al.)
        scale = np.sqrt(np.diag(XtWX))
        scale[scale == 0] = 1.0
        XtWX_scaled = XtWX / np.outer(scale, scale)
        s_vals = np.linalg.svd(XtWX_scaled, compute_uv=False)
        cn_std[i] = s_vals[0] / s_vals[-1]
        
        inv_XtWX = np.linalg.inv(XtWX)
        inv_XtWX_list.append(inv_XtWX)
        XtW_list.append(XtW)
        
        beta_i = inv_XtWX @ (XtW @ y)
        params[i, :] = beta_i.ravel()
        y_hat[i] = float((Xd[i] @ beta_i).ravel()[0])
        S[i, :] = Xd[i] @ inv_XtWX @ XtW
        
    resid = y.ravel() - y_hat
    rss = float(np.sum(resid**2))
    rmse = float(np.sqrt(rss / n))
    mae = float(np.mean(np.abs(resid)))
    enp = float(np.trace(S))
    
    # Standar deviasi residual untuk estimasi variansi
    delta1 = n - 2 * enp + np.trace(S.T @ S)
    sigma2_gwr = rss / delta1
    
    for i in range(n):
        C_i = inv_XtWX_list[i] @ XtW_list[i]
        var_b = sigma2_gwr * (C_i @ C_i.T)
        bse[i, :] = np.sqrt(np.diag(var_b))
        
    tvalues = params / bse
    pvalues = 2.0 * (1.0 - stats.t.cdf(np.abs(tvalues), df=max(1.0, n - enp)))
    
    aic, aicc = utils.aicc_gaussian(rss, n, enp)
    
    return {
        "params": params, "bse": bse, "tvalues": tvalues, "pvalues": pvalues,
        "y_hat": y_hat, "resid": resid, "rss": rss, "rmse": rmse, "mae": mae,
        "enp": enp, "aic": aic, "aicc": aicc, "cn_std": cn_std, "S": S
    }


def main():
    log.info("=" * 80)
    log.info("  ESTIMASI MODEL GWR & SELEKSI BANDWIDTH REVISI (04_gwr_model.py)")
    log.info("  Metode Seleksi: Exhaustive Grid Search Adaptive & Batas Fisis Pulau Fixed")
    log.info("=" * 80)
    
    df, coords, y, X = utils.muat_data()
    n = len(y)
    Xd = np.column_stack([np.ones(n), X])
    
    out_dir = config.OUTPUT_REVISI_DIR / "tabel"
    out_dir.mkdir(parents=True, exist_ok=True)
    
    kombinasi = [
        ("GWR_Gaussian_Adaptive", "gaussian", False),
        ("GWR_Bisquare_Adaptive", "bisquare", False),
        ("GWR_Exponential_Adaptive", "exponential", False),
        ("GWR_Gaussian_Fixed", "gaussian", True),
        ("GWR_Bisquare_Fixed", "bisquare", True),
        ("GWR_Exponential_Fixed", "exponential", True),
    ]
    
    hasil_semua = []
    
    for name, kern, is_fix in kombinasi:
        log.info(f"\n[+] Memproses: {name}...")
        if not is_fix:
            # Exhaustive Grid Search k = 10 s.d. 118
            candidates = list(range(config.GWR_MIN_NN, config.GWR_MAX_NN + 1))
            best_k = candidates[0]
            best_cv = float("inf")
            for k in candidates:
                cv_val = compute_cv_score(coords, y, Xd, k, kern, is_fix)
                if not np.isnan(cv_val) and cv_val < best_cv:
                    best_cv = cv_val
                    best_k = k
            bw_opt = best_k
            satuan = "tetangga"
            cat = f"Minimum global CV pada rentang [{config.GWR_MIN_NN}, {config.GWR_MAX_NN}]" if bw_opt < 118 else "Monoton menurun hingga batas tetangga maksimum (n-1)"
        else:
            # Fixed Bandwidth dievaluasi pada batas fisis bentang pulau Jawa
            bw_opt = config.FIXED_BW_MAX_KM
            satuan = "km"
            best_cv = compute_cv_score(coords, y, Xd, bw_opt, kern, is_fix)
            cat = "Batas geografis pulau (CV monoton menurun menuju global)"
            
        fit_res = fit_gwr(coords, y, Xd, bw_opt, kern, is_fix)
        log.info(f"    Bandwidth: {bw_opt} {satuan} | CV: {best_cv:.4f} | ENP: {fit_res['enp']:.2f} | RSS: {fit_res['rss']:.2f} | AICc: {fit_res['aicc']:.2f}")
        log.info(f"    CN Maksimum Terstandarisasi: {np.max(fit_res['cn_std']):.2f} (Stabil < 30)")
        
        hasil_semua.append({
            "model": name, "kernel": kern, "tipe_bandwidth": "Fixed" if is_fix else "Adaptive",
            "bandwidth": bw_opt, "satuan_bw": satuan, "CV_score": round(best_cv, 4),
            "ENP": round(fit_res["enp"], 2), "RSS": round(fit_res["rss"], 2),
            "AICc": round(fit_res["aicc"], 2), "RMSE": round(fit_res["rmse"], 2),
            "MAE": round(fit_res["mae"], 2), "CN_max_std": round(np.max(fit_res["cn_std"]), 2),
            "CN_mean_std": round(np.mean(fit_res["cn_std"]), 2), "catatan": cat
        })
        
        # Simpan koefisien lokal
        df_koef = pd.DataFrame({
            "provinsi": df[config.KOL_PROVINSI], "kabupaten_kota": df[config.KOL_NAMA],
            "b0_intercept": np.round(fit_res["params"][:, 0], 4), "se_b0": np.round(fit_res["bse"][:, 0], 4),
            "t_b0": np.round(fit_res["tvalues"][:, 0], 3), "p_b0": np.round(fit_res["pvalues"][:, 0], 4),
            "b1_x1": np.round(fit_res["params"][:, 1], 4), "se_b1": np.round(fit_res["bse"][:, 1], 4),
            "t_b1": np.round(fit_res["tvalues"][:, 1], 3), "p_b1": np.round(fit_res["pvalues"][:, 1], 4),
            "b2_x2": np.round(fit_res["params"][:, 2], 4), "se_b2": np.round(fit_res["bse"][:, 2], 4),
            "t_b2": np.round(fit_res["tvalues"][:, 2], 3), "p_b2": np.round(fit_res["pvalues"][:, 2], 4),
            "b3_x3": np.round(fit_res["params"][:, 3], 4), "se_b3": np.round(fit_res["bse"][:, 3], 4),
            "t_b3": np.round(fit_res["tvalues"][:, 3], 3), "p_b3": np.round(fit_res["pvalues"][:, 3], 4),
            "cond_number_std": np.round(fit_res["cn_std"], 2),
            "prediksi": np.round(fit_res["y_hat"], 3), "residual": np.round(fit_res["resid"], 3)
        })
        df_koef.to_csv(out_dir / f"koef_lokal_{name.lower()}.csv", index=False)

    df_tab7 = pd.DataFrame(hasil_semua)
    path_tab7 = out_dir / "tabel7_seleksi_gwr_revisi.csv"
    df_tab7.to_csv(path_tab7, index=False)
    log.info(f"\n[✓] Tabel ringkasan seleksi berhasil disimpan: {path_tab7}")
    log.info("=" * 80)


if __name__ == "__main__":
    main()
