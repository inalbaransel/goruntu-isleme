"""
Hafta 4 - Ödev 1: Canny kenar bulma algoritmasının sıfırdan yazılması

Her adım ayrı bir fonksiyon olarak yazıldı ve OpenCV'nin hazır filtre / Canny
fonksiyonları KULLANILMADI (yalnızca NumPy). OpenCV sadece resim okuma/yazma
ve en sonda kendi sonucumuzu cv2.Canny ile kıyaslamak için kullanılıyor.

  1) gurultu_bastir()           -> 5x5 Gauss filtresi
  2) sobel_gradyan()            -> Sobel ile Gx, Gy, büyüklük ve yön
  3) non_maximum_suppression()  -> kenarı tek piksel kalınlığa inceltme
  4) hysteresis_esikleme()      -> çift eşik + bağlantı takibi
"""
import os
import sys
import time
import cv2
import numpy as np

KLASOR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(KLASOR))
from ortak import gri_oku, sentetik_uret, dogruluk, panel, goster  # noqa: E402

ALT_ESIK = 50
UST_ESIK = 100


# ----------------------------------------------------------------------
# Yardımcı: 2B konvolüsyon (NumPy ile, OpenCV filter2D yerine)
# ----------------------------------------------------------------------
def konvolusyon(img, kernel):
    """Kenarları tekrarlayarak (replicate) doldurup kernel'i kaydıra kaydıra uygular.

    Klasik 4 döngü yerine kernel'in her elemanı için görüntünün kaydırılmış bir
    kopyası ağırlıkla toplanır. Sonuç birebir aynıdır, yalnızca çok daha hızlıdır.
    (Burada korelasyon yapılır; Gauss ve Sobel için konvolüsyonla aynı sonucu
    vermesi için Sobel kernel'leri zaten korelasyon yönüne göre yazıldı.)
    """
    kh, kw = kernel.shape
    ph, pw = kh // 2, kw // 2
    dolgulu = np.pad(img.astype(np.float64), ((ph, ph), (pw, pw)), mode="edge")
    h, w = img.shape
    cikti = np.zeros((h, w), np.float64)
    for i in range(kh):
        for j in range(kw):
            if kernel[i, j] != 0:
                cikti += kernel[i, j] * dolgulu[i:i + h, j:j + w]
    return cikti


# ----------------------------------------------------------------------
# 1) Gürültü bastırma: 5x5 Gauss
# ----------------------------------------------------------------------
def gauss_kernel(boyut=5, sigma=1.4):
    """G(x, y) = exp(-(x^2 + y^2) / (2 sigma^2)), toplamı 1 olacak şekilde normalize."""
    r = boyut // 2
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    k = np.exp(-(x ** 2 + y ** 2) / (2 * sigma ** 2))
    return k / k.sum()


def gurultu_bastir(img, boyut=5, sigma=1.4):
    return konvolusyon(img, gauss_kernel(boyut, sigma))


# ----------------------------------------------------------------------
# 2) Sobel ile gradyan
# ----------------------------------------------------------------------
SOBEL_X = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], np.float64)
SOBEL_Y = np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]], np.float64)


def sobel_gradyan(img):
    """Döndürür: büyüklük |G| = sqrt(Gx^2 + Gy^2) ve yön theta (derece, 0-180)."""
    gx = konvolusyon(img, SOBEL_X)
    gy = konvolusyon(img, SOBEL_Y)
    buyukluk = np.hypot(gx, gy)
    yon = np.degrees(np.arctan2(gy, gx)) % 180      # 45 ile 225 aynı doğrultu
    return buyukluk, yon, gx, gy


# ----------------------------------------------------------------------
# 3) Non-maximum suppression
# ----------------------------------------------------------------------
def non_maximum_suppression(buyukluk, yon):
    """Her piksel, gradyan doğrultusundaki iki komşusundan büyük değilse sıfırlanır.

    Gradyan yönü 4 doğrultuya yuvarlanır:
        0   -> sol / sağ komşu           (dikey kenar)
        45  -> sağ-alt / sol-üst komşu
        90  -> üst / alt komşu           (yatay kenar)
        135 -> sol-alt / sağ-üst komşu
    (Görüntüde y ekseni aşağı doğru arttığı için 45° doğrultusu (+x, +y) yönüdür,
    yani sağ-ALT ve sol-ÜST komşular; arctan2(gy, gx) de aynı eksenle hesaplandı.)
    """
    h, w = buyukluk.shape
    m = np.pad(buyukluk, 1, mode="constant")    # kenarlarda dışarı taşmamak için
    cikti = np.zeros_like(buyukluk)

    # Yönü en yakın 0 / 45 / 90 / 135 dereceye yuvarla
    nicem = (np.round(yon / 45) % 4).astype(int)
    # Her doğrultu için (dy, dx) komşu kayması
    kaymalar = {0: (0, 1), 1: (1, 1), 2: (1, 0), 3: (1, -1)}

    merkez = m[1:h + 1, 1:w + 1]
    for d, (dy, dx) in kaymalar.items():
        komsu1 = m[1 + dy:h + 1 + dy, 1 + dx:w + 1 + dx]
        komsu2 = m[1 - dy:h + 1 - dy, 1 - dx:w + 1 - dx]
        secim = (nicem == d) & (merkez >= komsu1) & (merkez >= komsu2)
        cikti[secim] = merkez[secim]
    return cikti


# ----------------------------------------------------------------------
# 4) Hysteresis thresholding
# ----------------------------------------------------------------------
def hysteresis_esikleme(nms, alt, ust):
    """Çift eşik + bağlantı takibi.

      * nms >= ust          -> GÜÇLÜ kenar (kesin kenar)
      * alt <= nms < ust    -> ZAYIF kenar (ancak güçlü bir kenara bağlıysa kenar)
      * nms < alt           -> atılır
    Güçlü piksellerden başlayıp 8-komşulukla zayıf piksellere yayılan bir
    derinlik öncelikli arama (yığın / stack) yapılır.
    """
    h, w = nms.shape
    guclu = nms >= ust
    zayif = (nms >= alt) & ~guclu
    kenar = np.zeros((h, w), bool)

    yigin = list(zip(*np.nonzero(guclu)))
    for y, x in yigin:
        kenar[y, x] = True
    while yigin:
        y, x = yigin.pop()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                ny, nx = y + dy, x + dx
                if 0 <= ny < h and 0 <= nx < w and zayif[ny, nx] and not kenar[ny, nx]:
                    kenar[ny, nx] = True
                    yigin.append((ny, nx))
    return (kenar * 255).astype(np.uint8), guclu, zayif


# ----------------------------------------------------------------------
# Hepsi bir arada
# ----------------------------------------------------------------------
def canny(img, alt=ALT_ESIK, ust=UST_ESIK, adimlar=False):
    yumusak = gurultu_bastir(img)
    buyukluk, yon, gx, gy = sobel_gradyan(yumusak)
    ince = non_maximum_suppression(buyukluk, yon)
    kenar, guclu, zayif = hysteresis_esikleme(ince, alt, ust)
    if adimlar:
        return kenar, dict(yumusak=yumusak, buyukluk=buyukluk, yon=yon, nms=ince, guclu=guclu, zayif=zayif)
    return kenar


def u8(x):
    x = np.abs(x)
    return (x / max(x.max(), 1e-9) * 255).astype(np.uint8)


def opencv_canny(img, alt, ust):
    """Aynı ön işlemle OpenCV: aynı 5x5 Gauss + L2 gradyan normu (bizimki gibi)."""
    yumusak = np.clip(np.rint(gurultu_bastir(img)), 0, 255).astype(np.uint8)
    return cv2.Canny(yumusak, alt, ust, L2gradient=True)


def main():
    print("=" * 66)
    print("   HAFTA 4 - ODEV: Sifirdan Canny")
    print("=" * 66)
    gri = gri_oku()

    t = time.perf_counter()
    kenar, a = canny(gri, adimlar=True)
    sure_kendi = (time.perf_counter() - t) * 1000

    # Adım adım süre
    t0 = time.perf_counter(); y = gurultu_bastir(gri)
    t1 = time.perf_counter(); b, yon, _, _ = sobel_gradyan(y)
    t2 = time.perf_counter(); n = non_maximum_suppression(b, yon)
    t3 = time.perf_counter(); hysteresis_esikleme(n, ALT_ESIK, UST_ESIK)
    t4 = time.perf_counter()

    t = time.perf_counter()
    for _ in range(50):
        ocv = opencv_canny(gri, ALT_ESIK, UST_ESIK)
    sure_ocv = (time.perf_counter() - t) / 50 * 1000
    t = time.perf_counter()
    for _ in range(50):
        cv2.Canny(gri, ALT_ESIK, UST_ESIK, L2gradient=True)
    sure_ocv_salt = (time.perf_counter() - t) / 50 * 1000

    print(f"Esikler: alt={ALT_ESIK}, ust={UST_ESIK}   Gauss 5x5 sigma=1.4\n")
    print("Adim sureleri (kendi kodumuz):")
    print(f"  1) Gurultu bastirma (Gauss 5x5) : {1000*(t1-t0):7.2f} ms")
    print(f"  2) Sobel gradyan               : {1000*(t2-t1):7.2f} ms")
    print(f"  3) Non-maximum suppression     : {1000*(t3-t2):7.2f} ms")
    print(f"  4) Hysteresis                  : {1000*(t4-t3):7.2f} ms")
    print(f"  Toplam                         : {sure_kendi:7.2f} ms")
    print(f"cv2.Canny (yalniz Canny)         : {sure_ocv_salt:7.2f} ms")
    print(f"cv2.Canny (bizim Gauss dahil)    : {sure_ocv:7.2f} ms")

    print("\nPiksel sayilari:")
    print(f"  |G| > alt esik (NMS once): {(a['buyukluk'] > ALT_ESIK).sum():6d}")
    print(f"  NMS sonrasi > 0         : {(a['nms'] > 0).sum():6d}")
    print(f"  Guclu / zayif aday      : {a['guclu'].sum():6d} / {a['zayif'].sum():6d}")
    print(f"  Son kenar pikseli       : {(kenar > 0).sum():6d}")
    print(f"  cv2.Canny kenar pikseli : {(ocv > 0).sum():6d}")

    birebir = np.mean((kenar > 0) == (ocv > 0))
    p, r, f = dogruluk(kenar, ocv, tolerans=1)
    print(f"\nKendi Canny vs cv2.Canny: piksel uyumu %{100*birebir:.2f},  F1(1px) = {f:.3f}")

    print("\nSentetik goruntude dogruluk (tolerans 2 px):")
    for s in (5, 15, 30):
        img, gt = sentetik_uret(gurultu_sigma=s)
        alt, ust = {5: (25, 50), 15: (40, 80), 30: (60, 120)}[s]   # gürültü arttıkça eşik artar
        pk, rk, fk = dogruluk(canny(img, alt, ust), gt)
        po, ro, fo = dogruluk(opencv_canny(img, alt, ust), gt)
        print(f"  s={s:2d} esik=({alt},{ust})  kendi F1={fk:.3f} (P={pk:.3f} R={rk:.3f})"
              f"   cv2 F1={fo:.3f} (P={po:.3f} R={ro:.3f})")

    # ---- Görseller ----
    yon_renk = np.zeros((*gri.shape, 3), np.uint8)
    yon_renk[..., 0] = (a["yon"]).astype(np.uint8)
    yon_renk[..., 1] = 255
    yon_renk[..., 2] = u8(a["buyukluk"])
    yon_renk = cv2.cvtColor(yon_renk, cv2.COLOR_HSV2BGR)
    gz = np.zeros((*gri.shape, 3), np.uint8)
    gz[a["zayif"] & (a["nms"] > 0)] = (0, 140, 255)     # zayıf: turuncu
    gz[a["guclu"]] = (255, 255, 255)                     # güçlü: beyaz
    p1 = panel([
        [(gri, "Orijinal"), (np.clip(a["yumusak"], 0, 255).astype(np.uint8), "1) Gauss 5x5"),
         (u8(a["buyukluk"]), "2) Sobel |G|")],
        [(yon_renk, "2) Gradyan yonu (renk)"), (u8(a["nms"]), "3) Non-max suppression"),
         (gz, "4) Guclu(beyaz) / zayif(turuncu)")],
    ])
    fark = np.zeros((*gri.shape, 3), np.uint8)
    fark[(kenar > 0) & (ocv > 0)] = (255, 255, 255)
    fark[(kenar > 0) & (ocv == 0)] = (0, 0, 255)         # yalnız bizde: kırmızı
    fark[(kenar == 0) & (ocv > 0)] = (255, 160, 0)       # yalnız OpenCV'de: mavi
    p2 = panel([[(kenar, "Kendi Canny"), (ocv, "cv2.Canny"), (fark, "Ortak / sadece biz / sadece cv2")]])
    cv2.imwrite(os.path.join(KLASOR, "adimlar.png"), p1)
    cv2.imwrite(os.path.join(KLASOR, "kendi_vs_opencv.png"), p2)
    cv2.imwrite(os.path.join(KLASOR, "kendi_canny.png"), kenar)
    print("\nKaydedildi: adimlar.png, kendi_vs_opencv.png, kendi_canny.png")
    goster({"Odev - Adimlar": p1, "Odev - Kendi vs OpenCV": p2})


if __name__ == "__main__":
    main()
