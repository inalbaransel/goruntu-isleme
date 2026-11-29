# Hafta 7 – Görev 4: DFT ile Frekans Uzayına Dönüşüm (Harmonik Vektörü)

> **Görev:** Ayrık Fourier Dönüşümünü (DFT) hesaplayıp harmonik vektörünü geri döndüren bir `dft` fonksiyonu yazmak; gürültüsüz ve gürültülü sinüsü ayrı ayrı dönüştürüp zaman uzayı ve frekans uzayı grafiklerini karşılaştırmak.

Çalıştırmak için:

```bash
cmake -S . -B build && cmake --build build && ./build/gorev4
```

Üretilen dosya: `harmonikler.png` (2×2: solda sinyaller, sağda harmonik vektörleri).

---

## 1. Yöntem

### 1.1. DFT formülü

$$X[k] = \sum_{n=0}^{N-1} x[n]\, e^{-j 2\pi k n / N} = \sum_{n} x[n] \cos\frac{2\pi k n}{N} \;-\; j \sum_{n} x[n] \sin\frac{2\pi k n}{N}$$

* $k$: harmonik numarası, yani vektör boyunca kaç tam dalga (Görev 1'deki "frekans").
* Gösterilen büyüklük: $|X[k]| / N$. Faz: `atan2(sanal, gercel)`.
* $\cos$ ve $\sin$ değerleri baştan bir tabloya yazılır; açı periyodik olduğundan indis olarak $(k \cdot n) \bmod N$ kullanılır. Karmaşıklık $O(N^2)$.
* Gerçel sinyalde $X[k]$ ile $X[N-k]$ eşleniktir; sinüsün enerjisi ikisine bölünür, bu yüzden genliği $A$ olan sinüs $k$'da **$A/2$** olarak görünür. Grafikte yalnızca $k = 0..N/2-1$ çizilir.

### 1.2. Parametreler

$N = 256$, genlik `50`, frekans `4`, faz `0`, gürültü oranı `0.3`.

### 1.3. Doğrulama

* Sonuç OpenCV'nin `cv::dft` çıktısıyla karşılaştırılır: en büyük fark **1.46e-11** (yuvarlama hatası).
* 50 elemanlı vektörle deneme: `Hata: DFT icin vektor boyutu (50) 2'nin kuvveti olmali!`

---

## 2. Sonuçlar

![Zaman ve frekans uzayı](harmonikler.png)

| $k$ | 0 | 1 | 2 | 3 | **4** | 5 | 6 |
|---|---|---|---|---|---|---|---|
| Gürültüsüz | 0.0000 | 0.0000 | 0.0000 | 0.0000 | **25.0000** | 0.0000 | 0.0000 |
| Gürültülü | 0.2159 | 0.6193 | 0.9977 | 0.2625 | **24.7321** | 0.3071 | 0.6448 |

* Gürültülü sinyalde $k = 4$ dışındaki harmoniklerin ortalaması **0.480**, en büyüğü $k = 2$'de **1.00**.
* Enerjinin $k = 4$ harmoniğindeki payı (Parseval ile): gürültüsüz **%100.00**, gürültülü **%94.49**.

---

## 3. Yorum

* Gürültüsüz sinüs tek frekanstan oluşur: harmonik vektöründe yalnızca $k = 4$ dolu ve değeri $50/2 = 25$. Diğerleri sıfır.
* Gürültülü sinyalde $k = 4$ hâlâ açık ara en büyük harmonik (24.73): asıl sinyal frekans uzayında kaybolmuyor.
* Gürültü ise tek bir yerde toplanmıyor, **tüm harmoniklere** küçük değerler olarak yayılıyor (grafikte tabandaki kırmızı noktalar). Rastgele gürültünün belirli bir frekansı yoktur (beyaz gürültü).
* Zaman uzayında iç içe olan sinyal ve gürültü, frekans uzayında **ayrışıyor**. Küçük harmonikleri sıfırlayıp ters DFT almak bu yüzden etkili bir gürültü temizleme yöntemidir.
