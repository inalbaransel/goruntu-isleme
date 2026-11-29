"""
Hafta 10 - Görev 4 ve Ödev için ortak yardımcılar.

Doğruluk ölçümü: Tsukuba veri setindeki gerçek fark haritası (truedisp.row3.col3.pgm)
  * 3. kameranın (col3 = SAĞ resim) bakış açısına göredir,
  * komşu iki kamera arası fark x 16 olarak kaydedilmiştir.
Biz col1 ile col3'ü (2 kamera adımı) kullandığımız için gerçek fark = değer / 16 * 2.

Bu yüzden değerlendirme için fark haritası SAĞ resim referans alınarak hesaplanır.
Bunu, herhangi bir "sol referanslı" algoritmayı değiştirmeden yapmak için
iki resim yatayda aynalanıp yer değiştirilir (sag_referans fonksiyonu).
"""
import os
import cv2
import numpy as np

MAKS_FARK = 32
KENAR = 18          # Middlebury değerlendirmesinde kenardaki 18 piksel sayılmaz
HATA_ESIGI = 2.0    # |d - gerçek| > 2 px  -> kötü piksel (komşu kamera ölçeğinde 1 px)


def oku(klasor):
    sol = cv2.imread(os.path.join(klasor, "scene1.row3.col1.ppm"), cv2.IMREAD_GRAYSCALE)
    sag = cv2.imread(os.path.join(klasor, "scene1.row3.col3.ppm"), cv2.IMREAD_GRAYSCALE)
    gt = cv2.imread(os.path.join(klasor, "truedisp.row3.col3.pgm"), cv2.IMREAD_GRAYSCALE)
    if sol is None or sag is None or gt is None:
        raise SystemExit("scene1.row3.col1.ppm, scene1.row3.col3.ppm ve truedisp.row3.col3.pgm bu klasörde olmalı")
    return sol, sag, gt.astype(np.float32) / 16.0 * 2.0


def sag_referans(fonk, sol, sag, **kw):
    """Sol referanslı bir eşleştiriciyi sağ referanslı çalıştırır.
    Aynalanmış sağ resim yeni 'sol', aynalanmış sol resim yeni 'sağ' olur."""
    d = fonk(np.ascontiguousarray(sag[:, ::-1]), np.ascontiguousarray(sol[:, ::-1]), **kw)
    return np.ascontiguousarray(d[:, ::-1])


def degerlendir(fark, gt, maske=None):
    """Döndürür: (kötü piksel oranı %, ortalama mutlak hata, kapsama %).
    Kötü oran ve hata yalnızca algoritmanın geçerli (>=0) dediği piksellerde ölçülür;
    kapsama = değerlendirilen bölgede geçerli fark bulunan piksel oranı."""
    h, w = gt.shape
    bolge = gt > 0
    bolge[:KENAR] = bolge[-KENAR:] = False
    bolge[:, :KENAR] = bolge[:, -KENAR:] = False
    if maske is not None:
        bolge &= maske
    gecerli = bolge & (fark >= 0)
    hata = np.abs(fark[gecerli] - gt[gecerli])
    kotu = 100.0 * np.mean(hata > HATA_ESIGI) if hata.size else float("nan")
    return kotu, float(hata.mean()) if hata.size else float("nan"), 100.0 * gecerli.sum() / max(bolge.sum(), 1)


def renklendir(fark, dmax=MAKS_FARK - 1):
    olcek = np.clip(fark / dmax * 255, 0, 255).astype(np.uint8)
    renkli = cv2.applyColorMap(olcek, cv2.COLORMAP_JET)
    renkli[fark < 0] = 0
    return renkli


def etiket(img, yazi):
    img = img if img.ndim == 3 else cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    img = img.copy()
    cv2.rectangle(img, (0, 0), (img.shape[1], 22), (0, 0, 0), -1)
    cv2.putText(img, yazi, (5, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
    return img


def opencv_sgbm(sol, sag):
    blok = 9
    s = cv2.StereoSGBM_create(0, MAKS_FARK, blok, P1=8 * blok ** 2, P2=32 * blok ** 2, disp12MaxDiff=1,
                              uniquenessRatio=10, speckleWindowSize=100, speckleRange=2,
                              mode=cv2.STEREO_SGBM_MODE_SGBM_3WAY)
    d = s.compute(sol, sag).astype(np.float32) / 16.0
    d[d < 0] = -1
    return d


def opencv_bm(sol, sag):
    d = cv2.StereoBM_create(MAKS_FARK, 15).compute(sol, sag).astype(np.float32) / 16.0
    d[d < 0] = -1
    return d
