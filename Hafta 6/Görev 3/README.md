# Hafta 6 – Görev 3: Canny + Medyan Filtre + OpenCV HoughCircles

> **Görev:** `cemberler.png` görüntüsünde Canny ile kenarları bulmak, kenar resmini medyan filtreden geçirmek, `cv::HoughCircles` ile çemberleri bulmak ve orijinal resim üzerine farklı bir renkle çizmek.

Çalıştırmak için:

```bash
cd "Görev 3"
cmake -S . -B build && cmake --build build && ./build/gorev3
```

Üretilen dosyalar: `kenar_canny.png`, `kenar_medyan.png`, `cemberler_sonuc.png`, `karsilastirma.png`.

---

## 1. Yöntem

1. **Canny:** `GaussianBlur(5×5, 1.5)` + `Canny(50, 150)`.
2. **Medyan:** Görev 1'deki gibi 1 piksellik kenarlar 3×3 medyandan sağ çıkamadığı için önce `dilate`, sonra `medianBlur(3)`.
3. **`cv::HoughCircles(..., HOUGH_GRADIENT, ...)`:** Kenar noktaları gradyan yönü boyunca merkeze oy verir.

| Parametre | Değer | Anlamı |
|---|---|---|
| `dp` | 1 | Oylama matrisi resimle aynı çözünürlükte |
| `minDist` | 40 | İki merkez arası en az uzaklık |
| `param1` | 100 | İçerideki Canny'nin üst eşiği |
| `param2` | 30 | Merkez oy eşiği (küçülürse daha çok çember) |
| `minRadius`, `maxRadius` | 20, 100 | Yarıçap aralığı |

Çemberler **yeşil**, merkezler **kırmızı** çizilir.

---

## 2. Sonuçlar

```
Canny kenar pikseli    : 1581
Medyan sonrasi kenar   : 5050
  merkez = (152, 292), yaricap = 75
  merkez = (320, 300), yaricap = 37
  merkez = (282, 122), yaricap = 45
  merkez = (102, 98), yaricap = 60
Toplam 4 cember
```

![Kenar | Sonuç](karsilastirma.png)

| Canny | Kalınlaştırma + medyan |
|---|---|
| ![Canny](kenar_canny.png) | ![Medyan](kenar_medyan.png) |

![Çemberler](cemberler_sonuc.png)

---

## 3. Yorum

* Dört çemberin hepsi bulundu, sahte çember yok.
* Test görüntüsünü üreten `goruntuler/uret.cpp`'deki gerçek değerlerle (merkezler (100,100), (280,120), (150,290), (320,300); yarıçaplar 60, 45, 75, 35) karşılaştırınca merkezler 2–4 piksel, en küçük çemberin yarıçapı 2 piksel sapıyor.
* Sapmanın bir nedeni kalınlaştırılmış (3 piksel) kenar: çemberin sınırı biraz belirsizleşiyor. Görev 4'teki kendi kodumuz ince Canny kenarlarıyla daha kesin sonuç veriyor.
