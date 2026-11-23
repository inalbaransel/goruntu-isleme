"""
Hafta 10 - Görev 3: Blok Benzerlik Ölçütlerinin Karşılaştırılması (SAD, SSD, ZNCC)

Görev 2'deki blok eşleştirme, blok benzerlik ölçütü değiştirilebilecek şekilde
yeniden yazıldı. Üç ölçüt aynı imzaya sahip fonksiyonlardır ve eşleştiriciye
parametre olarak verilir (C++'taki fonksiyon pointer'ının Python karşılığı):

    olcut(sol_blok, sag_blok) -> maliyet   (küçük = daha benzer)

Test senaryoları (sol resim hep aynı, sağ resim değiştirilir):
  1) Orijinal          : resimler olduğu gibi
  2) Parlaklık/kontrast: sağ resim  0.8 * I + 40  (farklı pozlama / kazanç)
  3) Gauss gürültüsü   : sağ resme sigma=10 Gauss gürültüsü
  4) Tuz-biber         : sağ resmin %5'i rastgele 0/255 (aykırı değerler)

Değerlendirme: OpenCV StereoSGBM'in orijinal resimlerdeki sonucu YAKLAŞIK
referans olarak alınır; her yöntem için referansa 1 pikselden yakın piksellerin
oranı, geçersiz piksel oranı ve süre ölçülür.
"""
import os
import time
import cv2
import numpy as np

KLASOR = os.path.dirname(os.path.abspath(__file__))
SOL_DOSYA = os.path.join(KLASOR, "scene1.row3.col1.ppm")
SAG_DOSYA = os.path.join(KLASOR, "scene1.row3.col3.ppm")

MAKS_FARK = 32
BLOK = 11
EPS = 1e-6


# ==========================================================================
# 1) Benzerlik ölçütleri - hepsi aynı imza: (sol_blok, sag_blok) -> maliyet
# ==========================================================================
def sad(a, b):
    """Sum of Absolute Differences:  Σ |a - b|"""
    return np.abs(a - b).sum()


def ssd(a, b):
    """Sum of Squared Differences:  Σ (a - b)²"""
    return ((a - b) ** 2).sum()


def zncc(a, b):
    """Zero-mean Normalized Cross Correlation, maliyete çevrilmiş hali: 1 - ZNCC.
    ZNCC = Σ (a-ā)(b-b̄) / sqrt(Σ(a-ā)² · Σ(b-b̄)²)  ∈ [-1, 1]  (1 = mükemmel)"""
    a0, b0 = a - a.mean(), b - b.mean()
    payda = np.sqrt((a0 ** 2).sum() * (b0 ** 2).sum())
    if payda < EPS:
        return np.inf            # düz (varyanssız) blok: korelasyon tanımsız
    return 1.0 - (a0 * b0).sum() / payda


OLCUTLER = {"SAD": sad, "SSD": ssd, "ZNCC": zncc}


def blok_eslestir_basit(sol, sag, olcut, maks_fark=MAKS_FARK, blok=BLOK):
    """Döngülü blok eşleştirme. `olcut` parametresi fonksiyonun kendisidir."""
    sol, sag = sol.astype(np.float64), sag.astype(np.float64)
    h, w = sol.shape
    r = blok // 2
    fark = np.full((h, w), -1.0, np.float32)
    for y in range(r, h - r):
        for x in range(r + maks_fark - 1, w - r):
            a = sol[y - r:y + r + 1, x - r:x + r + 1]
            maliyetler = [olcut(a, sag[y - r:y + r + 1, x - d - r:x - d + r + 1])
                          for d in range(maks_fark)]
            fark[y, x] = int(np.argmin(maliyetler))
    return fark


# ==========================================================================
# 2) Aynı ölçütlerin hızlı (vektörize) sürümleri: tüm resim için blok toplamları
#    İmza: (sol, kaydirilmis_sag, blok) -> maliyet görüntüsü
# ==========================================================================
def kutu(img, blok):
    """Her pikseldeki blok x blok pencere toplamı (integral image). Dış kenar = nan."""
    h, w = img.shape
    r = blok // 2
    ii = np.zeros((h + 1, w + 1))
    ii[1:, 1:] = img.cumsum(0).cumsum(1)
    t = np.full((h, w), np.nan)
    t[r:h - r, r:w - r] = ii[blok:, blok:] - ii[:-blok, blok:] - ii[blok:, :-blok] + ii[:-blok, :-blok]
    return t


def sad_hizli(L, Rd, blok):
    return kutu(np.abs(L - Rd), blok)


def ssd_hizli(L, Rd, blok):
    return kutu((L - Rd) ** 2, blok)


def zncc_hizli(L, Rd, blok):
    n = blok * blok
    sL, sR = kutu(L, blok), kutu(Rd, blok)
    kov = kutu(L * Rd, blok) - sL * sR / n               # Σ(a-ā)(b-b̄)
    varL = kutu(L * L, blok) - sL * sL / n               # Σ(a-ā)²
    varR = kutu(Rd * Rd, blok) - sR * sR / n             # Σ(b-b̄)²
    payda = np.sqrt(np.clip(varL, 0, None) * np.clip(varR, 0, None))
    with np.errstate(invalid="ignore", divide="ignore"):
        maliyet = 1.0 - kov / payda
    maliyet[payda < EPS * n] = np.nan                    # düz blok -> tanımsız
    return maliyet


OLCUTLER_HIZLI = {"SAD": sad_hizli, "SSD": ssd_hizli, "ZNCC": zncc_hizli}


def blok_eslestir(sol, sag, olcut_hizli, maks_fark=MAKS_FARK, blok=BLOK, lr_tolerans=1):
    """Vektörize blok eşleştirme + sol-sağ tutarlılık kontrolü. Geçersiz = -1."""
    sol, sag = sol.astype(np.float64), sag.astype(np.float64)
    h, w = sol.shape

    def hacim(ref, hedef, yon):
        H = np.full((maks_fark, h, w), np.inf)
        for d in range(maks_fark):
            kay = np.full((h, w), np.nan)
            if yon > 0:
                kay[:, d:] = hedef[:, :w - d]       # sol(x) <-> sag(x-d)
            else:
                kay[:, :w - d] = hedef[:, d:]       # sag(x) <-> sol(x+d)
            m = olcut_hizli(ref, np.nan_to_num(kay), blok)
            # blok, kaydırılan resmin dışına taşıyorsa (NaN içeren piksel sayısı > 0) geçersiz
            tam = kutu((~np.isnan(kay)).astype(np.float64), blok) == blok * blok
            m[~tam] = np.nan
            H[d] = np.where(np.isnan(m), np.inf, m)
        return H

    Hs = hacim(sol, sag, +1)
    fark = Hs.argmin(0)
    gecersiz = ~np.isfinite(Hs.min(0))
    if lr_tolerans is not None:
        fark_r = hacim(sag, sol, -1).argmin(0)
        xs = np.clip(np.arange(w)[None] - fark, 0, w - 1)
        gecersiz |= np.abs(fark - np.take_along_axis(fark_r, xs, 1)) > lr_tolerans
    sonuc = fark.astype(np.float32)
    sonuc[gecersiz] = -1
    sonuc[:, :blok // 2 + maks_fark - 1] = -1   # sol kenar şeridi: tüm d'ler aranamaz
    return sonuc


# ==========================================================================
# Test / değerlendirme
# ==========================================================================
def renklendir(fark, dmin=8, dmax=31):
    o = np.clip((fark - dmin) / (dmax - dmin) * 255, 0, 255).astype(np.uint8)
    r = cv2.applyColorMap(o, cv2.COLORMAP_JET)
    r[fark < 0] = 0
    return r


def etiket(img, yazi):
    img = img.copy()
    cv2.rectangle(img, (0, 0), (img.shape[1], 22), (0, 0, 0), -1)
    cv2.putText(img, yazi, (5, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    return img


def tuz_biber(img, oran, rng):
    """Piksellerin `oran` kadarını rastgele 0 veya 255 yap (aykırı değerler)."""
    out = img.copy()
    m = rng.random(img.shape) < oran
    out[m] = rng.choice([0.0, 255.0], m.sum())
    return out


def main():
    sol_renkli = cv2.imread(SOL_DOSYA)
    sag_renkli = cv2.imread(SAG_DOSYA)
    if sol_renkli is None or sag_renkli is None:
        raise SystemExit("Resimler okunamadı. .ppm dosyaları bu klasörde olmalı.")
    sol = cv2.cvtColor(sol_renkli, cv2.COLOR_BGR2GRAY).astype(np.float64)
    sag = cv2.cvtColor(sag_renkli, cv2.COLOR_BGR2GRAY).astype(np.float64)

    print("=" * 66)
    print("  GORUNTU ISLEME - HAFTA 10: GOREV 3 (SAD / SSD / ZNCC)")
    print("=" * 66)
    print(f"Blok: {BLOK}x{BLOK}, aranan fark: 0..{MAKS_FARK - 1}")

    # --- Döngülü ve vektörize sürümler aynı sonucu veriyor mu? (küçük şerit)
    y0, y1 = 140, 156
    print("\n[Dogrulama] Dongulu (fonksiyon parametreli) vs vektorize, 16 satirlik serit:")
    for ad in OLCUTLER:
        a = blok_eslestir_basit(sol[y0:y1], sag[y0:y1], OLCUTLER[ad])
        b = blok_eslestir(sol[y0:y1], sag[y0:y1], OLCUTLER_HIZLI[ad], lr_tolerans=None)
        m = (a >= 0) & (b >= 0)
        print(f"   {ad:<5}: ayni piksel orani %{100 * (a[m] == b[m]).mean():.2f}")

    # --- Yaklaşık referans: SGBM (orijinal resimler)
    sgbm = cv2.StereoSGBM_create(0, MAKS_FARK, 9, P1=8 * 3 * 81, P2=32 * 3 * 81,
                                 disp12MaxDiff=1, uniquenessRatio=10,
                                 speckleWindowSize=100, speckleRange=2,
                                 mode=cv2.STEREO_SGBM_MODE_SGBM_3WAY)
    ref = sgbm.compute(sol_renkli, sag_renkli).astype(np.float32) / 16
    ref_gecerli = ref > 0

    rng = np.random.default_rng(0)
    senaryolar = {
        "Orijinal": sag,
        "Parlaklik/kontrast (0.8*I+40)": np.clip(0.8 * sag + 40, 0, 255),
        "Gauss gurultusu (sigma=10)": np.clip(sag + rng.normal(0, 10, sag.shape), 0, 255),
        "Tuz-biber gurultusu (%5)": tuz_biber(sag, 0.05, rng),
    }

    sonuclar = {}
    print(f"\n{'Senaryo':<31}{'Yontem':<7}{'Dogru(<1px)':>12}{'Gecersiz':>10}{'Sure':>9}")
    print("-" * 69)
    for s_ad, sag_test in senaryolar.items():
        for ad, fn in OLCUTLER_HIZLI.items():
            t = time.time()
            f = blok_eslestir(sol, sag_test, fn)
            sure = time.time() - t
            m = ref_gecerli & (f >= 0)
            # Doğru oranı: referansın geçerli olduğu TÜM piksellere göre (geçersizler yanlış sayılır)
            dogru = (np.abs(f[m] - ref[m]) < 1).sum() / ref_gecerli.sum()
            sonuclar[(s_ad, ad)] = f
            print(f"{s_ad:<31}{ad:<7}{100 * dogru:>11.1f}%{100 * (f < 0).mean():>9.1f}%{sure:>8.2f}s")
        print("-" * 69)

    # --- Görsel panel: satır = senaryo, sütun = yöntem
    satirlar = []
    for s_ad in senaryolar:
        satirlar.append(np.hstack([etiket(renklendir(sonuclar[(s_ad, ad)]), f"{ad} | {s_ad.split(' (')[0]}")
                                   for ad in OLCUTLER_HIZLI]))
    panel = np.vstack(satirlar)
    cv2.imwrite(os.path.join(KLASOR, "karsilastirma.png"), panel)
    for ad in OLCUTLER_HIZLI:
        cv2.imwrite(os.path.join(KLASOR, f"fark_{ad.lower()}.png"),
                    renklendir(sonuclar[("Orijinal", ad)]))
    print("\nKaydedildi: fark_sad.png, fark_ssd.png, fark_zncc.png, karsilastirma.png")

    if os.environ.get("GOSTERME") != "1":
        cv2.imshow("Satir: senaryo, sutun: SAD / SSD / ZNCC", panel)
        print("Kapatmak icin bir tusa basin...")
        cv2.waitKey(0)
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
