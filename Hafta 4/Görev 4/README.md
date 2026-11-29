# Hafta 4 – Görev 4: Sobel ve Prewitt Operatörlerinin Karşılaştırması

> Bu metindeki tüm sayılar `solution.py` çıktısından alınmıştır (`cikti.txt`). Görüntü: 512×512 gri baykuş; sentetik test görüntüsü: kenarları kesin bilinen şekiller + Gauss gürültüsü.

```bash
python3 solution.py
```

![karşılaştırma](karsilastirma.png)

---

### 1. Tanım farkı

| | Prewitt | Sobel |
|---|---|---|
| $G_x$ kernel | `[[-1 0 1], [-1 0 1], [-1 0 1]]` | `[[-1 0 1], [-2 0 2], [-1 0 1]]` |
| Ayrıştırma | `[1 1 1]ᵀ · [-1 0 1]` (düz ortalama × türev) | `[1 2 1]ᵀ · [-1 0 1]` (Gauss benzeri × türev) |
| Basamak kenarda tepe cevap | $3\,\Delta I$ | $4\,\Delta I$ |

İkisi de birinci türev yaklaşımıdır; tek fark, türeve dik yönde komşuların **düz** (Prewitt) ya da **merkeze ağırlıklı** (Sobel) ortalanmasıdır.

### 2. Gerçek görüntüde sonuç

* İki $|G|$ haritası arasındaki **korelasyon 0.9996**; normalize edildiklerinde ortalama fark yalnızca **0.0021** (0–1 ölçeğinde). Gözle bakıldığında iki çıktı neredeyse ayırt edilemiyor.
* Sobel'in toplam cevabı Prewitt'in **1.348 katı** — teorik 4/3 = 1.333 değerine çok yakın. Yani fark çoğunlukla bir **ölçek farkı**dır; aynı sonucu almak için Sobel'de eşiği ~1.33 kat büyük seçmek yeterli.

### 3. Gürültüye dayanıklılık (sentetik görüntü, en iyi eşikte F1, tolerans 2 px)

| Gürültü σ | Prewitt (ham) | Sobel (ham) | Prewitt + Gauss | Sobel + Gauss |
|---|---|---|---|---|
| 0  | 1.000 | 1.000 | 1.000 | 1.000 |
| 10 | 0.984 | 0.975 | 1.000 | 1.000 |
| 20 | 0.916 | 0.901 | 0.971 | 0.970 |
| 30 | 0.769 | 0.745 | 0.937 | 0.932 |

* Beklenenin aksine **Prewitt gürültüde biraz daha iyi** çıktı. Sebebi hesaplanabilir: her pikselde bağımsız σ gürültü olduğunu varsayarsak
  * Prewitt: sinyal $3\Delta I$, gürültü $\sigma\sqrt{6}$ → SNR ∝ $3/\sqrt6 = 1.22$
  * Sobel: sinyal $4\Delta I$, gürültü $\sigma\sqrt{1+4+1+1+4+1} = \sigma\sqrt{12}$ → SNR ∝ $4/\sqrt{12} = 1.15$

  Düz ortalama, beyaz gürültüyü ağırlıklı ortalamadan daha iyi bastırır. Fark küçük (~%6).
* **Önceden Gauss uygulamak, operatör seçiminden çok daha etkili:** σ=30'da F1 0.75'ten 0.93'e çıkıyor, Sobel–Prewitt farkı ise 0.005'e iniyor.

### 4. Yön bağımsızlığı (izotropi)

Kenarı yumuşatılmış bir dairenin çevresinde $|G|$ değerinin değişim katsayısı (std/ortalama, küçük olan iyi):

| Prewitt | Sobel |
|---|---|
| 0.0369 | **0.0291** |

Prewitt çapraz (45°) kenarları yatay/dikey kenarlara göre farklı güçte ölçer; Sobel'in merkez ağırlığı bu yön bağımlılığını **~%20 azaltıyor**. Kenar **yönü** de kullanılacaksa (ör. Canny NMS) Sobel daha güvenilirdir.

### 5. Hız

512×512 görüntüde $G_x + G_y + |G|$: Prewitt **0.40 ms**, Sobel **0.42 ms**. İkisi de 9 elemanlı kernel olduğu için fark ölçüm hatası düzeyinde.

### 6. Sonuç

| Kriter | Kazanan |
|---|---|
| Görsel sonuç | Eşit (korelasyon 0.9996) |
| Gürültü (Gauss'suz) | Prewitt, az farkla |
| Gürültü (Gauss ile) | Eşit |
| Yön doğruluğu / izotropi | **Sobel** |
| Hız | Eşit |

Pratikte iki operatör birbirinin yerine kullanılabilir; asıl farkı **ön yumuşatma** yaratır. Sobel'in daha iyi yön tahmini ve `[1 2 1]`'in Gauss'a yakın olması, Canny gibi gradyan yönünü kullanan algoritmalarda ve OpenCV'de (`cv2.Sobel`) standart olarak tercih edilmesinin sebebidir.
