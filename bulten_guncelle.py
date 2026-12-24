import json
from datetime import datetime, timezone, timedelta

TR_SAAT = timezone(timedelta(hours=3))

UZMAN_YORUMLARI = {
    "izmir": {
        1: "2. DAYANIKLI TAY - 3. SİYAH PENÇE - 7. KIVIRCIK MEHMET",
        2: "1. SOYAKAN (Banko Tek)",
        3: "1. FREE BLOOD - 2. ABUZER BABA - 5. TOZYUTTURAN - 9. SOSAN YILDIZI (Sürpriz)",
        4: "7. IRON TEMPEST (Sürpriz) - 9. BRAVE VICTORY - 4. PERFECT WHITE (Not) - 6/8 eküri notu",
        5: "9. THE LEGACY - 2. GLOWWORM - 3. GOLDEN DOLPHIN",
        6: "1. YILMA KENAN - 5. EMEĞİN KARŞILIĞI",
        7: "3. OBRADA - 4. LODATO",
        8: "5. STEVIA (Tek)",
    },
    "antalya": {
        1: "9. ELİFCİM (Tek)",
        2: "1. DRAGON IS FATHER - 2. HAS TURBO - 3. İZOL ASLANI (Sürpriz)",
        3: "2. BİTTER ÇİKOLATA - 6. PİRAYE SULTAN - 12. O BİR KRALİÇE - 11. GÖKSÜ KATUN",
        4: "5. PENÇŞİR - 6. ÇELİKOVİÇ - 9. DENİZ KESTANESİ (Alternatif Tek)",
        5: "5. NINE TREES - 3. MONEY WELL SPENT - 6. LUPELIUS (Sürpriz)",
        6: "7. SON OF ŞÜKRAN - 6. SHAO KAHN - 4. DELİKANLI RAŞİT - 8. MISS VIRGINIA - 10. CARITA LINDA",
        7: "7. KAVALA GÜCÜ - 4. APOLLON - 5. SHEVCHENKO - 6. SILVEN - 1. ASPENDİP (Sürpriz)",
        8: "13. KEMİK KAPTAN - 1. CEZZAR BEY - 2. UZUN KÖPRÜ - 8. AĞASAÇAN (Sürpriz)",
    },
}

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

def hipodrom_anahtari(hip: dict) -> str:
    ham_id = str(hip.get("id") or hip.get("ad") or "").lower()
    if "izmir" in ham_id:
        return "izmir"
    if "antalya" in ham_id:
        return "antalya"
    return ham_id

def mevcut_bulteni_yukle() -> dict | None:
    try:
        with open("bulten.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict) and isinstance(data.get("hipodromlar"), list):
            return data
    except (FileNotFoundError, json.JSONDecodeError):
        pass
    return None

def uzman_yorumu_ekle(bulten: dict) -> dict:
    for hip in bulten.get("hipodromlar", []):
        key = hipodrom_anahtari(hip)
        kosu_yorumlari = UZMAN_YORUMLARI.get(key, {})
        for kosu in hip.get("kosular", []):
            kosu_no = kosu.get("no")
            if kosu_no in kosu_yorumlari:
                kosu["uzmanYorumu"] = kosu_yorumlari[kosu_no]
            else:
                kosu.setdefault("uzmanYorumu", "")
    return bulten

def veri_cek():
    return {
        "tarih": datetime.now(TR_SAAT).strftime("%Y-%m-%d"),
        "guncelleme": datetime.now(TR_SAAT).strftime("%H:%M"),
        "hipodromlar": [
            {
                "id": "istanbul",
                "ad": "İstanbul (Veliefendi)",
                "kosular": [
                    {
                        "no": 1,
                        "ad": "1. Koşu",
                        "saat": "14:30",
                        "mesafe": "1400",
                        "pist": "Sentetik",
                        "vipKilitli": False,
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
    mevcut = mevcut_bulteni_yukle()
    if mevcut is not None:
        ham = mevcut
        ham["guncelleme"] = datetime.now(TR_SAAT).strftime("%H:%M")
    else:
        ham = veri_cek()

    for hip in ham["hipodromlar"]:
        for kosu in hip["kosular"]:
            degerlendirilmis = [at_degerlendir(a) for a in kosu.get("atlar", [])]
            degerlendirilmis.sort(key=lambda x: x["genel_skor"], reverse=True)
            kosu["atlar"] = degerlendirilmis

    ham = uzman_yorumu_ekle(ham)

    with open("bulten.json", "w", encoding="utf-8") as f:
        json.dump(ham, f, ensure_ascii=False, indent=2)
    print("bulten.json güncellendi.")

if __name__ == "__main__":
    main()
