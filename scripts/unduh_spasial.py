"""
Script untuk mengunduh batas administrasi 119 kabupaten/kota Pulau Jawa
dari Badan Informasi Geospasial (BIG) dan menyimpannya sebagai GeoJSON.
"""

import sys
import json
import time
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SPASIAL_DIR = BASE_DIR / "data" / "spasial"
SPASIAL_DIR.mkdir(parents=True, exist_ok=True)

BASE_URL = "https://geoservices.big.go.id/rbi/rest/services/BATASWILAYAH/Administrasi_AR_KabKota_50K/MapServer/0/query"

def download_batas_jawa():
    print("[1/3] Memindai dan menyaring 119 wilayah Jawa dari BIG...")
    jawa_fids = []
    
    # 548 objectIds di layer BIG
    for start in range(0, 548, 50):
        end = min(start + 50, 548)
        ids_str = ",".join(map(str, range(start, end)))
        url = f"{BASE_URL}?objectIds={ids_str}&outFields=FID,NAMOBJ,WADMKK,WADMPR,KDPKAB&returnGeometry=false&f=json"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            for f in data.get("features", []):
                attrs = f.get("attributes")
                prov = attrs.get("WADMPR", "").strip()
                if any(jp in prov.upper() for jp in ["BANTEN", "JAKARTA", "JAWA BARAT", "JAWA TENGAH", "YOGYA", "JAWA TIMUR"]):
                    # Lewati 2 poligon non-kab/kota di Jawa Timur
                    if attrs.get("NAMOBJ") == "Jawa Timur" and not attrs.get("KDPKAB", "").strip():
                        continue
                    jawa_fids.append(attrs["FID"])
        time.sleep(0.2)
    
    print(f"[✓] Teridentifikasi persis {len(jawa_fids)} wilayah kabupaten/kota di Pulau Jawa.")
    
    print("[2/3] Mengunduh geometri poligon lengkap dalam format GeoJSON...")
    all_features = []
    batch_size = 10
    for i in range(0, len(jawa_fids), batch_size):
        batch = jawa_fids[i:i + batch_size]
        ids_str = ",".join(map(str, batch))
        url = f"{BASE_URL}?objectIds={ids_str}&outFields=*&returnGeometry=true&f=geojson"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            feats = data.get("features", [])
            all_features.extend(feats)
            print(f"    Terunduh {len(all_features)} / {len(jawa_fids)} fitur...")
        time.sleep(0.3)
    
    geojson_data = {
        "type": "FeatureCollection",
        "name": "batas_kabkota_pulau_jawa_big",
        "crs": {
            "type": "name",
            "properties": {"name": "urn:ogc:def:crs:OGC:1.3:CRS84"}
        },
        "features": all_features
    }
    
    out_file = SPASIAL_DIR / "batas_kabkota_pulau_jawa.geojson"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(geojson_data, f, ensure_ascii=False)
    
    print(f"[3/3] Berhasil menyimpan file GeoJSON: {out_file}")
    print(f"      Ukuran berkas: {out_file.stat().st_size / (1024*1024):.2f} MB")
    return out_file

if __name__ == "__main__":
    download_batas_jawa()
