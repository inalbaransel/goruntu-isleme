# Hafta 10 – Ödev: Seyrek (Sparse) Stereo – Kenar Tabanlı Eşleştirme

> **Ödev:** Görüntüdeki kenarları bulup yalnızca bu kenar bölgelerinde fark haritasını hesaplamak; yoğun (dense) yöntemlerle hız ve doğruluk açısından kıyaslamak.

```bash
python3 solution.py
```

Doğruluk Tsukuba'nın gerçek fark haritasına göre ölçüldü (değerlendirme Görev 4'teki ile aynı, bkz. [`../stereo_ortak.py`](../stereo_ortak.py)).

---

## 1. Yöntem

1. **Kenar bulma:** Referans resimde (sağ, col3) Gauss 5×5 + `cv2.Canny(50, 120)`.
2. **Yatay kenarları atma:** Resimler rektifiye olduğu için eşleşme aynı **satırda** aranır. Yatay bir kenar boyunca her konum birbirine benzediğinden eşleşme belirsizdir (*aperture problem*). Sobel ile $|G_x| > 0.5\,|G_y|$ olan, yani dikeye yakın kenarlar tutuldu: 11 262 → **6 816 piksel (resmin %6.2'si)**.
3. **Eşleştirme sadece bu piksellerde:** Her kenar pikseli için diğer resimde aynı satırda 0..31 kaydırma, 9×9 SAD maliyeti, en küçük olan seçilir.
4. **Benzersizlik testi:** En iyi maliyet ikinci en iyinin %90'ından küçük değilse eşleşme atılır. Ardından parabolik alt-piksel düzeltme.

## 2. Sonuç

![karşılaştırma](karsilastirma.png)

Alt ortadaki resimde yeşil = doğru (≤2 px), kırmızı = hatalı.

| Yöntem | Kötü >2px (tüm resim) | Ort. hata | Kapsama | Kötü >2px (kenar px) | Ort. hata (kenar) | Süre |
|---|---|---|---|---|---|---|
| Seyrek – tüm kenarlar | 12.9 % | 1.26 | 9.1 % | 10.1 % | 1.12 | 115 ms |
| **Seyrek – yatay kenarlar hariç** | 10.1 % | 1.12 | **5.9 %** | 10.1 % | 1.12 | **77 ms** |
| Yoğun – cv2.StereoBM | 6.5 % | 0.85 | 81.8 % | 8.2 % | 1.01 | 1.4 ms |
| Yoğun – cv2.StereoSGBM | 5.5 % | 0.81 | 92.7 % | 7.5 % | 1.00 | 1.8 ms |
| Yoğun – kendi BM (Görev 2) | 7.1 % | 0.81 | 80.0 % | 7.5 % | 0.83 | 133 ms |
| Yoğun – kendi SGM (Görev 4) | **4.6 %** | **0.58** | 92.4 % | **7.0 %** | 0.87 | 347 ms |

"Kenar px" sütunları, bütün yöntemlerin **aynı kenar piksellerinde** ölçülen hatasıdır (adil kıyas).

## 3. Kıyas

### Hız
* **Hesaplanan piksel sayısı:** Seyrek yöntem sadece ~6 800 pikselde (%6) çalışıyor; yoğun yöntemler 110 592 pikselin hepsinde.
* **İşlem sayısı:** Seyrek: 6 816 × 32 fark × 81 (9×9) ≈ **18 milyon** mutlak fark. Aynı pencereyle düz (naif) yoğun eşleştirme 110 592 × 32 × 81 ≈ **287 milyon** → seyrek yöntem **~16 kat daha az** iş yapıyor.
* **Ölçülen süre** buna rağmen OpenCV'den yüksek (77 ms vs 1.4 ms). Sebep algoritma değil gerçekleme: OpenCV C++/SIMD ile yazılmış ve blok toplamlarını kayan pencereyle her piksel için O(1)'de hesaplıyor. Kendi yoğun BM'imiz de integral image kullanıyor. Aynı dilde (Python/NumPy) kıyaslandığında seyrek yöntem kendi yoğun BM'imizden (133 ms) ve SGM'imizden (347 ms) daha hızlı. C++ ile yazılsaydı aradaki fark işlem sayısı oranına (~16×) yaklaşırdı.
* Yatay kenarları atmak hem hızı (115 → 77 ms) hem doğruluğu (12.9 → 10.1 %) iyileştirdi.

### Doğruluk
* **Seyrek yöntem kendi piksellerinde bile yoğun yöntemlerden daha hatalı** (10.1 % vs 7.0–8.2 %). Bunun nedeni kenarların büyük kısmının **derinlik sınırlarında** olması: 9×9 pencere yarısı ön plandaki nesneye, yarısı arka plana düşüyor, ayrıca sınırın bir tarafı diğer kamerada görünmüyor (oklüzyon). Kırmızı hatalı pikseller özellikle lambanın ve heykelin çevresinde toplanıyor.
* Yoğun yöntemler, özellikle SGM, komşuluk bilgisini (smoothness) kullandığı için aynı kenar piksellerinde daha iyi: kenarın iki yanındaki doğru eşleşmeler kenar pikseline de "yayılıyor".
* **Kapsama** en büyük fark: seyrek yöntem sahnenin sadece %6'sı için derinlik veriyor. Dokusuz yüzeylerin (heykelin yüzü, kutunun içi, duvar) derinliği hiç bilinmiyor; bunun için kenarlar arasında enterpolasyon gerekir ve bu da nesne sınırlarında hataya yol açar.

### Hangisi ne zaman?

| | Seyrek (kenar) | Yoğun (BM / SGM) |
|---|---|---|
| Hesaplanan piksel | ~%6 | %100 |
| İşlem sayısı | Çok az | Çok |
| Kapsama | Sadece kenarlar | Neredeyse tüm resim |
| Doğruluk (aynı piksellerde) | Daha düşük (sınırlarda oklüzyon) | Daha yüksek (komşuluk bilgisi) |
| Uygun kullanım | Gömülü/gerçek zamanlı sistemler, görsel odometri, SLAM: kamera hareketi için birkaç bin güvenilir nokta yeter | 3B yeniden yapılandırma, engel algılama, tam derinlik haritası gereken uygulamalar |

**Sonuç:** Seyrek stereo işlem yükünü kabaca kenar oranı kadar (burada ~16 kat) azaltıyor ama sadece seyrek ve daha az güvenilir bir derinlik bilgisi veriyor. Tam ve doğru bir fark haritası gerekiyorsa yoğun yöntemler, özellikle SGM, açıkça daha iyi.
