# Hafta 12 – Görev 1: Fikstürde Tek Parça Bulma (6 Yöntem)

> **Görev:** `fikstur_A.png` üzerinde `sablon_parca.png` şablonunu `cv2.matchTemplate` ile altı yöntemle aramak, `cv2.minMaxLoc` ile en iyi konumu işaretlemek, altı skor haritasını yan yana göstermek ve hangi yöntemin neden doğru ya da yanlış sonuç verdiğini açıklamak.

```bash
python3 solution.py
```

Çıktılar: `skor_haritalari_A.png` (ödev), `skor_haritalari_B.png` (karşılaştırma), `cikti.txt`

SQDIFF yöntemlerinde **minimum**, diğerlerinde **maksimum** aranır. Bulunan merkez, doğru takılı bir cebin merkezine 5 pikselden yakınsa DOĞRU sayılır. Ayrıca her yöntemin boş bir cepte verdiği değer de yazdırılır. Bu değer en iyi skora ne kadar yakınsa yöntem o kadar az ayırt edicidir.

## fikstur_A (ödev)

![A](skor_haritalari_A.png)

| Yöntem | En iyi değer | Boş cepteki değer | Sonuç |
|---|---|---|---|
| TM_SQDIFF | 1.9e4 (min) | 1.9e7 | ✓ |
| TM_SQDIFF_NORMED | 0.0002 (min) | 0.32 | ✓ |
| TM_CCORR | 8.4e7 (max) | 5.3e7 (**%63**) | ✓ (şans eseri) |
| TM_CCORR_NORMED | 0.9999 (max) | **0.903** | ✓ (zayıf ayrım) |
| TM_CCOEFF | 9.6e6 (max) | 4.5e5 | ✓ |
| TM_CCOEFF_NORMED | 0.999 (max) | 0.074 | ✓ |

`fikstur_A` temiz ışıklı, sentetik bir resim. Parçalar birebir aynı olduğu için **altı yöntem de doğru bir cebi buldu**. Ancak skor haritaları yöntemlerin ne kadar güvenilir olduğunu açıkça gösteriyor:

* **TM_CCORR** düz $\sum I\cdot T$ hesaplar, yani parlak bölgelerde kendiliğinden büyür. Haritası parçaların yapısından çok resmin parlaklığını izler. Boş cepteki değer en iyi skorun %63'ü kadar. A'da tüm parçalar aynı parlaklıkta olduğu için doğru sonucu yalnızca şans eseri verdi.
* **TM_CCORR_NORMED** normalize edilmiş olsa da ortalama çıkarılmıyor. Boş cep bile **0.90** veriyor, yani eşikle kullanmak çok zor.
* **SQDIFF / CCOEFF / CCOEFF_NORMED** keskin tepeler üretiyor. CCOEFF_NORMED'de boş cep 0.07, parça 0.999.

## fikstur_B (eğimli ışık, vinyet, gürültü) – yanılan yöntem burada görünüyor

![B](skor_haritalari_B.png)

| Yöntem | Bulunan merkez | Sonuç |
|---|---|---|
| TM_SQDIFF / SQDIFF_NORMED | (540, 320) | ✓ |
| **TM_CCORR** | **(580, 281)**, iki cebin arasındaki parlak zemin | **✗ YANLIŞ** |
| TM_CCORR_NORMED | (540, 320) | ✓ (boş cep yine 0.90) |
| TM_CCOEFF / CCOEFF_NORMED | (540, 210) / (540, 320) | ✓ |

## Neden?

* **TM_CCORR yanıldı**, çünkü $\sum I\cdot T$ hem desen benzerliğine hem de **mutlak parlaklığa** bağlıdır. Işığın sağa doğru arttığı B'de en büyük değer en parlak bölgede çıkıyor. Bu bölge bir parça değil, iki cep arasındaki açık renkli zemin. Haritanın sol-sağ renk geçişi ışık eğimiyle aynı.
* **TM_CCORR_NORMED** pencerenin enerjisine böldüğü için parlaklık ölçeğini düzeltir. Ancak ortalamayı çıkarmadığı için her pozitif desen yüksek skor alır: boş cep ≈ 0.90, parça ≈ 0.99. En iyi konumu buluyor ama ayrım payı çok küçük.
* **SQDIFF** desen farkını ölçer ve B'de de en iyi noktayı buldu. Normalize edilmemiş olduğu için değerleri ışıkla birlikte 17 kat değişir (Görev 3), bu yüzden **sabit bir eşikle** kullanılamaz.
* **TM_CCOEFF_NORMED** hem ortalamayı çıkarır hem de standart sapmaya böler. Böylece doğrusal parlaklık ve kontrast değişimlerinden ($I' = aI + b$) etkilenmez. En güvenilir yöntem budur. Görev 2'de bu yüzden bu yöntem kullanıldı.
