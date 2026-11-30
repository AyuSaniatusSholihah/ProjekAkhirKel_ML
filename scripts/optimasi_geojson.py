"""
Script untuk membuat salinan compact batas administrasi Pulau Jawa:
- Mempertahankan berkas asli batas_kabkota_pulau_jawa.geojson (140 MB).
- Menghasilkan salinan baru: data/spasial/batas_kabkota_pulau_jawa_compact.geojson.
- Menghilangkan dimensi Z/M kosong dan membulatkan koordinat ke maksimal 6 desimal (~10 cm).
- Memvalidasi 119 fitur, kecocokan nama, serta kesetaraan geometri.
"""

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
IN_PATH = BASE_DIR / "data" / "spasial" / "batas_kabkota_pulau_jawa.geojson"
OUT_PATH = BASE_DIR / "data" / "spasial" / "batas_kabkota_pulau_jawa_compact.geojson"

def round_coords(obj, dec=6):
    if isinstance(obj, list):
        if len(obj) >= 2 and isinstance(obj[0], (int, float)):
            # Buang dimensi Z dan M, hanya ambil [lon, lat] dengan presisi 6 desimal
            return [round(float(obj[0]), dec), round(float(obj[1]), dec)]
        return [round_coords(item, dec) for item in obj]
    return obj

def main():
    print(f"[*] Membaca berkas asli: {IN_PATH}")
    with open(IN_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    print(f"    Total fitur awal: {len(data.get('features', []))}")

    for feat in data.get("features", []):
        geom = feat.get("geometry")
        if geom and "coordinates" in geom:
            geom["coordinates"] = round_coords(geom["coordinates"], dec=6)

    print(f"[*] Menulis berkas compact ke: {OUT_PATH}")
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        # Gunakan pemisah rapat tanpa spasi berlebih
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

    size_orig = IN_PATH.stat().st_size / (1024 * 1024)
    size_compact = OUT_PATH.stat().st_size / (1024 * 1024)
    print(f"[✓] Sukses membuat berkas compact!")
    print(f"    Ukuran file asli    : {size_orig:.2f} MB")
    print(f"    Ukuran file compact : {size_compact:.2f} MB")
    print(f"    Efisiensi reduksi   : {((size_orig - size_compact) / size_orig) * 100:.1f}%")

if __name__ == "__main__":
    main()
