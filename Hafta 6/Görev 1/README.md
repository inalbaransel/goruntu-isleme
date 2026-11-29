# Hafta 6 – Görev 1: Canny + Medyan Filtre + OpenCV Hough ile Doğru Bulma

> **Görev:** `cizgiler.png` görüntüsünde Canny ile kenarları bulmak, kenar resmini medyan filtreden geçirerek gürültüyü temizlemek, OpenCV'nin iki Hough fonksiyonuyla (`cv::HoughLines` ve `cv::HoughLinesP`) doğruları bulmak ve sonuçları orijinal resim üzerine farklı renklerle çizmek.

Çalıştırmak için (program `../goruntuler/cizgiler.png` dosyasını okuduğu için görev klasöründen çalıştırılmalı):

```bash
cd "Görev 1"
cmake -S . -B build && cmake --build build && ./build/gorev1
```

Üretilen dosyalar: `kenar_canny.png`, `kenar_medyan.png`, `houghlines.png`, `houghlinesp.png`, `karsilastirma.png`.

---

## 1. Yöntem

1. **Canny:** Önce `GaussianBlur(5×5, σ = 1.5)`, sonra `Canny(50, 150)`.
2. **Medyan filtre:** Canny kenarları 1 piksel kalınlığındadır. 3×3 pencerede 9 pikselin sadece ~3'ü kenar olduğundan medyan 0 çıkar ve kenarlar silinir. Bu yüzden önce `dilate` (3×3) ile kenarlar kalınlaştırılır, sonra `medianBlur(3)` uygulanır. Böylece çizgiler korunur, tek başına duran gürültü noktaları silinir.
3. **Hough:**

| Fonksiyon | Parametreler | Çıktı |
|---|---|---|
| `cv::HoughLines` | ρ = 1 piksel, θ = 1°, eşik = 120 oy | Sonsuz doğru (ρ, θ) – **kırmızı** |
| `cv::HoughLinesP` | ρ = 1, θ = 1°, eşik = 60, en kısa uzunluk = 50, en büyük boşluk = 10 | Doğru parçası (x1, y1, x2, y2) – **yeşil** |

Kalın kenar aynı doğru için birbirine çok yakın birçok (ρ, θ) verdiğinden, `HoughLines` sonuçlarında daha önce seçilmiş bir doğruya **ρ farkı < 10 piksel ve açı farkı < 5°** olanlar elenir.

---

## 2. Sonuçlar

Program çıktısı:

```
Canny kenar pikseli          : 2622
Direkt medyan sonrasi        : 328  (kenarlarin cogu silindi)
Kalinlastirma + medyan sonrasi: 9465
HoughLines  : 44 dogru bulundu, yakinlar elenince 16 kaldi
HoughLinesP : 49 dogru parcasi bulundu
```

![Kenar | HoughLines | HoughLinesP](karsilastirma.png)

| Canny | Kalınlaştırma + medyan |
|---|---|
| ![Canny](kenar_canny.png) | ![Medyan](kenar_medyan.png) |

![HoughLines](houghlines.png)
![HoughLinesP](houghlinesp.png)

---

## 3. Yorum

* **Direkt medyan** 2622 kenar pikselini 328'e düşürüyor; kalınlaştırma yapılmazsa kenarların çoğu kaybolur.
* **`HoughLines`** evin gövdesini, çatısını, eğik çubuğu ve zemini buluyor ama doğrular resmin bir ucundan diğerine uzanır; nerede başlayıp bittiği bilinmez. Kalın çubukta eleme sonrasında bile birbirine yakın birkaç kırmızı doğru kalıyor.
* **`HoughLinesP`** gerçek şekli çok daha iyi izliyor: ev, kapı kenarları, çubuk ve zemin yeşil parçalar olarak tam yerinde. 49 parçanın çoğu aynı kenarın üst üste binen parçalarıdır.
* Şekil çizmek için `HoughLinesP`, yalnızca doğru yönü/konumu gerekiyorsa `HoughLines` uygundur.
