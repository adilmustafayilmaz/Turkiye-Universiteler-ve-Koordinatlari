import json
import requests
import time
import os


NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
INPUT_FILE = "universiteler.json"
OUTPUT_FILE = "universiteler_koordinatli.json"
PROGRESS_FILE = "koordinat_progress.json"


def geocode_university(uni_ad, sehir):
    """Nominatim API ile üniversitenin koordinatlarını bul."""
    headers = {
        "User-Agent": "UniversityGeocoder/1.0 (educational project)"
    }

    # Önce tam isimle dene
    queries = [
        f"{uni_ad}, {sehir}, Türkiye",
        f"{uni_ad}, Turkey",
        f"{uni_ad}",
    ]

    for query in queries:
        params = {
            "q": query,
            "format": "json",
            "limit": 1,
            "addressdetails": 1,
        }

        try:
            resp = requests.get(NOMINATIM_URL, params=params, headers=headers, timeout=15)
            if resp.status_code == 200:
                data = resp.json()
                if data:
                    result = data[0]
                    return {
                        "lat": result.get("lat"),
                        "lon": result.get("lon"),
                        "boundingbox": {
                            "south": result["boundingbox"][0],
                            "north": result["boundingbox"][1],
                            "west": result["boundingbox"][2],
                            "east": result["boundingbox"][3],
                        } if "boundingbox" in result else None,
                        "sorgu": query,
                    }
        except requests.RequestException:
            pass

        # Nominatim rate limit: 1 istek/saniye
        time.sleep(1.1)

    return None


def load_progress():
    """Daha önce bulunan koordinatları yükle (kaldığı yerden devam için)."""
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_progress(progress):
    """İlerlemeyi kaydet."""
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(progress, f, ensure_ascii=False, indent=2)


def main():
    # Üniversite verisini oku
    if not os.path.exists(INPUT_FILE):
        print(f"Hata: '{INPUT_FILE}' bulunamadı. Önce universite_scraper.py'yi çalıştır.")
        return

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    toplam = data["toplam_universite_sayisi"]
    progress = load_progress()
    print(f"Toplam {toplam} üniversite için koordinat aranacak.")
    print(f"Daha önce {len(progress)} üniversite tamamlanmış.\n")

    sayac = 0
    bulunan = len(progress)
    bulunamayan = 0

    for sehir, sehir_data in data["sehirler"].items():
        for uni in sehir_data["universiteler"]:
            sayac += 1
            uni_ad = uni["ad"]

            # Zaten bulunmuşsa atla
            if uni_ad in progress:
                continue

            print(f"[{sayac}/{toplam}] {uni_ad} ({sehir})...", end=" ", flush=True)

            koordinat = geocode_university(uni_ad, sehir)

            if koordinat:
                progress[uni_ad] = koordinat
                bulunan += 1
                print(f"OK ({koordinat['lat']}, {koordinat['lon']})")
            else:
                progress[uni_ad] = None
                bulunamayan += 1
                print("BULUNAMADI")

            # Her 10 üniversitede ilerlemeyi kaydet
            if sayac % 10 == 0:
                save_progress(progress)

            # Rate limit
            time.sleep(1.1)

    # Son ilerlemeyi kaydet
    save_progress(progress)

    # Koordinatları ana JSON'a ekle
    for sehir, sehir_data in data["sehirler"].items():
        for uni in sehir_data["universiteler"]:
            uni_ad = uni["ad"]
            if uni_ad in progress and progress[uni_ad]:
                uni["koordinat"] = progress[uni_ad]
            else:
                uni["koordinat"] = None

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"\nTamamlandı!")
    print(f"  Bulunan: {bulunan}")
    print(f"  Bulunamayan: {bulunamayan}")
    print(f"  Sonuç: '{OUTPUT_FILE}'")


if __name__ == "__main__":
    main()
