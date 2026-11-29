"""
Hafta 4 - Görev 6: 7x7 Laplacian of Gaussian (LoG) ile kenar tespiti

LoG, Gauss yumuşatma ile Laplacian'ı TEK bir kernel'de birleştirir:
    LoG = Laplacian( Gauss(sigma) )
7x7 kernel formülden üretilir (sigma = 1.0 -> kernel ±3 sigma'yı kapsar).
Kenarlar LoG çıktısının sıfır geçişlerinden bulunur.

Kıyas: Sobel, Prewitt ve 3x3 Laplacian'ın
    (a) Gauss'suz (ham) ve
    (b) 5x5 Gauss'tan geçirilmiş
sonuçları ile; hem gerçek görüntüde (görsel) hem de kenarları bilinen sentetik
görüntüde farklı gürültü seviyelerinde (F1) kıyaslanır.
"""
import os
import sys
import cv2
import numpy as np

KLASOR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(KLASOR))
from ortak import (gri_oku, gauss, uygula, olcekle, gradyan_buyuklugu, sifir_gecisi,  # noqa: E402
                   sentetik_uret, dogruluk, en_iyi_esik, panel, goster, log_kernel,
                   LAPLACIAN_4, SOBEL_X, SOBEL_Y, PREWITT_X, PREWITT_Y)

LOG_BOYUT = 7
LOG_SIGMA = 1.0
LOG = log_kernel(LOG_BOYUT, LOG_SIGMA)


def en_iyi_zc(cevap, gt):
    en_iyi = (0, 0, 0, 0)
    for oran in np.arange(0.01, 0.95, 0.01):
        zc = sifir_gecisi(cevap, oran)
        p, r, f = dogruluk(zc, gt)
        if f > en_iyi[2]:
            en_iyi = (p, r, f, oran)
    return en_iyi


def yontemler(img):
    """Her yöntemin ham cevabını ve tipini ('grad' / 'zc') döndürür."""
    g = gauss(img)
    return {
        "Sobel (ham)":       (gradyan_buyuklugu(uygula(img, SOBEL_X), uygula(img, SOBEL_Y)), "grad"),
        "Sobel (Gauss)":     (gradyan_buyuklugu(uygula(g, SOBEL_X), uygula(g, SOBEL_Y)), "grad"),
        "Prewitt (ham)":     (gradyan_buyuklugu(uygula(img, PREWITT_X), uygula(img, PREWITT_Y)), "grad"),
        "Prewitt (Gauss)":   (gradyan_buyuklugu(uygula(g, PREWITT_X), uygula(g, PREWITT_Y)), "grad"),
        "Laplacian (ham)":   (uygula(img, LAPLACIAN_4), "zc"),
        "Laplacian (Gauss)": (uygula(g, LAPLACIAN_4), "zc"),
        "LoG 7x7":           (uygula(img, LOG), "zc"),
    }


def main():
    print("=" * 70)
    print(f"   HAFTA 4 - GOREV 6: {LOG_BOYUT}x{LOG_BOYUT} LoG (sigma={LOG_SIGMA})")
    print("=" * 70)
    np.set_printoptions(precision=3, suppress=True, linewidth=120)
    print("LoG kernel (toplam = %.2e):" % LOG.sum())
    print(LOG)

    # ---- Sentetik: gürültü seviyelerine göre F1 ----
    seviyeler = (5, 15, 30)
    tablo = {}
    for s in seviyeler:
        img, gt = sentetik_uret(gurultu_sigma=s)
        for ad, (cevap, tip) in yontemler(img).items():
            if tip == "grad":
                _, p, r, f = en_iyi_esik(cevap, gt)
            else:
                p, r, f, _ = en_iyi_zc(cevap, gt)
            tablo.setdefault(ad, []).append(f)
    print("\nSentetik goruntu - F1 (her yonteme kendi en iyi esigi, tolerans 2 px)")
    print(f"  {'Yontem':20s}" + "".join(f"  s={s:<4d}" for s in seviyeler))
    for ad, fler in tablo.items():
        print(f"  {ad:20s}" + "".join(f"  {f:.3f} " for f in fler))

    # ---- Gerçek görüntü ----
    gri = gri_oku()
    y = yontemler(gri)
    log_cevap = y["LoG 7x7"][0]
    log_zc = sifir_gecisi(log_cevap, 0.15)
    lap_ham_zc = sifir_gecisi(y["Laplacian (ham)"][0], 0.15)
    lap_g_zc = sifir_gecisi(y["Laplacian (Gauss)"][0], 0.15)
    isaretli = np.clip(128 + log_cevap / np.abs(log_cevap).max() * 127 * 2, 0, 255).astype(np.uint8)

    # LoG = Gauss + Laplacian olduğunu doğrula: iki adımlı yolla karşılaştır
    iki_adim = uygula(cv2.GaussianBlur(gri, (7, 7), LOG_SIGMA).astype(np.float32), LAPLACIAN_4)
    kor = np.corrcoef(iki_adim.ravel(), log_cevap.ravel())[0, 1]
    print(f"\nLoG ile 'Gauss 7x7 -> Laplacian' iki adimli sonuc korelasyonu: {kor:.3f}")

    cv2.imwrite(os.path.join(KLASOR, "log_cevap.png"), isaretli)
    cv2.imwrite(os.path.join(KLASOR, "log_sifir_gecisi.png"), log_zc)
    kernel_gorsel = cv2.resize(olcekle(LOG - LOG.min()), (300, 300), interpolation=cv2.INTER_NEAREST)
    cv2.imwrite(os.path.join(KLASOR, "log_kernel.png"), kernel_gorsel)

    p = panel([
        [(isaretli, "LoG 7x7 cevabi (isaretli)"), (log_zc, "LoG sifir gecisi"),
         (lap_ham_zc, "Laplacian sifir gec. (ham)")],
        [(lap_g_zc, "Laplacian sifir gec. (Gauss)"), (olcekle(y["Sobel (ham)"][0]), "Sobel |G| (ham)"),
         (olcekle(y["Sobel (Gauss)"][0]), "Sobel |G| (Gauss)")],
    ])
    cv2.imwrite(os.path.join(KLASOR, "karsilastirma.png"), p)

    img, gt = sentetik_uret(gurultu_sigma=30)
    ys = yontemler(img)
    def ikili(ad):
        cevap, tip = ys[ad]
        if tip == "grad":
            e = en_iyi_esik(cevap, gt)[0]
            return (olcekle(cevap) > e).astype(np.uint8) * 255
        return sifir_gecisi(cevap, en_iyi_zc(cevap, gt)[3])
    p2 = panel([
        [(img, "Sentetik s=30"), (ikili("LoG 7x7"), "LoG 7x7"), (ikili("Laplacian (ham)"), "Laplacian (ham)")],
        [(ikili("Laplacian (Gauss)"), "Laplacian (Gauss)"), (ikili("Sobel (ham)"), "Sobel (ham)"),
         (ikili("Sobel (Gauss)"), "Sobel (Gauss)")],
    ])
    cv2.imwrite(os.path.join(KLASOR, "sentetik_karsilastirma.png"), p2)
    print("Kaydedildi: log_cevap.png, log_sifir_gecisi.png, log_kernel.png, karsilastirma.png,"
          " sentetik_karsilastirma.png")
    goster({"Gorev 6 - LoG": p, "Gorev 6 - Sentetik": p2})


if __name__ == "__main__":
    main()
