# Hafta 6 – Görev 4: Kendi Kodumuzla Hough Çember Dönüşümü

> **Görev:** Hazır Hough fonksiyonu kullanmadan, `cemberler.png` görüntüsünde 3 boyutlu (a, b, r) oylama matrisiyle çember bulmak: sin/cos tablosunu baştan hesaplamak, kenar pikselleriyle oylamak, eşiği geçen tepeleri çember olarak çizmek.

Çalıştırmak için:

```bash
cd "Görev 4"
cmake -S . -B build && cmake --build build && ./build/gorev4
```

Üretilen dosyalar: `kenar.png`, `cemberler_sonuc.png`, `oylama_kesitleri.png`.

---

## 1. Yöntem

Merkezi (a, b), yarıçapı r olan çemberin noktası: $x = a + r\cos\alpha,\; y = b + r\sin\alpha$. Tersinden her kenar pikseli (x, y) merkez için

$$a = x - r\cos\alpha, \qquad b = y - r\sin\alpha \qquad (\alpha = 0 \ldots 359^\circ)$$

noktalarına oy verir; yani her r için kendi etrafında bir çember çizer. Gerçek çemberin bütün pikselleri aynı (a, b, r) hücresinde buluşur.

* **Kenarlar:** `GaussianBlur(5×5, 1.5)` + `Canny(50, 150)`.
* **sin/cos tablosu:** 360 açı için baştan hesaplanır.
* **Oylama matrisi:** `oy[r][b][a]`, r = 20…100 → 81 × 400 × 400. Küçük r'de art arda açılar aynı hücreye düştüğünden bir piksel bir hücreye aynı r için yalnızca 1 oy verir.
* **Puan = oy / (2πr):** Büyük çember doğal olarak daha çok oy alır; çevreye bölünce "çevrenin ne kadarı kenar" oranı elde edilir.
* **Tepe:** Puanı `ESIK = 0.5` (çevrenin en az %50'si) üstünde ve 3B ±`KOMSU = 10` komşuluğunun en büyüğü olan hücreler.

---

## 2. Sonuçlar

```
Oylama matrisi: 81 (r) x 400 (b) x 400 (a)
Kenar piksel sayisi: 1581
  merkez = (320, 300), yaricap = 35, oy = 219, puan = 0.995855
  merkez = (280, 120), yaricap = 45, oy = 271, puan = 0.958466
  merkez = (100, 100), yaricap = 60, oy = 313, puan = 0.830258
  merkez = (150, 290), yaricap = 75, oy = 320, puan = 0.679061
Toplam 4 cember
```

![Bulunan çemberler](cemberler_sonuc.png)

![Oylama matrisi kesitleri](oylama_kesitleri.png)

![Kenarlar](kenar.png)

---

## 3. Yorum

* Dört çember de `goruntuler/uret.cpp`'deki gerçek merkez ve yarıçaplarla **birebir** bulundu (Görev 3'teki `HoughCircles` 2–4 piksel sapıyordu).
* Kesitlerde her kenar pikselinin oyu bir halka oluşturuyor. Doğru yarıçapta halkalar tek noktada kesişip parlak bir tepe veriyor; yanlış yarıçapta ise ortası boş bir halka kalıyor (ör. r = 35 kesitinde yalnızca küçük çemberin merkezi nokta, diğerleri delik).
* Büyük çemberlerin puanı daha düşük: çevre uzadıkça gürültü ve piksel yuvarlama nedeniyle bazı noktalar tam hücreye düşmüyor.
* Bedeli hız ve bellek: her kenar pikseli için 81 × 360 işlem ve 13 milyon hücrelik matris.
