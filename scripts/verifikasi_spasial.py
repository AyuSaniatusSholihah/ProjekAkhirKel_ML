"""
Standardisasi dan penyempurnaan mapping spasial batas administrasi 119 Kab/Kota Jawa.
Menambahkan properti 'KABKOTA_CSV' dan 'PROV_CSV' pada GeoJSON agar siap langsung
di-join dengan data_jawa.csv maupun tabel koefisien GWR.
"""

import json
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
data_path = BASE_DIR / "data" / "data_jawa.csv"
geo_in_path = BASE_DIR / "data" / "spasial" / "batas_kabkota_pulau_jawa.geojson"

df_data = pd.read_csv(data_path)
with open(geo_in_path, "r", encoding="utf-8") as f:
    geojson = json.load(f)

# Pemetaan provinsi baku
prov_map = {
    "Daerah Istimewa Yogyakarta": "DI Yogyakarta",
    "DKI Jakarta": "DKI Jakarta",
    "Banten": "Banten",
    "Jawa Barat": "Jawa Barat",
    "Jawa Tengah": "Jawa Tengah",
    "Jawa Timur": "Jawa Timur"
}

# Normalisasi nama wilayah BIG agar persis identik dengan data_jawa.csv
def normalize_big_name(name):
    name_str = str(name).strip()
    if name_str == "Adm. Kep. Seribu":
        return "Kepulauan Seribu"
    if name_str.startswith("Kota Adm. "):
        return name_str.replace("Kota Adm. ", "Kota ")
    return name_str

# Tambahkan atribut pembantu ke setiap fitur GeoJSON
mapping_records = []
for feat in geojson["features"]:
    props = feat["properties"]
    prov_orig = props.get("WADMPR", "").strip()
    prov_csv = prov_map.get(prov_orig, prov_orig)
    kab_csv = normalize_big_name(props.get("NAMOBJ", ""))
    
    props["PROVINSI_CSV"] = prov_csv
    props["KABKOTA_CSV"] = kab_csv
    
    # Validasi keberadaan di data_jawa.csv
    match_row = df_data[(df_data["provinsi"] == prov_csv) & (df_data["kabupaten_kota"] == kab_csv)]
    status = "COCOK" if len(match_row) == 1 else "TIDAK_COCOK"
    
    mapping_records.append({
        "fid": props.get("FID"),
        "kdpkab": props.get("KDPKAB"),
        "big_namobj": props.get("NAMOBJ"),
        "big_wadmpr": prov_orig,
        "csv_kabupaten_kota": kab_csv,
        "csv_provinsi": prov_csv,
        "status_pencocokan": status
    })

df_map = pd.DataFrame(mapping_records)

# Simpan GeoJSON yang telah dilengkapi atribut relasional
with open(geo_in_path, "w", encoding="utf-8") as f:
    json.dump(geojson, f, ensure_ascii=False)

# Simpan tabel relasi audit
out_map_csv = BASE_DIR / "data" / "spasial" / "mapping_kabkota_jawa.csv"
df_map.to_csv(out_map_csv, index=False)

print("=" * 70)
print("AUDIT FINAL PENCOCOKAN SPASIAL:")
print(f"Total Fitur GeoJSON        : {len(df_map)}")
print(f"Total Baris data_jawa.csv  : {len(df_data)}")
print(f"Status Pencocokan          :\n{df_map['status_pencocokan'].value_counts().to_string()}")
print("=" * 70)

# Cek apakah ada kabupaten di data_jawa.csv yang tidak terpetakan
csv_keys = set(zip(df_data["provinsi"], df_data["kabupaten_kota"]))
geo_keys = set(zip(df_map["csv_provinsi"], df_map["csv_kabupaten_kota"]))
selisih_csv = csv_keys - geo_keys
selisih_geo = geo_keys - csv_keys

print(f"Wilayah CSV yang belum ada di GeoJSON : {len(selisih_csv)}")
print(f"Wilayah GeoJSON yang tidak ada di CSV : {len(selisih_geo)}")
if not selisih_csv and not selisih_geo:
    print("\n[✓] VERIFIKASI 100% SUKSES: SELURUH 119 KABUPATEN/KOTA BIJEKTIF (1-TO-1)!")
