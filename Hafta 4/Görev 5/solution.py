"""
Hafta 4 - Görev 5: 3x3 Laplacian çekirdeği ile kenar tespiti

  Laplacian (4-komşu) = [[0 1 0], [1 -4 1], [0 1 0]]
  Laplacian (8-komşu) = [[1 1 1], [1 -8 1], [1 1 1]]

Laplacian ikinci türevdir: kenarın TAM ortasında işaret değiştirir (sıfırdan geçer).
Bu yüzden iki şekilde kenar haritası çıkarılır:
  a) |Laplacian| > eşik   (basit ama kenarı iki çizgi halinde verir)
  b) Sıfır geçişi (zero-crossing) -> ince, tek çizgilik kenar
Filtreden önce 5x5 Gauss (sigma=1) uygulanır, sonuçlar Sobel ve Prewitt ile kıyaslanır.
"""
import os
import sys
import cv2
import numpy as np

KLASOR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(KLASOR))
from ortak import (gri_oku, gauss, uygula, olcekle, gradyan_buyuklugu, sifir_gecisi,  # noqa: E402
                   sentetik_oku, dogruluk, en_iyi_esik, panel, goster,
                   LAPLACIAN_4, LAPLACIAN_8, SOBEL_X, SOBEL_Y, PREWITT_X, PREWITT_Y)


def en_iyi_sifir_gecisi(lap, gt):
    """Sıfır geçişi eşiğini (oransal) sentetik görüntüde F1'e göre seç."""
    en_iyi = (0, 0)
    for oran in np.arange(0.01, 0.95, 0.01):
        f = dogruluk(sifir_gecisi(lap, oran), gt)[2]
        if f > en_iyi[0]:
            en_iyi = (f, oran)
    return en_iyi[1]


def main():
    print("=" * 66)
    print("   HAFTA 4 - GOREV 5: 3x3 Laplacian (Sobel / Prewitt ile kiyas)")
    print("=" * 66)

    # ---- Sentetik görüntüde doğruluk (her yönteme kendi en iyi eşiği) ----
    sen, gt = sentetik_oku()
    sen_g = gauss(sen)
    sonuc = {}
    for ad, k in (("Laplacian-4", LAPLACIAN_4), ("Laplacian-8", LAPLACIAN_8)):
        lap = uygula(sen_g, k)
        e, p, r, f = en_iyi_esik(lap, gt)
        sonuc[f"{ad} |L|>esik"] = (p, r, f, olcekle(lap) > e)
        oran = en_iyi_sifir_gecisi(lap, gt)
        zc = sifir_gecisi(lap, oran)
        sonuc[f"{ad} sifir gecisi"] = (*dogruluk(zc, gt), zc > 0)
    for ad, (kx, ky) in (("Sobel", (SOBEL_X, SOBEL_Y)), ("Prewitt", (PREWITT_X, PREWITT_Y))):
        g = gradyan_buyuklugu(uygula(sen_g, kx), uygula(sen_g, ky))
        e, p, r, f = en_iyi_esik(g, gt)
        sonuc[f"{ad} |G|>esik"] = (p, r, f, olcekle(g) > e)

    gt_say = (gt > 0).sum()
    print("\nSentetik goruntu (gurultu s=12, Gauss 5x5 sonrasi), tolerans 2 px")
    print(f"  {'Yontem':28s} {'Precision':>9} {'Recall':>7} {'F1':>6} {'Kalinlik*':>9}")
    for ad, (p, r, f, m) in sonuc.items():
        print(f"  {ad:28s} {p:9.3f} {r:7.3f} {f:6.3f} {m.sum()/gt_say:9.2f}")
    print("  * Kalinlik = bulunan kenar pikseli / gercek kenar pikseli (1'e yakin = ince kenar)")

    # ---- Gerçek görüntü ----
    gri = gri_oku()
    yumusak = gauss(gri)
    lap4 = uygula(yumusak, LAPLACIAN_4)
    lap8 = uygula(yumusak, LAPLACIAN_8)
    lap4_ham = uygula(gri, LAPLACIAN_4)
    zc4 = sifir_gecisi(lap4, 0.15)
    zc4_ham = sifir_gecisi(lap4_ham, 0.15)
    zc8 = sifir_gecisi(lap8, 0.15)
    sobel = olcekle(gradyan_buyuklugu(uygula(yumusak, SOBEL_X), uygula(yumusak, SOBEL_Y)))
    prewitt = olcekle(gradyan_buyuklugu(uygula(yumusak, PREWITT_X), uygula(yumusak, PREWITT_Y)))
    isaretli = np.clip(128 + lap4 / np.abs(lap4).max() * 127 * 3, 0, 255).astype(np.uint8)

    print("\nGercek goruntu: sifir gecisi kenar piksel orani (esik %15)")
    print(f"  Laplacian-4 Gauss YOK : %{100*np.mean(zc4_ham>0):.1f}")
    print(f"  Laplacian-4 Gauss VAR : %{100*np.mean(zc4>0):.1f}")
    print(f"  Laplacian-8 Gauss VAR : %{100*np.mean(zc8>0):.1f}")

    cv2.imwrite(os.path.join(KLASOR, "laplacian4.png"), olcekle(lap4))
    cv2.imwrite(os.path.join(KLASOR, "laplacian4_sifir_gecisi.png"), zc4)
    cv2.imwrite(os.path.join(KLASOR, "laplacian8_sifir_gecisi.png"), zc8)
    p1 = panel([
        [(isaretli, "Gauss+Laplacian-4 (isaretli x3)"), (olcekle(lap4), "|Laplacian-4|"),
         (zc4_ham, "Sifir gecisi - Gauss YOK")],
        [(zc4, "Sifir gecisi L4 - Gauss VAR"), (sobel, "Gauss+Sobel |G|"), (prewitt, "Gauss+Prewitt |G|")],
    ])
    cv2.imwrite(os.path.join(KLASOR, "karsilastirma.png"), p1)
    s = {k: v[3].astype(np.uint8) * 255 for k, v in sonuc.items()}
    p2 = panel([
        [(sen, "Sentetik (s=12)"), (gt, "Gercek kenar (GT)"), (s["Laplacian-4 |L|>esik"], "L4 |L|>esik")],
        [(s["Laplacian-4 sifir gecisi"], "L4 sifir gecisi"), (s["Sobel |G|>esik"], "Sobel |G|>esik"),
         (s["Prewitt |G|>esik"], "Prewitt |G|>esik")],
    ])
    cv2.imwrite(os.path.join(KLASOR, "sentetik_karsilastirma.png"), p2)
    print("\nKaydedildi: laplacian4.png, laplacian4_sifir_gecisi.png, laplacian8_sifir_gecisi.png,"
          " karsilastirma.png, sentetik_karsilastirma.png")
    goster({"Gorev 5 - Laplacian": p1, "Gorev 5 - Sentetik": p2})


if __name__ == "__main__":
    main()
