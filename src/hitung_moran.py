import pandas as pd
import numpy as np
from libpysal.weights import KNN
from scipy import stats
import os

df = pd.read_csv('data/data_jawa.csv')
coords = list(zip(df['bujur'], df['lintang']))

w = KNN.from_array(coords, k=4)
w.transform = 'r'

variabel = {
    'Y (IPM)':                  df['ipm'].values,
    'X1 Infrastruktur Digital': df['x1_infrastruktur'].values,
    'X2 Keterampilan Digital':  df['x2_keterampilan'].values,
    'X3 Pemberdayaan Digital':  df['x3_pemberdayaan'].values,
}

print('Bobot spasial: KNN k=4, row-standardized')
print('n =', len(df))
print()

rows = []
def moran_i(y, w):
    n = len(y)
    y_mean = y.mean()
    z = y - y_mean
    # Bobot sparse ke dense
    W = w.full()[0]
    S0 = W.sum()
    numerator = n * np.sum(W * np.outer(z, z))
    denominator = S0 * np.sum(z**2)
    I = numerator / denominator
    # E[I] dan Var[I] di bawah randomisasi
    EI = -1.0 / (n - 1)
    # Variance (normal approximation)
    S1 = 0.5 * np.sum((W + W.T)**2)
    S2 = np.sum((W.sum(axis=1) + W.sum(axis=0))**2)
    n2 = n * n
    b2 = (np.sum(z**4)/n) / (np.sum(z**2)/n)**2
    A = n * ((n2 - 3*n + 3)*S1 - n*S2 + 3*S0**2)
    B = b2 * ((n2 - n)*S1 - 2*n*S2 + 6*S0**2)
    C = (n-1) * (n-2) * (n-3) * S0**2
    EI2 = (A - B) / C
    VarI = EI2 - EI**2
    z_score = (I - EI) / np.sqrt(VarI)
    p_value = 2 * (1 - stats.norm.cdf(abs(z_score)))
    return I, EI, z_score, p_value

for nama, y in variabel.items():
    I, EI, z_score, p_val = moran_i(y, w)
    sig = 'Signifikan*' if p_val < 0.05 else 'Tidak sig.'
    print(nama)
    print('  I       =', round(I, 4))
    print('  E[I]    =', round(EI, 4))
    print('  z       =', round(z_score, 4))
    print('  p-value =', round(p_val, 4), '->', sig)
    print()
    rows.append({
        'variabel': nama,
        'I': round(I, 4),
        'EI': round(EI, 4),
        'z': round(z_score, 4),
        'p_value': round(p_val, 4),
        'signifikan': (p_val < 0.05)
    })

os.makedirs('output/tabel', exist_ok=True)
pd.DataFrame(rows).to_csv('output/tabel/tabel4_moran.csv', index=False)
print('[OK] Disimpan: output/tabel/tabel4_moran.csv')
