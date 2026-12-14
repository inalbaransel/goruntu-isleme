"""
Hafta 11 - Görev 1: nxn komşulukta 8 seleli parlaklık histogramı (yerel mod)

Her piksel için nxn komşuluktaki parlaklıklar 8 seleye (0-31, 32-63, ..., 224-255)
dağıtılır; çıktı piksele histogramın en yüksek seleli id'si (0..7) yazılır.
Çıktı x32 ile 0..224 aralığına çekilip kaydedilir.

Hızlı yöntem: her sele için ikili maske (piksel o seledeyse 1) üretilir, maske
nxn kutu filtresiyle toplanır -> o seledeki komşu sayısı. 8 sayının argmax'ı = sonuç.
"""
import os
import sys
import cv2
import numpy as np

KLASOR = os.path.dirname(os.path.abspath(__file__))
RESIM = os.path.join(KLASOR, "..", "goruntu.jpg")
SELE = 8


def yerel_histogram_modu(gri, n):
    sele_id = (gri.astype(np.int32) * SELE) // 256          # 0..7
    sayilar = np.empty((SELE,) + gri.shape, np.float32)
    for s in range(SELE):
        maske = (sele_id == s).astype(np.float32)
        sayilar[s] = cv2.boxFilter(maske, -1, (n, n), normalize=False,
                                   borderType=cv2.BORDER_REFLECT)
    return np.argmax(sayilar, axis=0).astype(np.uint8)     # eşitlikte küçük id


def yerel_histogram_modu_dongu(gri, n):
    """Doğrulama için düz (yavaş) tanım: her piksel için histogram + argmax."""
    r = n // 2
    p = np.pad(gri, r, mode="symmetric")
    h, w = gri.shape
    cikti = np.zeros((h, w), np.uint8)
    for y in range(h):
        for x in range(w):
            hist = np.bincount((p[y:y + n, x:x + n].ravel().astype(int) * SELE) // 256,
                               minlength=SELE)
            cikti[y, x] = np.argmax(hist)
    return cikti


def main():
    gri = cv2.imread(RESIM, cv2.IMREAD_GRAYSCALE)
    if gri is None:
        raise SystemExit("goruntu.jpg okunamadı")

    # Hızlı yöntem = düz tanım mı? Küçük bir parça üzerinde kontrol.
    parca = gri[200:260, 200:260]
    assert np.array_equal(yerel_histogram_modu(parca, 7), yerel_histogram_modu_dongu(parca, 7))
    print("Hızlı yöntem düz döngüyle aynı sonucu veriyor (60x60 parça, n=7).")

    paneller = [cv2.cvtColor(gri, cv2.COLOR_GRAY2BGR)]
    basliklar = ["orijinal"]
    for n in (3, 7, 15):
        sonuc = yerel_histogram_modu(gri, n)
        kayit = sonuc * 32                                   # 0..7 -> 0..224
        cv2.imwrite(os.path.join(KLASOR, f"histogram_modu_n{n}.png"), kayit)
        print(f"n={n:2d}: sele dağılımı", np.bincount(sonuc.ravel(), minlength=SELE))
        paneller.append(cv2.cvtColor(kayit, cv2.COLOR_GRAY2BGR))
        basliklar.append(f"n={n}  (id x 32)")

    for p, b in zip(paneller, basliklar):
        cv2.putText(p, b, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    cv2.imwrite(os.path.join(KLASOR, "karsilastirma.png"),
                np.vstack([np.hstack(paneller[:2]), np.hstack(paneller[2:])]))


if __name__ == "__main__":
    main()
