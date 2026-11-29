# Hafta 7 – Görev 3: Gauss ve Medyan Filtrelerle Gürültü Temizleme

> **Görev:** Görev 2'deki gürültülü sinüs vektörünü sırasıyla Gauss filtresi, medyan filtresi ve ikisinin art arda uygulanmasıyla (önce Gauss, sonra medyan) temizlemek; her filtrenin temiz sinyale göre hatasını hesaplayıp sonuçları grafiklerle karşılaştırmak.

Çalıştırmak için:

```bash
cmake -S . -B build && cmake --build build && ./build/gorev3
```

Üretilen dosya: `filtreler.png` (gürültülü, Gauss, medyan, Gauss + medyan; kalın mavi çizgi temiz sinüs).

---

## 1. Yöntem

Veri: $N = 64$ elemanlı sinüs ($A = 1$, $f = 3$, $\varphi = \pi/4$), gürültü oranı `0.6`. Pencere `PENCERE = 5` (2 sol + 2 sağ komşu). Kenarda pencere dışına taşan indis en yakın kenar elemanına çekilir.

**Gauss filtresi** (`SIGMA = 1.0`): çekirdek toplamı 1 olacak şekilde normalize edilir, sonra konvolüsyon yapılır.

$$k[i] = \frac{e^{-i^2 / 2\sigma^2}}{\sum_j e^{-j^2 / 2\sigma^2}}, \qquad y[n] = \sum_{i=-2}^{2} k[i]\, x[n+i]$$

Programın yazdırdığı çekirdek: `0.0545 0.2442 0.4026 0.2442 0.0545`

**Medyan filtresi:** penceredeki 5 değer sıralanır, ortadaki (3.) değer alınır.

**Hata ölçüleri:** $\text{MAE} = \frac{1}{N}\sum |y[n] - s[n]|$, $\text{MSE} = \frac{1}{N}\sum (y[n] - s[n])^2$ ($s$: temiz sinüs).

---

## 2. Sonuçlar

![Filtre karşılaştırması](filtreler.png)

| Veri (oran 0.6) | Ort. mutlak hata | MSE |
|---|---|---|
| Gürültülü | 0.3045 | 0.1294 |
| Gauss | 0.1670 | **0.0367** |
| Medyan | 0.2053 | 0.0598 |
| Gauss + Medyan | 0.1737 | 0.0379 |

Farklı gürültü oranlarında MSE (her satır yeni bir rastgele gürültüyle):

| Oran | Gürültülü | Gauss | Medyan | Gauss + Medyan |
|---|---|---|---|---|
| 0.1 | 0.0030 | 0.0024 | 0.0037 | 0.0040 |
| 0.3 | 0.0271 | 0.0078 | 0.0190 | 0.0092 |
| 0.6 | 0.1116 | 0.0397 | 0.0534 | 0.0395 |
| 1.0 | 0.3596 | 0.0937 | 0.1488 | 0.0770 |

---

## 3. Yorum

* Eklenen gürültü **düzgün dağılımlı** ve her elemanda küçük-orta büyüklükte. Bu tür gürültüde **Gauss filtresi en iyisi**: komşuların ağırlıklı ortalaması + ve − sapmaları birbirine götürür, eğri yumuşak kalır (grafikte yeşil).
* **Medyan** hatayı azaltıyor ama Gauss kadar değil. Ortalama almadığı, mevcut bir örneği kopyaladığı için grafikte **düz basamaklar** oluşuyor ve tepe/çukurlar kırpılıyor (mor). Medyan asıl olarak tuz-biber gibi seyrek ama büyük sıçramalarda güçlüdür.
* **Gauss + Medyan** Gauss'a çok yakın; yalnızca en yüksek gürültüde (1.0) belirgin şekilde daha iyi.
* Oran 0.1'de filtreler neredeyse işe yaramıyor, medyan ve Gauss + medyan hatayı **artırıyor**: filtre gürültüyle birlikte sinüsün kendisini de yumuşatır. Filtrenin bir bedeli vardır; gürültü büyüdükçe bu bedel kazanca göre önemsizleşir.
