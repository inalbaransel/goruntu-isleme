# Hafta 7 – Görev 2: Vektöre Gürültü Ekleme

> **Görev:** Bir vektör ve [0, 1] aralığında bir gürültü oranı alan `gurultuEkle` fonksiyonu yazmak; vektörün genliğine ve orana göre her elemana rastgele gürültü eklemek ve sonucu Görev 1'deki sinüs vektörü üzerinde grafiklerle göstermek.

Çalıştırmak için:

```bash
cmake -S . -B build && cmake --build build && ./build/gorev2
```

Üretilen dosya: `gurultulu_sinus.png` (her satır farklı bir gürültü oranı).

---

## 1. Yöntem

$$A = \max_n |v[n]|, \qquad g = \text{oran} \cdot A, \qquad v[n] \leftarrow v[n] + U(-g, +g)$$

* $U(-g, +g)$: `std::uniform_real_distribution` ile **düzgün dağılımlı** rastgele sayı.
* Rastgele sayı üreteci `std::mt19937` sabit tohumla (`42`) başlatılır; her çalıştırmada aynı gürültü elde edilir, sonuçlar karşılaştırılabilir.
* Oran $[0, 1]$ dışındaysa fonksiyon `false` döner. Kod `1.5` ile deneme yapar:
  `Hata: gurultu orani [0, 1] araliginda olmali (verilen: 1.5)`

Test sinyali: Görev 1'deki sinüs ($N = 64$, $A = 1$, $f = 3$, $\varphi = \pi/4$). Denenen oranlar: `0.0, 0.1, 0.3, 0.6, 1.0`. Tüm grafikler aynı ölçekte ($\pm 2$) çizilir.

---

## 2. Sonuçlar

![Farklı oranlarda gürültülü sinüs](gurultulu_sinus.png)

Program çıktısı (orijinal sinyale göre sapma):

| Oran | Ort. mutlak sapma | En büyük sapma |
|---|---|---|
| 0.00 | 0.0000 | 0.0000 |
| 0.10 | 0.0478 | 0.0999 |
| 0.30 | 0.1403 | 0.2986 |
| 0.60 | 0.2804 | 0.5935 |
| 1.00 | 0.5333 | 0.9896 |

---

## 3. Yorum

* En büyük sapma her zaman `oran × genlik` sınırının hemen altında kalıyor (ör. 0.6 → 0.5935): gürültü tanımlanan aralığın dışına çıkmıyor.
* Ortalama mutlak sapma yaklaşık `oran / 2` civarında; bu, $[-g, g]$ aralığındaki düzgün dağılımın beklenen mutlak değeri olan $g/2$ ile uyumlu.
* Grafikte 0.1 oranında sinüs neredeyse bozulmamış, 0.6'da şekli hâlâ seçilebiliyor; 1.0'da ise örnekler dalgadan çok uzaklaşıyor ve bazı tepe/çukurlar gözle zor ayırt ediliyor.
* Bu gürültülü veriler Görev 3'te filtrelerle, Görev 4–5'te DFT ile incelenmiştir.
