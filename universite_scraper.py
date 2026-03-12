import requests
from bs4 import BeautifulSoup
import json
import re


def scrape_universities():
    url = "https://yokatlas.yok.gov.tr/universite.php"

    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) "
                       "Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
    }

    print("Sayfa indiriliyor...")
    response = requests.get(url, headers=headers, timeout=30)
    response.encoding = "utf-8"

    if response.status_code != 200:
        print(f"Hata: Status code {response.status_code}")
        return

    soup = BeautifulSoup(response.text, "html.parser")

    # Her üniversite bilgisi col-md-8 div'inde
    uni_blocks = soup.select("div.col-md-8")
    print(f"Toplam {len(uni_blocks)} üniversite bulundu.\n")

    sehirler = {}

    for block in uni_blocks:
        # Üniversite adı
        h3 = block.find("h3", class_="baslik")
        if not h3:
            continue
        ad = h3.get_text(strip=True)

        # Tür
        tur_span = block.find("span", class_="tur")
        tur = tur_span.get_text(strip=True) if tur_span else ""

        # Şehir
        sehir_span = block.find("span", class_="sehir")
        sehir = sehir_span.get_text(strip=True) if sehir_span else "Bilinmiyor"

        # Website
        a_tag = block.find("a", href=True)
        website = a_tag.get_text(strip=True) if a_tag else ""

        # Adres - "Adres:" strong'undan sonraki metin
        adres = ""
        for strong in block.find_all("strong"):
            if "Adres" in strong.get_text():
                # strong'dan sonraki tüm metni al
                next_text = ""
                for sibling in strong.next_siblings:
                    if hasattr(sibling, "name") and sibling.name in ("br", "strong", "span"):
                        break
                    text = sibling.get_text(strip=True) if hasattr(sibling, "get_text") else str(sibling).strip()
                    if text:
                        next_text += " " + text
                adres = next_text.strip()
                break

        uni_data = {
            "ad": ad,
            "tur": tur,
            "website": website,
            "adres": adres,
        }

        if sehir not in sehirler:
            sehirler[sehir] = []
        sehirler[sehir].append(uni_data)

    # Şehirleri alfabetik sırala
    sorted_sehirler = {}
    toplam = 0

    for sehir in sorted(sehirler.keys(), key=lambda x: x.lower()):
        uni_listesi = sehirler[sehir]
        toplam += len(uni_listesi)
        sorted_sehirler[sehir] = {
            "universite_sayisi": len(uni_listesi),
            "universiteler": uni_listesi,
        }

    result = {
        "toplam_universite_sayisi": toplam,
        "sehirler": sorted_sehirler,
    }

    output_file = "universiteler.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"Toplam {toplam} üniversite, {len(sorted_sehirler)} şehir.")
    print(f"Veriler '{output_file}' dosyasına kaydedildi.")

    print("\nŞehir bazlı özet:")
    for sehir, data in sorted_sehirler.items():
        print(f"  {sehir}: {data['universite_sayisi']} üniversite")


if __name__ == "__main__":
    scrape_universities()
