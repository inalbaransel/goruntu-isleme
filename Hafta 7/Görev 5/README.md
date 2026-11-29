# Hafta 7 – Görev 5: İki Gürültülü Sinyalin DFT Analizi ve Toplamı

> **Görev:** Frekansı 50, genliği 12 olan ve frekansı 30, genliği 5 olan iki sinüs sinyaline gürültü ekleyip ayrı ayrı DFT'lerini almak; sonra iki sinyali toplayıp toplam sinyali ve onun harmonik vektörünü görselleştirmek.

Çalıştırmak için:

```bash
cmake -S . -B build && cmake --build build && ./build/gorev5
```

Üretilen dosyalar: `iki_sinyal_dft.png` (3 satır: sinyal 1, sinyal 2, toplam), `toplam_sinyal_dft.png` (yalnızca toplam sinyal ve harmonik vektörü).

---

## 1. Yöntem

Görev 1, 2 ve 4'teki `sinusDoldur`, `gurultuEkle` ve `dft` fonksiyonları aynen kullanılır.

| | Frekans $k$ | Genlik $A$ | Beklenen tepe $A/2$ |
|---|---|---|---|
| Sinyal 1 | 50 | 12 | 6 |
| Sinyal 2 | 30 | 5 | 2.5 |

* $N = 256$ (2'nin kuvveti; $k = 0..127$ gösterilebildiği için 30 ve 50 sığar), faz `0`, her sinyale gürültü oranı `0.3`.
* Toplam: $t[n] = s_1[n] + s_2[n]$.
* DFT **doğrusaldır**: $\text{DFT}(s_1 + s_2) = \text{DFT}(s_1) + \text{DFT}(s_2)$. Kod bunu sayısal olarak kontrol eder.
* Tüm harmonik grafikleri aynı y ölçeğinde çizilir.

---

## 2. Sonuçlar

![İki sinyal ve toplamın DFT'si](iki_sinyal_dft.png)

![Toplam sinyal](toplam_sinyal_dft.png)

Program çıktısı ($|X[k]|/N$):

| | $k = 30$ | $k = 50$ | Diğer harmoniklerin ort. |
|---|---|---|---|
| Sinyal 1 (f=50, A=12) | 0.085 | **6.009** | 0.114 |
| Sinyal 2 (f=30, A=5) | **2.428** | 0.030 | 0.049 |
| Toplam sinyal | **2.364** | **6.032** | 0.128 |

* Toplam sinyalde en büyük 4 harmonik: `k=50: 6.03`, `k=30: 2.36`, `k=98: 0.28`, `k=2: 0.28`.
* Doğrusallık kontrolü: $|\text{DFT}(t) - (\text{DFT}(s_1) + \text{DFT}(s_2))|$ en büyük fark **7.96e-13** (yalnızca yuvarlama hatası).

---

## 3. Yorum

* Her sinyalin harmonik vektöründe tek bir tepe var ve yüksekliği genliğin yarısına çok yakın (6.009 ≈ 6, 2.428 ≈ 2.5). Gürültü tüm harmoniklere küçük değerler olarak yayılıyor.
* Toplam sinyal zaman uzayında karmaşık görünüyor; hangi frekanslardan oluştuğu gözle anlaşılmıyor (frekans 50'de bir periyot yalnızca ~5 örnek sürdüğü için dalga formu da köşeli).
* Frekans uzayında ise iki bileşen net olarak **ayrışıyor**: $k = 30$ ve $k = 50$'de iki ayrı tepe, yükseklikleri genliklerle orantılı. DFT, karışık bir sinyalin hangi frekans ve genliklerden oluştuğunu ortaya çıkarıyor.
* Gürültüler de toplandığı için toplam sinyalin gürültü tabanı (0.128) tek tek sinyallerinkinden biraz yüksek.
