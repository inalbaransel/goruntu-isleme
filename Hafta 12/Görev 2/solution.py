"""
Hafta 12 - Görev 2: Fikstür doluluk kontrolü

1) TM_CCOEFF_NORMED + eşik + cv2.dnn.NMSBoxes ile tüm parçalar bulunur.
2) Her cep (fikstürün bilinen ızgarası: doğru cevap dosyasındaki merkezler) için
   şablon -180..180° arası 3° adımla döndürülerek cep çevresinde denenir (en iyi skor + açı):
   - en iyi skor < 0.3                      -> BOŞ (cepte parça yapısı yok)
   - eşik üstü düz tespit var:
       dönmüş şablon belirgin daha iyiyse    -> TERS/EĞİK
       merkez deliği karanlıksa / değilse   -> DOĞRU / KUSURLU
   - düz tespit yok: dönmüş şablon eşiği geçiyorsa -> TERS/EĞİK, geçmiyorsa -> KUSURLU
3) Sonuç doğru cevapla karşılaştırılır; fikstur_B için 0.6 ve 0.8 eşikleri ayrıca raporlanır.
"""
import os
import sys
import cv2
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from ortak import gri_oku, json_oku, nms_bul

KLASOR = os.path.dirname(os.path.abspath(__file__))
YAKIN = 8          # tespit-cep merkezi eşleşme toleransı (px)
ARAMA = 10         # dönmüş şablon için cep çevresinde arama payı (px)
ASCII = str.maketrans("ŞĞİÜÖÇ", "SGIUOC")  # putText Türkçe harf çizemez
BOS_ESIK = 0.3     # hiçbir açıda bu skora ulaşamayan cep boştur


def cevap_etiketi(c):
    if c["durum"] == "bos":
        return "BOŞ"
    if c["durum"] == "kusurlu":
        return "KUSURLU"
    if "aci_derece" in c:
        return "TERS/EĞİK"
    return "DOĞRU"


def don(sablon, aci):
    h, w = sablon.shape
    M = cv2.getRotationMatrix2D((w / 2, h / 2), aci, 1.0)
    return cv2.warpAffine(sablon, M, (w, h), borderMode=cv2.BORDER_REPLICATE)


def en_iyi_aci(resim, sablon, cx, cy):
    h, w = sablon.shape
    x0, y0 = int(cx - w / 2 - ARAMA), int(cy - h / 2 - ARAMA)
    roi = resim[y0:y0 + h + 2 * ARAMA, x0:x0 + w + 2 * ARAMA]
    en = (-1, 0)
    for aci in range(-180, 180, 3):
        s = cv2.matchTemplate(roi, don(sablon, aci), cv2.TM_CCOEFF_NORMED).max()
        if s > en[0]:
            en = (s, aci)
    return en


def merkez_karanlik(resim, cx, cy, sablon):
    """Merkez deliği (şablonun merkezindeki koyu daire) var mı? Merkez 6x6 bölge,
    parçanın parlak gövdesine (merkezden ~12 px halka) göre belirgin koyu olmalı."""
    cx, cy = int(round(cx)), int(round(cy))
    merkez = resim[cy - 3:cy + 3, cx - 3:cx + 3].mean()
    halka = np.concatenate([resim[cy - 13:cy - 10, cx - 3:cx + 3].ravel(),
                            resim[cy - 3:cy + 3, cx - 13:cx - 10].ravel()]).mean()
    return merkez < 0.6 * halka


def denetle(ad, esik, ciz=True):
    resim = gri_oku(f"{ad}.png")
    sablon = gri_oku("sablon_parca.png")
    sh, sw = sablon.shape
    cevap = json_oku(f"{ad}_dogru_cevap.json")
    skor = cv2.matchTemplate(resim, sablon, cv2.TM_CCOEFF_NORMED)
    tespitler = nms_bul(skor, sw, sh, esik)

    renkli = cv2.cvtColor(resim, cv2.COLOR_GRAY2BGR)
    satirlar, dogru_say = [], 0
    for c in cevap["cepler"]:
        cx, cy = c["merkez_xy"]
        s_don, aci = en_iyi_aci(resim, sablon, cx, cy)
        yakin = [t for t in tespitler if np.hypot(t[0] - cx, t[1] - cy) <= YAKIN]
        if s_don < BOS_ESIK:
            durum, detay = "BOŞ", f"en iyi (dönmüş) skor={s_don:.2f}"
        elif yakin:
            s = yakin[0][2]
            if abs(aci) >= 4 and s_don - s > 0.03:
                durum, detay = "TERS/EĞİK", f"düz skor={s:.2f}, {aci}° döndürünce {s_don:.2f}"
            elif merkez_karanlik(resim, yakin[0][0], yakin[0][1], sablon):
                durum, detay = "DOĞRU", f"skor={s:.2f}"
            else:
                durum, detay = "KUSURLU", f"skor={s:.2f}, merkez deliği yok"
        elif s_don >= esik and abs(aci) >= 4:
            durum, detay = "TERS/EĞİK", f"düz tespit yok, {aci}° döndürünce {s_don:.2f}"
        else:
            durum, detay = "KUSURLU", f"eşik altı: en iyi skor {s_don:.2f} (açı {aci}°)"
        beklenen = cevap_etiketi(c)
        dogru_say += durum == beklenen
        satirlar.append((c["satir"], c["sutun"], durum, beklenen, detay))

        renk = {"DOĞRU": (0, 200, 0), "BOŞ": (200, 120, 0),
                "TERS/EĞİK": (0, 165, 255), "KUSURLU": (0, 0, 255)}[durum]
        cv2.circle(renkli, (cx, cy), 38, renk, 3)
        cv2.putText(renkli, durum.translate(ASCII), (cx - 36, cy + 52), cv2.FONT_HERSHEY_SIMPLEX, 0.45, renk, 1)
        if durum != beklenen:
            cv2.putText(renkli, "X", (cx + 22, cy - 26), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 3)

    if ciz:
        cv2.putText(renkli, f"{ad}  esik={esik}  {dogru_say}/24 dogru", (10, 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        cv2.imwrite(os.path.join(KLASOR, f"{ad}_esik{int(esik*10):02d}.png"), renkli)
    return tespitler, satirlar, dogru_say


def main():
    for ad, esik in [("fikstur_A", 0.8), ("fikstur_B", 0.6), ("fikstur_B", 0.8)]:
        tespitler, satirlar, dogru = denetle(ad, esik)
        print(f"\n=== {ad}, eşik {esik}: {len(tespitler)} tespit (NMS sonrası), "
              f"cep durumu {dogru}/24 doğru cevapla aynı")
        for r, s, durum, beklenen, detay in satirlar:
            if durum != "DOĞRU" or beklenen != "DOĞRU":
                isaret = "✓" if durum == beklenen else "✗"
                print(f"  ({r},{s}) {durum:10s} beklenen {beklenen:10s} {isaret}  {detay}")
        print("  tespit skorları:", " ".join(f"{t[2]:.2f}" for t in tespitler))

    # fikstur_B'de eşik taraması: düz takılı 17 parçanın kaçı doğrudan bulunuyor?
    print("\nfikstur_B eşik taraması (doğrudan NMS tespiti sayısı / 17 doğru takılı parça):")
    resim, sablon = gri_oku("fikstur_B.png"), gri_oku("sablon_parca.png")
    skor = cv2.matchTemplate(resim, sablon, cv2.TM_CCOEFF_NORMED)
    for e in (0.5, 0.6, 0.7, 0.75, 0.8, 0.85, 0.9):
        print(f"  eşik {e:.2f}: {len(nms_bul(skor, 68, 68, e))} tespit")


if __name__ == "__main__":
    main()
