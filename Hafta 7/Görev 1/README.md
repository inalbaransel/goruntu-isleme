# Hafta 7 – Görev 1: Sinüs Vektörü Oluşturma ve Görselleştirme

> **Görev:** Genlik, frekans ve faz alan bir `sinusDoldur` fonksiyonu yazıp parametre olarak verilen vektörü (boyutu 2'nin kuvveti olmalı) sinüs değerleriyle doldurmak; vektörü hem gri tonlu kutular hem de sinüzoidal dalga olarak görselleştirmek.

Çalıştırmak için:

```bash
cmake -S . -B build && cmake --build build && ./build/gorev1
```

Üretilen dosyalar: `sinus_dalgasi.png` (dalga), `sinus_vektoru.png` (gri tonlu vektör), `sinus.png` (ikisi alt alta).

---

## 1. Yöntem

### 1.1. Formül

$$v[n] = A \cdot \sin\left(\frac{2\pi f n}{N} + \varphi\right), \qquad n = 0, 1, \dots, N-1$$

| Sembol | Anlamı | Koddaki değer |
|---|---|---|
| $N$ | Vektör boyutu (2'nin kuvveti) | `64` |
| $A$ | Genlik | `1.0` |
| $f$ | Vektör boyunca kaç tam dalga olduğu | `3.0` |
| $N/f$ | Periyot (bir dalganın örnek sayısı) | `21.33` örnek |
| $\varphi$ | Faz (başlangıç kayması) | `π/4` (45°) |

### 1.2. Boyut kontrolü

`ikininKuvvetiMi(N)` sayıyı 2'ye bölünebildiği sürece böler; sonunda 1 kalıyorsa $N$ 2'nin kuvvetidir. Kod, 50 elemanlı bir vektörle bilerek deneme yapar ve şu hatayı alır:

```
Hata: vektor boyutu (50) 2'nin kuvveti degil!
```

Faz nedeniyle ilk eleman 0 değil, $\sin(\pi/4) = +0.7071$ olur.

### 1.3. Görselleştirme

* **Vektör:** Her eleman 12 piksel genişliğinde bir kutu; değer $[-A, +A] \to [0, 255]$ aralığına doğrusal eşlenir (siyah = $-A$, beyaz = $+A$).
* **Dalga:** Kırmızı noktalar vektördeki örnekler, ince mavi çizgi örnekler arasında da hesaplanan sürekli sinüs. Dikey açık gri çizgiler her periyodun başlangıcını gösterir.

---

## 2. Sonuçlar

![Sinüs dalgası ve vektörü](sinus.png)

---

## 3. Yorum

* Grafikte vektör boyunca tam **3 dalga** görülüyor; periyot tam sayı olmadığı için (21.33 örnek) örnekler her periyotta dalganın biraz farklı noktalarına denk geliyor.
* Kırmızı örneklerin hepsi mavi sürekli eğrinin üstünde: vektör, sürekli sinüsün ayrık örneklenmiş halidir.
* Alttaki gri şerit aynı bilgiyi tek boyutlu bir "görüntü" olarak gösteriyor: açık bölgeler tepeler, koyu bölgeler çukurlar. Bu, ileriki görevlerde sinyali bir görüntü satırı gibi düşünmenin temelidir.
