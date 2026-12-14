"""
Hafta 12 - Görev 3: Kendi SSD ve NCC fonksiyonlarımız (NumPy)

my_ssd(I, T)  = Σ (I(x+i, y+j) - T(i, j))²                       (= TM_SQDIFF)
my_ncc(I, T)  = Σ (I' · T') / sqrt(Σ I'² · Σ T'²)                 (= TM_CCOEFF_NORMED)
                I', T' : pencere ve şablonun kendi ortalamaları çıkarılmış hali

Uygulama: çapraz terim Σ I·T, korelasyon teoremiyle NumPy FFT'si üzerinden
hesaplanır (doğrudan kaydırmalı hesap ~5 sn, FFT ~0.1 sn). Doğrudan tanımla
aynı olduğu sliding_window_view + einsum sürümüyle kontrol edilir. Pencere
toplamları (Σ I, Σ I²) integral resim (kümülatif toplam) ile O(1) bulunur:
    SSD = Σ I² - 2 Σ I·T + Σ T²
    NCC = (Σ I·T - n·μ_I·μ_T) / sqrt((Σ I² - n μ_I²) · Σ (T-μ_T)²)
"""
import os
import sys
import time
import cv2
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from ortak import gri_oku, json_oku, nms_bul

KLASOR = os.path.dirname(os.path.abspath(__file__))


def pencere_toplami(a, h, w):
    """Integral resim ile her hxw pencerenin toplamı -> (H-h+1, W-w+1)."""
    ii = np.zeros((a.shape[0] + 1, a.shape[1] + 1), np.float64)
    ii[1:, 1:] = a.cumsum(0).cumsum(1)
    return ii[h:, w:] - ii[:-h, w:] - ii[h:, :-w] + ii[:-h, :-w]


def capraz_dogrudan(I, T):
    """Tanım: her konum için Σ I·T. sliding_window_view kopya yapmaz (yavaş ama açık)."""
    pencereler = sliding_window_view(I, T.shape)          # (H', W', h, w) görünüm
    return np.einsum("abij,ij->ab", pencereler, T)


def capraz(I, T):
    """Aynı sonuç, FFT ile: korelasyon = IFFT( FFT(I) · conj(FFT(T)) )."""
    H, W = I.shape
    h, w = T.shape
    F = np.fft.rfft2(I, (H, W)) * np.conj(np.fft.rfft2(T, (H, W)))
    return np.fft.irfft2(F, (H, W))[:H - h + 1, :W - w + 1]


def my_ssd(I, T):
    I = I.astype(np.float64); T = T.astype(np.float64)
    h, w = T.shape
    return pencere_toplami(I * I, h, w) - 2 * capraz(I, T) + (T * T).sum()


def my_ncc(I, T):
    I = I.astype(np.float64); T = T.astype(np.float64)
    h, w = T.shape
    n = h * w
    Tp = T - T.mean()                                       # Σ T' = 0 olduğu için
    pay = capraz(I, Tp)                                     # Σ I·T' = Σ I'·T'
    S = pencere_toplami(I, h, w)
    S2 = pencere_toplami(I * I, h, w)
    var_I = np.maximum(S2 - S * S / n, 0)
    payda = np.sqrt(var_I * (Tp * Tp).sum())
    return np.where(payda > 1e-9, pay / np.maximum(payda, 1e-9), 0)


def zamanla(f, *a, tekrar=3):
    en = 1e9
    for _ in range(tekrar):
        t = time.perf_counter(); r = f(*a); en = min(en, time.perf_counter() - t)
    return r, en * 1000


def cep_skorlari(skor, cevap, sw, sh, enk):
    """Her cebin merkezi çevresinde (±3 px) en iyi skor."""
    out = []
    for c in cevap["cepler"]:
        x, y = c["merkez_xy"][0] - sw // 2, c["merkez_xy"][1] - sh // 2
        b = skor[y - 3:y + 4, x - 3:x + 4]
        out.append((b.min() if enk else b.max(), c))
    return out


def main():
    T = gri_oku("sablon_parca.png")
    sh, sw = T.shape

    print("=== 1) Doğruluk ve süre (fikstur_A)")
    I = gri_oku("fikstur_A.png")
    ssd, t_ssd = zamanla(my_ssd, I, T)
    ncc, t_ncc = zamanla(my_ncc, I, T)
    cv_ssd, t_cv_ssd = zamanla(cv2.matchTemplate, I, T, cv2.TM_SQDIFF, tekrar=10)
    cv_ncc, t_cv_ncc = zamanla(cv2.matchTemplate, I, T, cv2.TM_CCOEFF_NORMED, tekrar=10)
    for ad, b, o, tb, to in [("SSD  / TM_SQDIFF", ssd, cv_ssd, t_ssd, t_cv_ssd),
                             ("NCC  / TM_CCOEFF_NORMED", ncc, cv_ncc, t_ncc, t_cv_ncc)]:
        fark = np.abs(b - o)
        print(f"{ad:24s} boyut {b.shape} = {o.shape} | maks fark {fark.max():.3g}, "
              f"ort. fark {fark.mean():.3g}, göreli maks fark {fark.max() / np.abs(o).max():.2e}")
        print(f"{'':24s} süre: kendi {tb:7.1f} ms, OpenCV {to:6.2f} ms  (OpenCV {tb / to:.0f}x hızlı)")
    ayni = (np.unravel_index(ssd.argmin(), ssd.shape) == np.unravel_index(cv_ssd.argmin(), cv_ssd.shape),
            np.unravel_index(ncc.argmax(), ncc.shape) == np.unravel_index(cv_ncc.argmax(), cv_ncc.shape))
    print("En iyi konum aynı mı? SSD:", ayni[0], " NCC:", ayni[1])
    If, Tf = I.astype(np.float64), T.astype(np.float64)
    dogrudan, t_d = zamanla(capraz_dogrudan, If, Tf, tekrar=1)
    hizli, t_f = zamanla(capraz, If, Tf)
    print(f"Σ I·T: doğrudan (sliding_window_view+einsum) {t_d:.0f} ms, FFT {t_f:.1f} ms, "
          f"göreli maks fark {np.abs(dogrudan - hizli).max() / dogrudan.max():.1e}")

    # Kısmen açık bir döngü sürümüyle (yalnızca 30x30 konum) hızın neden önemli olduğunu göster
    t = time.perf_counter()
    for y in range(30):
        for x in range(30):
            np.sum((I[y:y + sh, x:x + sw].astype(np.float64) - T) ** 2)
    t_dongu = (time.perf_counter() - t) / 900 * ssd.size * 1000
    print(f"Çift for döngüsüyle SSD tüm resim için tahmini süre: {t_dongu:.0f} ms")

    print("\n=== 2) fikstur_B (eğimli ışık) üzerinde")
    I = gri_oku("fikstur_B.png")
    cevap = json_oku("fikstur_B_dogru_cevap.json")
    ssd = my_ssd(I, T)
    ncc = my_ncc(I, T)
    for ad, skor, enk in [("my_ssd", ssd, True), ("my_ncc", ncc, False)]:
        cs = cep_skorlari(skor, cevap, sw, sh, enk)
        dogru = [s for s, c in cs if c["durum"] == "dolu" and "aci_derece" not in c]
        bos = [s for s, c in cs if c["durum"] == "bos"]
        if enk:
            en_kotu_dogru, en_iyi_bos = max(dogru), min(bos)
            ayrik = en_kotu_dogru < en_iyi_bos
        else:
            en_kotu_dogru, en_iyi_bos = min(dogru), max(bos)
            ayrik = en_kotu_dogru > en_iyi_bos
        print(f"{ad}: doğru takılı 17 parçanın skor aralığı [{min(dogru):.4g}, {max(dogru):.4g}] "
              f"(oran {max(dogru) / max(min(dogru), 1e-9):.1f})")
        print(f"{'':7s} en kötü doğru parça {en_kotu_dogru:.4g}, en iyi boş cep {en_iyi_bos:.4g} -> "
              f"{'tek eşikle AYRILABİLİR' if ayrik else 'tek eşikle AYRILAMAZ'}")
        # Satır satır (soldan sağa ışık arttıkça) değerler
        for r in range(4):
            satir = [f"{s:9.3g}" if c["durum"] == "dolu" and "aci_derece" not in c else f"{'(' + c['durum'][:3] + ')':>9s}"
                     for s, c in cs if c["satir"] == r]
            print(f"{'':7s} satır {r}: " + " ".join(satir))

    # Sabit eşikle kaç parça bulunuyor? (doğru takılı 17 + eğik 6° = 18 civarı beklenir)
    print("\nSabit eşikle bulunan parça sayısı (NMS sonrası):")
    for e in (2e6, 5e6, 1e7, 2e7, 2.5e7):
        print(f"  SSD < {e:7.1e}: {len(nms_bul(((e - ssd) / e).astype(np.float32), sw, sh, 1e-9)):2d}")
    for e in (0.5, 0.7, 0.8, 0.9):
        print(f"  NCC > {e:7.2f}: {len(nms_bul(ncc.astype(np.float32), sw, sh, e)):2d}")

    # Görsel: iki skor haritası
    def goster(a, ters_cevir):
        a = cv2.normalize(-a if ters_cevir else a, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        return cv2.applyColorMap(a, cv2.COLORMAP_JET)
    pano = np.hstack([goster(ssd, True), goster(ncc, False)])
    cv2.putText(pano, "my_ssd (ters, kirmizi=iyi)", (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    cv2.putText(pano, "my_ncc", (ssd.shape[1] + 10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    cv2.imwrite(os.path.join(KLASOR, "fikstur_B_ssd_ncc.png"), pano)


if __name__ == "__main__":
    main()
