# Hafta 6 – Görev 5: Hough ile Eş Merkezli Çemberleri Bulma

> **Görev:** Kendi Hough kodumuzla `es_merkezli.png` görüntüsündeki eş merkezli çember gruplarını bulmak. Eş merkezlilik, çemberleri ayrı ayrı bulup sonradan merkezleri karşılaştırarak değil, doğrudan oylamanın içinden çıkarılmalı.

Çalıştırmak için:

```bash
cd "Görev 5"
cmake -S . -B build && cmake --build build && ./build/gorev5
```

Üretilen dosyalar: `kenar.png`, `merkez_oylari.png`, `es_merkezli_sonuc.png`.

---

## 1. Yöntem

Çemberin her noktasındaki normal (gradyan yönü) merkezden geçer. Eş merkezli halkaların merkezi ortak olduğundan **tüm halkaların** kenar pikselleri normalleri boyunca aynı (a, b) noktasına oy verir.

1. **Kenar + gradyan:** `GaussianBlur(5×5, 1.5)`, `Canny(50, 150)`; `Sobel` ile gx, gy → gradyan açısı `atan2(gy, gx)`.
2. **sin/cos tablosu:** 360 açı.
3. **Oylama:** r = 15…100 için her kenar pikseli normalin **iki yönündeki** noktaya (parlak/koyu halka) oy verir: `oy[r][b][a]++` (86 × 400 × 400) ve aynı anda `merkezOy[b][a]++` (tüm r'lerin toplamı).
4. **Merkezler:** `merkezOy`, gradyan sapmasına karşı 5×5 toplanır; `MERKEZ_ESIK = 300` üstünde ve ±`MERKEZ_KOMSU = 15` içinde en büyük olan noktalar.
5. **r profili:** Her merkez için `oy[*][b][a]` (5×5 ve r yönünde ±3 toplanmış, 2πr'ye bölünmüş). Profilde `HALKA_ESIK = 0.4` üstündeki ve ±`HALKA_KOMSU = 6` içinde en büyük tepeler halkalardır.
6. **En az 2 halka** olan merkez eş merkezli grup olarak çizilir.

---

## 2. Sonuçlar

```
Kenar piksel sayisi: 4470
Merkez (300, 90),  merkez oyu = 1965, halka sayisi = 1, yaricaplar: 45     -> tek cember
Merkez (130, 140), merkez oyu = 6346, halka sayisi = 3, yaricaplar: 29 54 80 -> grup 1
Merkez (290, 280), merkez oyu = 4870, halka sayisi = 2, yaricaplar: 34 60    -> grup 2
Toplam 2 es merkezli grup bulundu
```

![Eş merkezli sonuç](es_merkezli_sonuc.png)

| Merkez oyları (`merkezOy`) | Kenarlar |
|---|---|
| ![Merkez oyları](merkez_oylari.png) | ![Kenarlar](kenar.png) |

---

## 3. Yorum

* `merkez_oylari.png`'de 3 halkalı grubun merkezi en parlak (6346 oy), 2 halkalı grup ikinci (4870), tek çember en sönük (1965): oylar halka sayısıyla birlikte yığılıyor. Eş merkezlilik bu yüzden doğrudan oylamadan görülüyor.
* Tek çember (300, 90) bir merkez olarak bulundu ama r profilinde tek tepe olduğu için çizilmedi; doğru karar.
* Bulunan yarıçaplar (29, 54, 80 ve 34, 60), `uret.cpp`'deki gerçek değerlerden (30, 55, 80 ve 35, 60) en fazla 1 piksel farklı. Halkalar 3 piksel kalın çizildiği için iç ve dış kenar ayrı oy alıyor; r yönündeki ±3 pencere bunları halkanın ortasında birleştiriyor.
* Gradyan yönü kullanıldığı için her piksel r başına 360 yerine yalnızca 2 oy veriyor; Görev 4'e göre çok daha hızlı.
