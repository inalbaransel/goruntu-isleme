"""
Hafta 10 - Görev 4: Semi-Global Matching (SGM / SGBM) algoritmasının kendi gerçeklemesi

cv2.StereoSGBM KULLANILMADAN, Hirschmüller'in (2005/2008) SGM algoritması NumPy ile yazıldı:

  1) Eşleştirme maliyeti C(p, d)  : 7x7 Census dönüşümü + Hamming uzaklığı
  2) Maliyet birleştirme (8 yön)  : her yön r için
         L_r(p, d) = C(p, d) + min( L_r(p-r, d),
                                    L_r(p-r, d-1) + P1,
                                    L_r(p-r, d+1) + P1,
                                    min_k L_r(p-r, k) + P2 )  -  min_k L_r(p-r, k)
     S(p, d) = sum_r L_r(p, d)
  3) Fark seçimi                  : d(p) = argmin_d S(p, d)  + parabolik alt-piksel
  4) Son işlem                    : sol-sağ tutarlılık + 3x3 medyan

P1 ve P2 "smoothness" (yumuşak geçiş) cezalarıdır; etkileri farklı değerlerle
denenip gerçek fark haritasına göre ölçülür.
"""
import os
import sys
import time
import cv2
import numpy as np

KLASOR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(KLASOR))
from stereo_ortak import (oku, sag_referans, degerlendir, renklendir, etiket,  # noqa: E402
                          opencv_sgbm, MAKS_FARK)

P1 = 8
P2 = 96
YONLER = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]   # (dy, dx)


# --------------------------------------------------------------------------
# 1) Eşleştirme maliyeti: Census + Hamming
# --------------------------------------------------------------------------
def census(img, pencere=7):
    """Her piksel için: penceredeki her komşu merkezden küçükse 1, değilse 0 -> 48 bitlik sayı.
    Parlaklık/kontrast farklarına karşı dayanıklıdır (sadece sıralama kullanılır)."""
    r = pencere // 2
    p = np.pad(img, r, mode="edge").astype(np.int16)
    h, w = img.shape
    merkez = img.astype(np.int16)
    kod = np.zeros((h, w), np.uint64)
    for dy in range(pencere):
        for dx in range(pencere):
            if dy == r and dx == r:
                continue
            kod = (kod << np.uint64(1)) | (p[dy:dy + h, dx:dx + w] < merkez).astype(np.uint64)
    return kod


def maliyet_hacmi(sol, sag, maks_fark=MAKS_FARK):
    """C[y, x, d] = Hamming( census_sol(y, x), census_sag(y, x - d) )  -> (H, W, D) float32."""
    cs, cg = census(sol), census(sag)
    h, w = sol.shape
    C = np.full((h, w, maks_fark), 48, np.float32)          # eşi olmayan piksellere en kötü maliyet
    for d in range(maks_fark):
        C[:, d:, d] = np.bitwise_count(cs[:, d:] ^ cg[:, :w - d])
    return C


# --------------------------------------------------------------------------
# 2) Yarı-global maliyet birleştirme
# --------------------------------------------------------------------------
def bir_adim(C_satir, onceki, p1, p2):
    """Tek bir yol adımı. C_satir, onceki: (N, D). Formüldeki L_r(p, d)."""
    m = onceki.min(axis=1, keepdims=True)
    aday = onceki.copy()
    aday[:, 1:] = np.minimum(aday[:, 1:], onceki[:, :-1] + p1)    # d-1'den gel (+P1)
    aday[:, :-1] = np.minimum(aday[:, :-1], onceki[:, 1:] + p1)   # d+1'den gel (+P1)
    aday = np.minimum(aday, m + p2)                               # büyük sıçrama (+P2)
    return C_satir + aday - m                                     # -m: değerler sınırsız büyümesin


def yol_birlestir(C, dy, dx, p1, p2):
    """Bir yön (dy, dx) boyunca L_r'yi hesaplar. Her adımda bütün bir sütun/satır
    vektörel olarak işlenir; çapraz yönlerde önceki sütun dy kadar kaydırılır."""
    h, w, D = C.shape
    L = np.empty_like(C)
    if dx != 0:
        xs = range(w) if dx > 0 else range(w - 1, -1, -1)
        onceki = None
        for x in xs:
            if onceki is None:
                L[:, x] = C[:, x]
            else:
                kay = np.full_like(onceki, np.nan)
                if dy > 0:
                    kay[1:] = onceki[:-1]           # p - r = (y-1, x-dx)
                elif dy < 0:
                    kay[:-1] = onceki[1:]
                else:
                    kay = onceki
                yeni = bir_adim(C[:, x], np.nan_to_num(kay, nan=0.0), p1, p2)
                # yolun başladığı (öncesi resim dışında olan) satırlarda L = C
                bos = np.isnan(kay[:, 0])
                yeni[bos] = C[bos, x]
                L[:, x] = yeni
            onceki = L[:, x]
    else:
        ys = range(h) if dy > 0 else range(h - 1, -1, -1)
        onceki = None
        for y in ys:
            L[y] = C[y] if onceki is None else bir_adim(C[y], onceki, p1, p2)
            onceki = L[y]
    return L


def sgm(sol, sag, p1=P1, p2=P2, yonler=YONLER, maks_fark=MAKS_FARK, lr_kontrol=True, _ic=False):
    C = maliyet_hacmi(sol, sag, maks_fark)
    S = np.zeros_like(C)
    for dy, dx in yonler:
        S += yol_birlestir(C, dy, dx, p1, p2)

    d = np.argmin(S, axis=2)
    fark = d.astype(np.float32)
    # Parabolik alt-piksel iyileştirme
    ic = (d > 0) & (d < maks_fark - 1)
    yy, xx = np.nonzero(ic)
    c0, c1, c2 = S[yy, xx, d[ic] - 1], S[yy, xx, d[ic]], S[yy, xx, d[ic] + 1]
    payda = c0 - 2 * c1 + c2
    ok = payda > 0
    fark[yy[ok], xx[ok]] += 0.5 * (c0[ok] - c2[ok]) / payda[ok]
    fark = cv2.medianBlur(fark, 3)
    fark[:, :maks_fark] = np.where(d[:, :maks_fark] > np.arange(maks_fark)[None], -1, fark[:, :maks_fark])

    if lr_kontrol and not _ic:
        # Sağ resmi referans alıp tekrar hesapla; iki sonuç uyuşmuyorsa piksel geçersiz (oklüzyon)
        fark_r = sag_referans(lambda a, b: sgm(a, b, p1, p2, yonler, maks_fark, _ic=True), sol, sag)
        h, w = fark.shape
        xs = np.clip(np.arange(w)[None, :] - np.rint(np.clip(fark, 0, None)).astype(int), 0, w - 1)
        uyumsuz = np.abs(fark - np.take_along_axis(fark_r, xs, axis=1)) > 1
        fark[uyumsuz] = -1
    return fark


def main():
    sol, sag, gt = oku(KLASOR)
    print("=" * 70)
    print("  HAFTA 10 - GOREV 4: Kendi SGM gerceklememiz (Census + 8 yon)")
    print("=" * 70)
    print(f"Resim {sol.shape[1]}x{sol.shape[0]}, fark 0..{MAKS_FARK - 1}, P1={P1}, P2={P2}")
    print("Degerlendirme: sag (col3) referans, gercek fark haritasina gore, kenar 18 px haric")
    print(f"\n{'Yontem':34s} {'Kotu(>2px)':>10} {'Ort.hata':>9} {'Kapsama':>8} {'Sure':>8}")

    def olc(ad, fonk):
        t = time.perf_counter()
        d = sag_referans(fonk, sol, sag)
        sure = time.perf_counter() - t
        k, m, c = degerlendir(d, gt)
        print(f"{ad:34s} {k:9.1f}% {m:9.2f} {c:7.1f}% {sure:7.2f}s")
        return d, (k, m, c, sure)

    sonuc = {}
    sonuc["cv2 SGBM"] = olc("cv2.StereoSGBM (referans)", opencv_sgbm)
    sonuc["kendi"] = olc(f"Kendi SGM (P1={P1}, P2={P2})", sgm)

    # ---- Smoothness (P1, P2) deneyi: LR kontrol kapalı, saf etkiyi görmek için ----
    print("\n[Smoothness deneyi] (sol-sag kontrolu kapali, kapsama hep %100)")
    print(f"{'P1':>4} {'P2':>5} {'Kotu(>2px)':>10} {'Ort.hata':>9}")
    deneme = [(0, 0, "P=0 (yumusatma yok = WTA)"), (2, 24, "zayif"), (P1, P2, "secilen"),
              (30, 400, "guclu"), (120, 2000, "asiri")]
    gorseller = []
    for p1, p2, ad in deneme:
        d = sag_referans(lambda a, b: sgm(a, b, p1, p2, lr_kontrol=False), sol, sag)
        k, m, _ = degerlendir(d, gt)
        print(f"{p1:4d} {p2:5d} {k:9.1f}% {m:9.2f}   {ad}")
        gorseller.append(etiket(renklendir(d), f"P1={p1} P2={p2}: %{k:.1f} kotu"))

    # Sadece yatay yollar (eski dinamik programlama yöntemi) -> çizgili sonuç
    d_yatay = sag_referans(lambda a, b: sgm(a, b, yonler=[(0, 1), (0, -1)], lr_kontrol=False), sol, sag)
    k, m, _ = degerlendir(d_yatay, gt)
    print(f"\nSadece 2 yatay yon (8 yerine)      : %{k:.1f} kotu, ort. hata {m:.2f}")

    gt_g = renklendir(np.where(gt > 0, gt, -1))
    panel1 = np.vstack([
        np.hstack([etiket(cv2.cvtColor(sag, cv2.COLOR_GRAY2BGR), "Sag resim (col3)"),
                   etiket(gt_g, "Gercek fark"), etiket(renklendir(sonuc["cv2 SGBM"][0]), "cv2.StereoSGBM")]),
        np.hstack([etiket(renklendir(sonuc["kendi"][0]), "Kendi SGM (+LR kontrol)"),
                   etiket(renklendir(d_yatay), "Kendi SGM, sadece 2 yatay yon"), gorseller[0]]),
    ])
    panel2 = np.vstack([np.hstack(gorseller[:3]), np.hstack(gorseller[2:])])
    cv2.imwrite(os.path.join(KLASOR, "karsilastirma.png"), panel1)
    cv2.imwrite(os.path.join(KLASOR, "smoothness.png"), panel2)
    cv2.imwrite(os.path.join(KLASOR, "kendi_sgm.png"), renklendir(sonuc["kendi"][0]))
    print("\nKaydedildi: karsilastirma.png, smoothness.png, kendi_sgm.png")


if __name__ == "__main__":
    main()
