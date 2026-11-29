"""
Hafta 4 - Görev 4: Sobel ve Prewitt operatörlerinin sayısal karşılaştırması

README.md'deki karşılaştırma metninde kullanılan bütün sayılar bu betikten gelir:
  1) Gerçek görüntüde iki operatörün |G| haritalarının benzerliği
  2) Sentetik (kenarları bilinen) görüntüde farklı gürültü seviyelerinde F1
  3) Yön bağımsızlığı (izotropi): bir dairenin kenarında cevap ne kadar sabit?
  4) Çalışma süresi
"""
import os
import sys
import time
import cv2
import numpy as np

KLASOR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(KLASOR))
from ortak import (gri_oku, gauss, uygula, olcekle, gradyan_buyuklugu, sentetik_uret,  # noqa: E402
                   en_iyi_esik, panel, goster, PREWITT_X, PREWITT_Y, SOBEL_X, SOBEL_Y)

OPERATORLER = {"Prewitt": (PREWITT_X, PREWITT_Y), "Sobel": (SOBEL_X, SOBEL_Y)}


def buyukluk(img, ad):
    kx, ky = OPERATORLER[ad]
    return gradyan_buyuklugu(uygula(img, kx), uygula(img, ky))


def izotropi(ad):
    """Pürüzsüz kenarlı bir dairede, kenar üzerindeki |G| değerlerinin
    değişim katsayısı (std/ortalama). Küçük = yönden bağımsız (iyi)."""
    n = 1024
    buyuk = np.zeros((n, n), np.float32)
    cv2.circle(buyuk, (n // 2, n // 2), 400, 255, -1)
    daire = cv2.resize(buyuk, (256, 256), interpolation=cv2.INTER_AREA)  # kenar yumuşak (anti-alias)
    g = buyukluk(daire, ad)
    y, x = np.mgrid[:256, :256]
    r = np.hypot(x - 127.5, y - 127.5)
    halka = np.abs(r - 100) < 1.5
    # Her yön için halka kesitindeki en büyük cevap
    aci = np.round(np.degrees(np.arctan2(y - 127.5, x - 127.5))).astype(int)
    tepeler = [g[halka & (aci == a)].max() for a in range(-180, 180) if (halka & (aci == a)).any()]
    tepeler = np.array(tepeler)
    return tepeler.std() / tepeler.mean(), tepeler.min(), tepeler.max()


def sure_olc(img, ad, tekrar=200):
    buyukluk(img, ad)  # ısınma
    t = time.perf_counter()
    for _ in range(tekrar):
        buyukluk(img, ad)
    return (time.perf_counter() - t) / tekrar * 1000


def main():
    print("=" * 66)
    print("   HAFTA 4 - GOREV 4: Sobel vs Prewitt")
    print("=" * 66)

    # ---- 1) Gerçek görüntü ----
    gri = gri_oku()
    yumusak = gauss(gri)
    gp = buyukluk(yumusak, "Prewitt")
    gs = buyukluk(yumusak, "Sobel")
    oran = gs.sum() / gp.sum()
    korelasyon = np.corrcoef(gp.ravel(), gs.ravel())[0, 1]
    np_ = gp / gp.max()
    ns = gs / gs.max()
    print("\n[1] Gercek goruntu (Gauss 5x5 sonrasi)")
    print(f"  |G| max            Prewitt={gp.max():.0f}   Sobel={gs.max():.0f}")
    print(f"  Toplam |G| orani (Sobel/Prewitt) : {oran:.3f}   (teorik basamak kenar: 4/3 = 1.333)")
    print(f"  Korelasyon                        : {korelasyon:.4f}")
    print(f"  Normalize fark ortalamasi         : {np.abs(np_ - ns).mean():.4f}")

    # ---- 2) Sentetik görüntü, farklı gürültü ----
    print("\n[2] Sentetik goruntu - en iyi esikte F1 (tolerans 2 px)")
    print(f"  {'gurultu s':>9} | {'Prewitt ham':>11} {'Sobel ham':>10} | {'Prewitt+G':>10} {'Sobel+G':>8}")
    f1_tablo = []
    for s in (0, 10, 20, 30):
        img, gt = sentetik_uret(gurultu_sigma=s)
        satir = []
        for g_on in (False, True):
            girdi = gauss(img) if g_on else img
            for ad in ("Prewitt", "Sobel"):
                satir.append(en_iyi_esik(buyukluk(girdi, ad), gt)[3])
        f1_tablo.append((s, *satir))
        print(f"  {s:>9} | {satir[0]:>11.3f} {satir[1]:>10.3f} | {satir[2]:>10.3f} {satir[3]:>8.3f}")

    # ---- 3) İzotropi ----
    print("\n[3] Yon bagimsizligi (daire kenarinda |G| degisim katsayisi, kucuk = iyi)")
    for ad in OPERATORLER:
        cv, mn, mx = izotropi(ad)
        print(f"  {ad:8s}: std/ort = {cv:.4f}   (min={mn:.0f}, max={mx:.0f}, max/min={mx/mn:.3f})")

    # ---- 4) Süre ----
    print("\n[4] Calisma suresi (512x512, Gx+Gy+|G|, 200 tekrar ortalamasi)")
    for ad in OPERATORLER:
        print(f"  {ad:8s}: {sure_olc(yumusak, ad):.3f} ms")

    # ---- Görsel ----
    fark = np.clip(np.abs(np_ - ns) * 4 * 255, 0, 255).astype(np.uint8)
    img30, _ = sentetik_uret(gurultu_sigma=30)
    p = panel([
        [(olcekle(gp), "Prewitt |G|"), (olcekle(gs), "Sobel |G|"), (fark, "|fark| x4 (normalize)")],
        [(img30, "Sentetik, gurultu s=30"), (olcekle(buyukluk(img30, "Prewitt")), "Prewitt (Gauss yok)"),
         (olcekle(buyukluk(img30, "Sobel")), "Sobel (Gauss yok)")],
    ])
    cv2.imwrite(os.path.join(KLASOR, "karsilastirma.png"), p)
    print("\nKaydedildi: karsilastirma.png")
    goster({"Gorev 4 - Sobel vs Prewitt": p})


if __name__ == "__main__":
    main()
