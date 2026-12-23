import json
from datetime import datetime, timezone, timedelta

TR_SAAT = timezone(timedelta(hours=3))

def form_puani_hesapla(form_str: str) -> float:
    if not form_str:
        return 40.0
    parcalar = [int(x) for x in form_str.replace(" ", "").split("-") if x.isdigit()]
    if not parcalar:
        return 40.0
    agirliklar = [1.5, 1.3, 1.1, 0.9, 0.7]
    toplam = 0.0
    agirlik_top = 0.0
    for i, sira in enumerate(parcalar[:5]):
        w = agirliklar[i]
        skor = max(0, 100 - (sira - 1) * 18)
        toplam += skor * w
        agirlik_top += w
    return round(toplam / agirlik_top, 1)

def idman_puani_hesapla(idman_notu: str) -> float:
    metin = (idman_notu or "").lower()
    if any(k in metin for k in ["çok rahat", "rahat", "süper", "uçtu", "diri"]):
        return 88.0
    if any(k in metin for k in ["iyi", "akıcı", "hazır"]):
        return 72.0
    if any(k in metin for k in ["normal", "çalıştı"]):
        return 58.0
    return 50.0

def at_degerlendir(at: dict) -> dict:
    agf = float(at.get("agf", 0))
    form_skor = form_puani_hesapla(at.get("form", ""))
    idman_skor = idman_puani_hesapla(at.get("idman", ""))
    pist_uyum = float(at.get("pist_uyum", 60))
    jokey_uyum = float(at.get("jokey_uyum", 60))
    agf_skor = min(100.0, agf * 2.0)

    genel = round(
        form_skor * 0.30 +
        agf_skor * 0.25 +
        pist_uyum * 0.20 +
        idman_skor * 0.15 +
        jokey_uyum * 0.10,
        1
    )

    if genel >= 80 and agf >= 30:
        etiket = "BANKO"
    elif genel >= 68:
        etiket = "PLASE"
    else:
        etiket = "SÜRPRİZ"

    gerekce = (
        f"Son form {form_skor}/100, pist uyumu {int(pist_uyum)}/100, "
        f"idman {int(idman_skor)}/100 ve %{agf} AGF dengesiyle {etiket} adayı."
    )

    return {
        **at,
        "form_skor": form_skor,
        "idman_skor": idman_skor,
        "genel_skor": genel,
        "etiket": etiket,
        "yorum": gerekce,
    }

def veri_cek():
    return {
        "tarih": datetime.now(TR_SAAT).strftime("%d.%m.%Y"),
        "guncelleme": datetime.now(TR_SAAT).strftime("%H:%M"),
        "hipodromlar": [
            {
                "ad": "İstanbul (Veliefendi)",
                "kosular": [
                    {
                        "no": 1,
                        "saat": "14:30",
                        "mesafe": "1400 Sentetik",
                        "atlar": [
                            {"no": 1, "ad": "ÖRNEK FAVORİ", "jokey": "A. Jokey", "form": "1-1-2-1", "agf": 42, "pist_uyum": 92, "jokey_uyum": 88, "idman": "800/48.9 çok rahat"},
                            {"no": 2, "ad": "ÖRNEK PLASE", "jokey": "B. Jokey", "form": "2-3-1-4", "agf": 21, "pist_uyum": 78, "jokey_uyum": 75, "idman": "600/37.2 iyi"},
                            {"no": 3, "ad": "ÖRNEK SÜRPRİZ", "jokey": "C. Jokey", "form": "5-2-4-1", "agf": 9, "pist_uyum": 70, "jokey_uyum": 64, "idman": "600/36.8 diri"},
                        ]
                    }
                ]
            }
        ]
    }

def main():
    ham = veri_cek()
    for hip in ham["hipodromlar"]:
        for kosu in hip["kosular"]:
            degerlendirilmis = [at_degerlendir(a) for a in kosu["atlar"]]
            degerlendirilmis.sort(key=lambda x: x["genel_skor"], reverse=True)
            kosu["atlar"] = degerlendirilmis

    with open("bulten.json", "w", encoding="utf-8") as f:
        json.dump(ham, f, ensure_ascii=False, indent=2)
    print("bulten.json güncellendi.")

if __name__ == "__main__":
    main()
