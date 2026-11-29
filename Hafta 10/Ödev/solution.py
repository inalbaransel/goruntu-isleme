"""
Hafta 10 - Ödev: Seyrek (sparse) stereo - yalnızca kenar piksellerinin eşleştirilmesi

  1) Referans (sağ, col3) resimde Canny ile kenarlar bulunur.
  2) Yatay kenarlar atılır: epipolar doğru yatay olduğu için yatay bir kenar boyunca
     her konum birbirine benzer -> eşleşme belirsizdir (açıklık / aperture problemi).
  3) YALNIZCA kalan kenar piksellerinde, sol resimde (col1) aynı satırda 0..31 kaydırma
     için 9x9 SAD maliyeti hesaplanır; en küçük maliyet = fark. Benzersizlik testi ile
     belirsiz eşleşmeler elenir.
  4) Yoğun (dense) yöntemlerle hız ve doğruluk kıyaslanır:
       cv2.StereoBM, cv2.StereoSGBM, kendi blok eşleştirmemiz (Görev 2), kendi SGM'imiz (Görev 4)

Doğruluk Tsukuba gerçek fark haritasına göre ölçülür (bkz. ../stereo_ortak.py).
"""
import importlib.util
import os
import sys
import time
import cv2
import numpy as np

KLASOR = os.path.dirname(os.path.abspath(__file__))
HAFTA = os.path.dirname(KLASOR)
sys.path.insert(0, HAFTA)
from stereo_ortak import (oku, sag_referans, degerlendir, renklendir, etiket,  # noqa: E402
                          opencv_bm, opencv_sgbm, MAKS_FARK)

BLOK = 9
CANNY = (50, 120)
BENZERSIZLIK = 0.9      # en iyi maliyet < 0.9 x (d±1 dışındaki) ikinci en iyi olmalı


def modul_yukle(gorev):
    """'Görev 2/solution.py' gibi boşluklu klasördeki modülü içe aktar."""
    yol = os.path.join(HAFTA, gorev, "solution.py")
    spec = importlib.util.spec_from_file_location(gorev.replace(" ", "_"), yol)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# --------------------------------------------------------------------------
# Seyrek stereo
# --------------------------------------------------------------------------
def kenarlari_bul(ref, sadece_dikey=True):
    kenar = cv2.Canny(cv2.GaussianBlur(ref, (5, 5), 1.0), *CANNY) > 0
    if sadece_dikey:
        gx = cv2.Sobel(ref, cv2.CV_32F, 1, 0, ksize=3)
        gy = cv2.Sobel(ref, cv2.CV_32F, 0, 1, ksize=3)
        kenar &= np.abs(gx) > 0.5 * np.abs(gy)        # yatay kenarları (gx ≈ 0) at
    return kenar


def seyrek_eslestir(ref, hedef, kenar, maks_fark=MAKS_FARK, blok=BLOK):
    """ref = sağ resim (col3), hedef = sol resim (col1).  ref(y, x) <-> hedef(y, x + d).
    Maliyet yalnızca kenar piksellerinde hesaplanır."""
    h, w = ref.shape
    r = blok // 2
    ys, xs = np.nonzero(kenar)
    ic = (ys >= r) & (ys < h - r) & (xs >= r) & (xs < w - r - maks_fark)
    ys, xs = ys[ic], xs[ic]
    R = ref.astype(np.float32)
    T = hedef.astype(np.float32)

    maliyet = np.zeros((len(ys), maks_fark), np.float32)
    for oy in range(-r, r + 1):
        for ox in range(-r, r + 1):
            rv = R[ys + oy, xs + ox]                          # (N,)
            for d in range(maks_fark):
                maliyet[:, d] += np.abs(rv - T[ys + oy, xs + ox + d])

    d = maliyet.argmin(axis=1)
    en_iyi = maliyet[np.arange(len(d)), d]
    komsu = np.abs(np.arange(maks_fark)[None] - d[:, None]) <= 1
    ikinci = np.where(komsu, np.inf, maliyet).min(axis=1)
    iyi = en_iyi < BENZERSIZLIK * ikinci

    # parabolik alt-piksel
    df = d.astype(np.float32)
    ok = (d > 0) & (d < maks_fark - 1)
    i = np.nonzero(ok)[0]
    c0, c1, c2 = maliyet[i, d[i] - 1], maliyet[i, d[i]], maliyet[i, d[i] + 1]
    payda = c0 - 2 * c1 + c2
    p = payda > 0
    df[i[p]] += 0.5 * (c0[p] - c2[p]) / payda[p]

    fark = np.full((h, w), -1, np.float32)
    fark[ys[iyi], xs[iyi]] = df[iyi]
    return fark


def main():
    sol, sag, gt = oku(KLASOR)
    g2 = modul_yukle("Görev 2")
    g4 = modul_yukle("Görev 4")

    print("=" * 78)
    print("  HAFTA 10 - ODEV: Seyrek (kenar tabanli) stereo vs yogun stereo")
    print("=" * 78)

    t = time.perf_counter()
    kenar_hepsi = kenarlari_bul(sag, sadece_dikey=False)
    kenar = kenarlari_bul(sag)
    t_kenar = time.perf_counter() - t
    print(f"Canny kenar pikseli: {kenar_hepsi.sum()}  -> yatay kenarlar atildiktan sonra: {kenar.sum()}"
          f"  (resmin %{100 * kenar.mean():.1f}'i)")

    yontemler = {
        "Seyrek: kenar (tum yonler)": lambda: seyrek_eslestir(sag, sol, kenar_hepsi),
        "Seyrek: kenar (yatay haric)": lambda: seyrek_eslestir(sag, sol, kenar),
        "Yogun: cv2.StereoBM": lambda: sag_referans(opencv_bm, sol, sag),
        "Yogun: cv2.StereoSGBM": lambda: sag_referans(opencv_sgbm, sol, sag),
        "Yogun: kendi BM (Gorev 2)": lambda: sag_referans(g2.blok_eslestir, sol, sag),
        "Yogun: kendi SGM (Gorev 4)": lambda: sag_referans(g4.sgm, sol, sag),
    }

    print(f"\n{'':30s} {'--- tum resim ---':>27}   {'-- kenar pikselleri --':>24}")
    print(f"{'Yontem':30s} {'Kotu>2px':>9} {'Ort.hata':>8} {'Kapsama':>8}   {'Kotu>2px':>9} {'Ort.hata':>8} "
          f"{'Sure(ms)':>9} {'Gecerli px':>10}")
    sonuclar = {}
    for ad, f in yontemler.items():
        f()                                   # ısınma
        tekrar = 5 if "kendi" not in ad and "Seyrek" not in ad else 1
        t = time.perf_counter()
        for _ in range(tekrar):
            d = f()
        sure = (time.perf_counter() - t) / tekrar * 1000
        if ad.startswith("Seyrek"):
            sure += t_kenar * 1000 / 2        # kenar bulma süresi de dahil
        k_t, m_t, c_t = degerlendir(d, gt)
        k_k, m_k, _ = degerlendir(d, gt, maske=kenar)
        sonuclar[ad] = d
        print(f"{ad:30s} {k_t:8.1f}% {m_t:8.2f} {c_t:7.1f}%   {k_k:8.1f}% {m_k:8.2f} {sure:9.1f} {(d >= 0).sum():10d}")

    # Seyrek sonucu göz için büyüt (tek piksellik noktalar küçük resimde görünmüyor)
    def kalin(d):
        renkli = renklendir(d)
        maske = (d >= 0).astype(np.uint8)
        genis = cv2.dilate(renkli, np.ones((2, 2), np.uint8))
        return np.where(cv2.dilate(maske, np.ones((2, 2), np.uint8))[..., None] > 0, genis, 0).astype(np.uint8)

    hatali = np.zeros((*gt.shape, 3), np.uint8)
    d_s = sonuclar["Seyrek: kenar (yatay haric)"]
    v = (d_s >= 0) & (gt > 0)
    hatali[v & (np.abs(d_s - gt) <= 2)] = (0, 200, 0)
    hatali[v & (np.abs(d_s - gt) > 2)] = (0, 0, 255)
    hatali = cv2.dilate(hatali, np.ones((2, 2), np.uint8))

    panel = np.vstack([
        np.hstack([etiket(cv2.cvtColor(sag, cv2.COLOR_GRAY2BGR), "Sag resim (col3)"),
                   etiket((kenar * 255).astype(np.uint8), "Kenarlar (yatay haric)"),
                   etiket(renklendir(np.where(gt > 0, gt, -1)), "Gercek fark")]),
        np.hstack([etiket(kalin(d_s), "Seyrek fark (kenarlar)"),
                   etiket(hatali, "Seyrek: yesil dogru / kirmizi hatali"),
                   etiket(renklendir(sonuclar["Yogun: cv2.StereoSGBM"]), "Yogun: cv2.StereoSGBM")]),
    ])
    cv2.imwrite(os.path.join(KLASOR, "karsilastirma.png"), panel)
    cv2.imwrite(os.path.join(KLASOR, "seyrek_fark.png"), kalin(d_s))
    print("\nKaydedildi: karsilastirma.png, seyrek_fark.png")


if __name__ == "__main__":
    main()
