# Türkiye Üniversiteleri Veritabanı

Türkiye'deki tüm üniversitelerin bilgilerini ve koordinatlarını içeren açık veri projesi.

Veriler [YÖK Atlas](https://yokatlas.yok.gov.tr/universite.php) üzerinden çekilmiş, koordinatlar [Nominatim (OpenStreetMap)](https://nominatim.openstreetmap.org/) API ile eklenmiştir.

## Veri İçeriği

- **205 üniversite** (Devlet + Vakıf)
- Şehirlere göre gruplanmış hiyerarşik yapı
- Her üniversite için: ad, tür, website, adres, koordinat ve boundingbox

## JSON Formatı

```json
{
  "toplam_universite_sayisi": 205,
  "sehirler": {
    "Adana": {
      "universite_sayisi": 2,
      "universiteler": [
        {
          "ad": "ÇUKUROVA ÜNİVERSİTESİ",
          "tur": "Devlet",
          "website": "www.cu.edu.tr",
          "adres": "Çukurova Üniversitesi Rektörlüğü 01330 Balcalı, Sarıçam / ADANA",
          "koordinat": {
            "lat": "37.0500064",
            "lon": "35.3573623",
            "boundingbox": {
              "south": "37.0344066",
              "north": "37.0656591",
              "west": "35.3377793",
              "east": "35.3760775"
            },
            "sorgu": "ÇUKUROVA ÜNİVERSİTESİ, Adana, Türkiye"
          }
        }
      ]
    }
  }
}
```

## Dosyalar

| Dosya | Açıklama |
|---|---|
| `universiteler.json` | Koordinatsız üniversite verileri |
| `universiteler_koordinatli.json` | Koordinatlı üniversite verileri |
| `universite_scraper.py` | YÖK Atlas'tan veri çeken script |
| `koordinat_ekle.py` | Nominatim ile koordinat ekleyen script |

## Kendin Çalıştırmak İstersen

```bash
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 1. Üniversite verilerini çek
python universite_scraper.py

# 2. Koordinatları ekle (~5-6 dk sürer)
python koordinat_ekle.py
```

> `koordinat_ekle.py` kaldığı yerden devam edebilir. Yarıda kesilirse tekrar çalıştırmanız yeterli.

## Veri Kaynakları

- **Üniversite bilgileri:** [YÖK Atlas](https://yokatlas.yok.gov.tr/universite.php)
- **Koordinatlar:** [Nominatim / OpenStreetMap](https://nominatim.openstreetmap.org/)

## Lisans

Bu veri seti eğitim ve araştırma amaçlıdır. Üniversite bilgileri YÖK'e, harita verileri OpenStreetMap katkıcılarına aittir.
