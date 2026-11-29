"""
Hafta 4 - Ortak yardımcı fonksiyonlar

Bütün görevlerde tekrar eden işler burada toplandı:
  * görüntüyü gri okuma
  * Gauss ile yumuşatma
  * kernel'leri (Prewitt, Sobel, Laplacian, LoG) tanımlama
  * gradyan büyüklüğünü 0-255'e ölçekleme
  * sıfır geçişi (zero-crossing) bulma  -> Laplacian / LoG için
  * sentetik test görüntüsü ve "doğru kenar" haritası (ground truth)
  * doğruluk ölçüsü (precision / recall / F1)
  * etiketli karşılaştırma paneli
"""
import os
import cv2
import numpy as np

HAFTA4 = os.path.dirname(os.path.abspath(__file__))
GORUNTU_KLASORU = os.path.join(HAFTA4, "goruntuler")
KAYNAK = os.path.join(GORUNTU_KLASORU, "kaynak.jpg")
SENTETIK = os.path.join(GORUNTU_KLASORU, "sentetik.png")
SENTETIK_GT = os.path.join(GORUNTU_KLASORU, "sentetik_kenar.png")

# Tüm görevlerde aynı "hafif" Gauss yumuşatma kullanılır
GAUSS_BOYUT = (5, 5)
GAUSS_SIGMA = 1.0

# ------------------------------------------------------------------
# Kernel'ler
# ------------------------------------------------------------------
# Görev 1: [[-1 0 1], [-1 0 1], [-1 0 1]] -> x yönünde türev -> DİKEY kenarları bulur
PREWITT_X = np.array([[-1, 0, 1],
                      [-1, 0, 1],
                      [-1, 0, 1]], dtype=np.float32)
# Görev 2: [[-1 -1 -1], [0 0 0], [1 1 1]] -> y yönünde türev -> YATAY kenarları bulur
PREWITT_Y = np.array([[-1, -1, -1],
                      [0, 0, 0],
                      [1, 1, 1]], dtype=np.float32)
# Sobel: Prewitt ile aynı fikir, ama orta satır/sütun 2 ile ağırlıklı
SOBEL_X = np.array([[-1, 0, 1],
                    [-2, 0, 2],
                    [-1, 0, 1]], dtype=np.float32)
SOBEL_Y = np.array([[-1, -2, -1],
                    [0, 0, 0],
                    [1, 2, 1]], dtype=np.float32)
# 3x3 Laplacian (4-komşuluk). 8-komşuluk hali de Görev 5'te ayrıca denenir.
LAPLACIAN_4 = np.array([[0, 1, 0],
                        [1, -4, 1],
                        [0, 1, 0]], dtype=np.float32)
LAPLACIAN_8 = np.array([[1, 1, 1],
                        [1, -8, 1],
                        [1, 1, 1]], dtype=np.float32)


def log_kernel(boyut=7, sigma=1.0):
    """Laplacian of Gaussian kernel'ini formülden üretir.

    LoG(x, y) = -1/(pi*s^4) * (1 - (x^2+y^2)/(2 s^2)) * exp(-(x^2+y^2)/(2 s^2))

    Ayrık kernel'de toplam tam 0 olmayabilir; düz (sabit) bir bölgede cevabın
    0 çıkması için ortalama çıkarılarak toplam sıfıra çekilir.
    """
    r = boyut // 2
    y, x = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float64)
    k = (x ** 2 + y ** 2) / (2 * sigma ** 2)
    log = -1.0 / (np.pi * sigma ** 4) * (1 - k) * np.exp(-k)
    log -= log.mean()
    return log.astype(np.float32)


# ------------------------------------------------------------------
# Temel işlemler
# ------------------------------------------------------------------
def gri_oku(yol=KAYNAK):
    img = cv2.imread(yol, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise SystemExit(f"Görüntü okunamadı: {yol}")
    return img


def gauss(img):
    """Kenar bulmadan önce gürültüyü azaltmak için hafif Gauss (5x5, sigma=1)."""
    return cv2.GaussianBlur(img, GAUSS_BOYUT, GAUSS_SIGMA)


def uygula(img, kernel):
    """Kernel'i görüntüye uygular. Negatif değerler kaybolmasın diye float32 çıktı."""
    return cv2.filter2D(img.astype(np.float32), cv2.CV_32F, kernel,
                        borderType=cv2.BORDER_REPLICATE)


def olcekle(x):
    """Mutlak değeri alıp 0-255 (uint8) aralığına ölçekler (gösterim için)."""
    x = np.abs(x)
    m = x.max()
    if m == 0:
        return np.zeros(x.shape, np.uint8)
    return (x / m * 255).astype(np.uint8)


def gradyan_buyuklugu(gx, gy):
    return np.sqrt(gx ** 2 + gy ** 2)


def sifir_gecisi(lap, esik_orani=0.05):
    """Laplacian / LoG çıktısında işaret değişen yerleri (zero-crossing) kenar sayar.

    Bir piksel, sağ veya alt komşusuyla işareti farklıysa VE aradaki fark
    yeterince büyükse (gürültüden gelen küçük salınımları elemek için) kenardır.
    esik_orani: max |fark|'a göre oransal eşik.
    """
    kenar = np.zeros(lap.shape, np.uint8)
    # yatay komşu
    a, b = lap[:, :-1], lap[:, 1:]
    fark_x = np.abs(a - b) * (np.sign(a) != np.sign(b))
    # dikey komşu
    a, b = lap[:-1, :], lap[1:, :]
    fark_y = np.abs(a - b) * (np.sign(a) != np.sign(b))
    esik = esik_orani * max(fark_x.max(), fark_y.max(), 1e-9)
    kenar[:, :-1][fark_x > esik] = 255
    kenar[:-1, :][fark_y > esik] = 255
    return kenar


# ------------------------------------------------------------------
# Sentetik görüntü + doğruluk
# ------------------------------------------------------------------
def sentetik_uret(gurultu_sigma=12, tohum=0):
    """Kenarları kesin bilinen bir test görüntüsü üretir.

    Döndürür: (gürültülü gri görüntü, ground-truth kenar haritası 0/255)
    """
    h = w = 512
    etiket = np.zeros((h, w), np.uint8)              # her bölgeye bir numara
    cv2.rectangle(etiket, (60, 60), (230, 260), 1, -1)
    cv2.circle(etiket, (370, 150), 90, 2, -1)
    ucgen = np.array([[120, 470], [250, 300], [330, 470]], np.int32)
    cv2.fillPoly(etiket, [ucgen], 3)
    elips_maske = np.zeros_like(etiket)
    cv2.ellipse(elips_maske, (410, 390), (70, 40), 30, 0, 360, 1, -1)
    etiket[elips_maske == 1] = 4
    cv2.rectangle(etiket, (280, 240), (330, 290), 5, -1)   # küçük, düşük kontrastlı kare

    parlaklik = np.array([90, 170, 210, 40, 140, 115], np.float32)
    temiz = parlaklik[etiket]
    rng = np.random.default_rng(tohum)
    gurultulu = np.clip(temiz + rng.normal(0, gurultu_sigma, temiz.shape), 0, 255).astype(np.uint8)

    # Ground truth: komşusuyla farklı bölgede olan pikseller kenardır
    gt = np.zeros((h, w), np.uint8)
    gt[:, :-1][etiket[:, :-1] != etiket[:, 1:]] = 255
    gt[:-1, :][etiket[:-1, :] != etiket[1:, :]] = 255
    return gurultulu, gt


def sentetik_oku():
    """Sentetik görüntü diskte yoksa üretip kaydeder, sonra okur."""
    if not (os.path.exists(SENTETIK) and os.path.exists(SENTETIK_GT)):
        img, gt = sentetik_uret()
        cv2.imwrite(SENTETIK, img)
        cv2.imwrite(SENTETIK_GT, gt)
    return gri_oku(SENTETIK), gri_oku(SENTETIK_GT)


def dogruluk(tahmin, gt, tolerans=2):
    """Kenar haritası için precision / recall / F1.

    Kenarın bir piksel sağa-sola kayması hata sayılmasın diye 'tolerans'
    piksellik bir pay bırakılır (iki harita da genişletilerek karşılaştırılır).
    """
    t = tahmin > 0
    g = gt > 0
    k = cv2.getStructuringElement(cv2.MORPH_RECT, (2 * tolerans + 1, 2 * tolerans + 1))
    g_gen = cv2.dilate(g.astype(np.uint8), k) > 0
    t_gen = cv2.dilate(t.astype(np.uint8), k) > 0
    precision = (t & g_gen).sum() / max(t.sum(), 1)
    recall = (g & t_gen).sum() / max(g.sum(), 1)
    f1 = 2 * precision * recall / max(precision + recall, 1e-9)
    return precision, recall, f1


def en_iyi_esik(buyukluk, gt):
    """Gradyan büyüklüğü için F1'i en yüksek yapan eşiği tarar (adil kıyas için).

    Her yönteme kendi en iyi eşiği verilir; böylece kıyas eşik seçimine değil
    yöntemin kendisine bağlı olur.
    """
    b = olcekle(buyukluk)
    en_iyi = (0, 0, 0, 0)  # (f1, esik, p, r)
    for esik in range(1, 250):
        p, r, f = dogruluk(b > esik, gt)
        if f > en_iyi[0]:
            en_iyi = (f, esik, p, r)
    f, esik, p, r = en_iyi
    return esik, p, r, f


# ------------------------------------------------------------------
# Görselleştirme
# ------------------------------------------------------------------
def etiketle(img, yazi):
    img = img if img.ndim == 3 else cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    img = img.copy()
    cv2.rectangle(img, (0, 0), (img.shape[1], 24), (0, 0, 0), -1)
    cv2.putText(img, yazi, (6, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (255, 255, 255), 1, cv2.LINE_AA)
    return img


def panel(satirlar, olcek=0.6):
    """satirlar: [[(img, yazi), (img, yazi), ...], ...]  -> tek büyük resim.
    Dosya boyutu büyümesin diye her kare 'olcek' ile küçültülür."""
    def hazirla(i, y):
        i = cv2.resize(i, None, fx=olcek, fy=olcek, interpolation=cv2.INTER_AREA)
        return etiketle(i, y)
    return np.vstack([np.hstack([hazirla(i, y) for i, y in satir]) for satir in satirlar])


def goster(pencereler):
    """GOSTERME=1 ortam değişkeni verilmemişse pencereleri açar."""
    if os.environ.get("GOSTERME") == "1":
        return
    for ad, img in pencereler.items():
        cv2.imshow(ad, img)
    print("Kapatmak icin bir tusa basin...")
    cv2.waitKey(0)
    cv2.destroyAllWindows()
