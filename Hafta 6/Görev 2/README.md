# Hafta 6 – Görev 2: Kendi Kodumuzla Hough Doğru Dönüşümü

> **Görev:** Hazır Hough fonksiyonu kullanmadan, `cizgiler.png` görüntüsünde doğru bulmak: sin/cos tablosunu baştan hesaplamak, (ρ, θ) oylama matrisini oluşturup kenar pikselleriyle oylamak, oylama matrisini resim olarak kaydetmek ve eşiği geçen tepeleri doğru olarak orijinal resme çizmek (yalnızca Canny hazır).

Çalıştırmak için:

```bash
cd "Görev 2"
cmake -S . -B build && cmake --build build && ./build/gorev2
```

Üretilen dosyalar: `kenar.png`, `oylama_matrisi.png`, `oylama_matrisi_renkli.png`, `dogrular.png`.

---

## 1. Yöntem

Bir doğru normal biçimde gösterilir:

$$\rho = x\cos\theta + y\sin\theta$$

* θ: 0…179° (`ACI_SAYISI = 180`), ρ: −D…+D, D = resmin köşegeni. ρ negatif olabildiği için matris satırı `ρ + D`.
* **Kenarlar:** `GaussianBlur(5×5, 1.5)` + `Canny(50, 150)`.
* **sin/cos tablosu:** 180 açı için bir kere hesaplanır, oylamada tablodan okunur.
* **Oylama:** Her kenar pikseli her θ için ρ'sunu hesaplar ve `oy[ρ+D][θ]++` yapar. Aynı doğrudaki pikseller aynı hücreye oy verdiği için orada tepe oluşur.
* **Tepe bulma:** Oyu `ESIK = 50`'den büyük **ve** ±`KOMSU = 7` komşuluğunun en büyüğü olan hücreler doğru kabul edilir. θ = 0 ile 179 komşu sayılır (180°'de ρ işaret değiştirir).
* Oylama matrisi görüntüsünde karekök ölçekleme kullanılır ki az oylu sinüs eğrileri de görünsün.

---

## 2. Sonuçlar

```
Kenar piksel sayisi : 2622
Oylama matrisi      : 1133 (rho) x 180 (theta)
Toplam oy           : 471960
En buyuk oy         : 264
Toplam 10 dogru
```

En çok oyu eğik çubuk (ρ = −284, θ = 166°, 264 oy) ve zemin (ρ = 372, θ = 90°, 220 oy) aldı.

![Bulunan doğrular](dogrular.png)

| Oylama matrisi (gri) | Renkli, tepeler işaretli |
|---|---|
| ![Oylama matrisi](oylama_matrisi.png) | ![Renkli oylama matrisi](oylama_matrisi_renkli.png) |

![Kenarlar](kenar.png)

---

## 3. Yorum

* Oylama matrisinde her kenar pikseli bir **sinüs eğrisi** çiziyor; eğrilerin kesiştiği parlak noktalar doğrulardır (beyaz halkalar).
* Bulunan 10 doğru: evin sol/sağ kenarları ve kapının iki kenarı (θ = 0°), çatının iki kenarı (θ = 51° ve 129°), evin üst (y = 200) ve alt (y = 340) kenarları ve zemin (θ = 90°), son olarak eğik çubuk.
* Kısa kenarlar (ör. kapının üst kenarı) 50 oyu geçemediği için bulunmuyor; eşik, doğrunun **en az uzunluğunu** belirliyor.
* Standart Hough sonsuz doğru verdiğinden çizgiler resmin bir ucundan diğerine uzanıyor.
