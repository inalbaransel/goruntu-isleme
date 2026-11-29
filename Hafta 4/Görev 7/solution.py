"""
Hafta 4 - Görev 7: OpenCV Canny ve diğer algoritmalarla kıyas (süre + doğruluk)

Kıyaslanan yöntemler (hepsi aynı 5x5 Gauss'tan sonra, LoG hariç - o kendi içinde yumuşatır):
  Prewitt |G|>T, Sobel |G|>T, Laplacian sıfır geçişi, LoG 7x7 sıfır geçişi, cv2.Canny

Süre   : 512x512 görüntüde, Gauss dahil tam kenar haritası üretim süresi (ms, 100 tekrar ort.)
Doğruluk: Kenarları kesin bilinen sentetik görüntüde Precision / Recall / F1 (tolerans 2 px)
          + kalınlık (bulunan kenar pikseli / gerçek kenar pikseli)
Her yönteme sentetik görüntüde F1'i en yüksek yapan eşik verilir (adil kıyas).
"""
import os
import sys
import time
import cv2
import numpy as np

KLASOR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(KLASOR))
from ortak import (gri_oku, gauss, uygula, olcekle, gradyan_buyuklugu, sifir_gecisi,  # noqa: E402
                   sentetik_uret, dogruluk, panel, goster, log_kernel,
                   LAPLACIAN_4, SOBEL_X, SOBEL_Y, PREWITT_X, PREWITT_Y)

LOG = log_kernel(7, 1.0)


# Her yöntem: (görüntü, parametre) -> 0/255 kenar haritası
def prewitt(img, esik):
    g = gauss(img)
    return (olcekle(gradyan_buyuklugu(uygula(g, PREWITT_X), uygula(g, PREWITT_Y))) > esik).astype(np.uint8) * 255


def sobel(img, esik):
    g = gauss(img)
    return (olcekle(gradyan_buyuklugu(uygula(g, SOBEL_X), uygula(g, SOBEL_Y))) > esik).astype(np.uint8) * 255


def laplacian(img, oran):
    return sifir_gecisi(uygula(gauss(img), LAPLACIAN_4), oran)


def log(img, oran):
    return sifir_gecisi(uygula(img, LOG), oran)


def canny(img, yuksek):
    return cv2.Canny(gauss(img), yuksek // 2, yuksek)    # alt eşik = üst eşik / 2


YONTEMLER = {
    "Prewitt":   (prewitt, range(5, 250, 2)),
    "Sobel":     (sobel, range(5, 250, 2)),
    "Laplacian": (laplacian, np.arange(0.02, 0.95, 0.02)),
    "LoG 7x7":   (log, np.arange(0.02, 0.95, 0.02)),
    "Canny":     (canny, range(10, 400, 5)),
}


def en_iyi_parametre(fonk, aralik, img, gt):
    en_iyi = None
    for prm in aralik:
        p, r, f = dogruluk(fonk(img, prm), gt)
        if en_iyi is None or f > en_iyi[3]:
            en_iyi = (prm, p, r, f)
    return en_iyi


def sure_olc(fonk, img, prm, tekrar=100):
    fonk(img, prm)  # ısınma
    t = time.perf_counter()
    for _ in range(tekrar):
        fonk(img, prm)
    return (time.perf_counter() - t) / tekrar * 1000


def main():
    cv2.setNumThreads(1)  # adil süre ölçümü: hepsi tek çekirdekte
    print("=" * 78)
    print("   HAFTA 4 - GOREV 7: Canny ve diger kenar bulucular (sure + dogruluk)")
    print("=" * 78)

    gri = gri_oku()
    seviyeler = (5, 15, 30)
    sonuclar = {ad: {} for ad in YONTEMLER}
    for s in seviyeler:
        img, gt = sentetik_uret(gurultu_sigma=s)
        gt_say = (gt > 0).sum()
        for ad, (fonk, aralik) in YONTEMLER.items():
            prm, p, r, f = en_iyi_parametre(fonk, aralik, img, gt)
            kalinlik = (fonk(img, prm) > 0).sum() / gt_say
            sonuclar[ad][s] = (prm, p, r, f, kalinlik)

    print("\n[Dogruluk] Sentetik goruntu, tolerans 2 px")
    for s in seviyeler:
        print(f"\n  Gurultu sigma = {s}")
        print(f"  {'Yontem':10s} {'Parametre':>9} {'Precision':>9} {'Recall':>7} {'F1':>6} {'Kalinlik':>8}")
        for ad in YONTEMLER:
            prm, p, r, f, k = sonuclar[ad][s]
            prm_s = f"{prm:.2f}" if isinstance(prm, float) else str(prm)
            print(f"  {ad:10s} {prm_s:>9} {p:9.3f} {r:7.3f} {f:6.3f} {k:8.2f}")

    print("\n[Sure] 512x512 gercek goruntu, Gauss dahil, 1 cekirdek, 100 tekrar ortalamasi")
    sureler = {}
    for ad, (fonk, _) in YONTEMLER.items():
        prm = sonuclar[ad][15][0]
        sureler[ad] = sure_olc(fonk, gri, prm)
        print(f"  {ad:10s}: {sureler[ad]:6.3f} ms")

    # ---- Gerçek görüntüde görsel kıyas (s=15'te bulunan eşiklerle) ----
    haritalar = {ad: fonk(gri, sonuclar[ad][15][0]) for ad, (fonk, _) in YONTEMLER.items()}
    for ad, h in haritalar.items():
        print(f"  Gercek goruntu kenar piksel orani {ad:10s}: %{100*np.mean(h>0):.1f}")
    canny_varsayilan = cv2.Canny(gauss(gri), 50, 150)
    cv2.imwrite(os.path.join(KLASOR, "canny.png"), canny_varsayilan)
    p = panel([
        [(gri, "Orijinal"), (canny_varsayilan, "Canny (50,150)"), (haritalar["Canny"], f"Canny ({sonuclar['Canny'][15][0]//2},{sonuclar['Canny'][15][0]})")],
        [(haritalar["Sobel"], "Sobel |G|>T"), (haritalar["Laplacian"], "Laplacian sifir gec."),
         (haritalar["LoG 7x7"], "LoG 7x7 sifir gec.")],
    ])
    cv2.imwrite(os.path.join(KLASOR, "karsilastirma.png"), p)

    img, gt = sentetik_uret(gurultu_sigma=15)
    s_har = {ad: fonk(img, sonuclar[ad][15][0]) for ad, (fonk, _) in YONTEMLER.items()}
    p2 = panel([
        [(img, "Sentetik s=15"), (gt, "Gercek kenar (GT)"), (s_har["Canny"], "Canny")],
        [(s_har["Sobel"], "Sobel"), (s_har["Laplacian"], "Laplacian"), (s_har["LoG 7x7"], "LoG 7x7")],
    ])
    cv2.imwrite(os.path.join(KLASOR, "sentetik_karsilastirma.png"), p2)

    # Yakınlaştırma: göz bölgesi (kalınlık farkı burada net görünüyor)
    kes = lambda h: cv2.resize(h[150:300, 100:250], (300, 300), interpolation=cv2.INTER_NEAREST)
    p3 = panel([[(kes(gri), "Goz (zoom)"), (kes(haritalar["Sobel"]), "Sobel"), (kes(haritalar["Canny"]), "Canny")]],
               olcek=1.0)
    cv2.imwrite(os.path.join(KLASOR, "zoom_goz.png"), p3)
    print("\nKaydedildi: canny.png, karsilastirma.png, sentetik_karsilastirma.png, zoom_goz.png")
    goster({"Gorev 7 - Gercek": p, "Gorev 7 - Sentetik": p2, "Gorev 7 - Zoom": p3})


if __name__ == "__main__":
    main()
