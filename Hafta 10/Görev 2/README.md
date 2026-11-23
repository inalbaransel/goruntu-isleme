# Hafta 10 – Görev 2: Kendi Blok Eşleştirme Fonksiyonumuz

> **Görev:** `StereoBM` kullanmadan, ona benzer şekilde çalışan bir blok eşleştirme fonksiyonu yazmak ve Tsukuba 1. ve 3. resimlerinden stereo fark haritası oluşturmak.

Çalıştırmak için:

```bash
python3 solution.py
```

OpenCV yalnızca resim okuma/yazma ve renklendirme için kullanılır. **Eşleştirmenin tamamı NumPy ile yazılmıştır.** `cv2.StereoBM` sadece en sonda, sonucu kıyaslamak için referans olarak çağrılır.

Üretilen dosyalar: `kendi_bm_ham.png`, `kendi_bm_gri.png`, `kendi_bm_renkli.png`, `karsilastirma.png`.

---

## 1. Algoritma

Resimler rektifiye olduğu için sol resimdeki bir pikselin karşılığı sağ resimde **aynı satırda, biraz solda** bulunur.

Sol resimdeki her $(y, x)$ pikseli için:

1. Pikselin etrafından $N \times N$ boyutunda bir **blok** al ($N = 15$).
2. Sağ resimde aynı satırda $x, x-1, \dots, x-(D-1)$ konumlarındaki bloklarla karşılaştır ($D = 32$).
3. Benzerlik ölçüsü olarak **SAD (Sum of Absolute Differences)** kullan:

$$\text{SAD}(x, y, d) = \sum_{i=-r}^{r}\sum_{j=-r}^{r} \big|\,L(y+i,\ x+j) - R(y+i,\ x+j-d)\,\big|, \qquad r = \tfrac{N-1}{2}$$

4. Maliyeti en küçük olan kaydırma o pikselin farkıdır (*winner-takes-all*):

$$d^*(x, y) = \arg\min_{d} \ \text{SAD}(x, y, d)$$

---

## 2. Kodun Yapısı

### 2.1. `blok_eslestir_basit` – tanımın birebir kodu

Yukarıdaki dört adımı iç içe üç döngüyle (`y`, `x`, `d`) uygular. Anlaşılması kolay ama Python'da çok yavaş. Bu yüzden program onu yalnızca 20 satırlık bir şeritte çalıştırır ve **hızlı sürümle sonuçlarının birebir aynı olduğunu doğrular** (çıktıda `EVET`).

### 2.2. `blok_eslestir` – hızlı (vektörize) sürüm

Piksel piksel döngü yerine **her $d$ için tüm resim bir kerede** işlenir:

1. `|L(x) − R(x−d)|` mutlak fark görüntüsü hesaplanır.
2. Bu görüntünün her pikselindeki $N \times N$ blok toplamı **integral image** ile bulunur. Integral image $I$ bir kez hesaplandıktan sonra herhangi bir dikdörtgenin toplamı sadece 4 toplama/çıkarmayla elde edilir:

$$\sum_{\text{blok}} = I(y_2, x_2) - I(y_1, x_2) - I(y_2, x_1) + I(y_1, x_1)$$

3. Böylece $(D, H, W)$ boyutunda bir **maliyet hacmi** oluşur; `argmin(axis=0)` her pikselin farkını verir.

Tüm resim yaklaşık **0.1 saniyede** işlenir.

### 2.3. StereoBM'e benzetmek için eklenen adımlar

Sadece SAD + argmin yapan "ham" sonuç (`kendi_bm_ham.png`) dokusuz bölgelerde ve nesne kenarlarında hatalı değerler üretir. OpenCV'nin StereoBM'i bunları ek adımlarla temizler; aynılarını yazdım:

| Adım | Ne yapar? | StereoBM'deki karşılığı |
|---|---|---|
| **Ön filtre (yatay türev)** | Pikselin kendisi yerine $L(x+1)-L(x-1)$ farkı kullanılır, ±31'e kırpılır. İki kamera arasındaki parlaklık farklarından etkilenmez. | `preFilterType = XSOBEL`, `preFilterCap = 31` |
| **Doku filtresi** | Blokta yeterli kenar/desen yoksa (düz duvar gibi) eşleşme güvenilmez sayılır. | `textureThreshold` |
| **Benzersizlik** | En iyi maliyet, ikinci en iyi adaydan (d±1 hariç) en az %10 küçük değilse sonuç belirsiz sayılır. | `uniquenessRatio` |
| **Sol-sağ tutarlılık** | Eşleştirme sağ resimden sola doğru tekrar yapılır; iki sonuç 1 pikselden fazla farklıysa (genelde oklüzyon) piksel atılır. | `disp12MaxDiff` |
| **Alt-piksel iyileştirme** | Argmin ve iki komşusunun maliyetine parabol oturtulur, tepe noktası kesirli fark olarak alınır: $d + \dfrac{C_{d-1} - C_{d+1}}{2\,(C_{d-1} - 2C_d + C_{d+1})}$ | StereoBM'in 1/16 piksel çözünürlüğü |

Geçersiz sayılan pikseller **−1** olur ve haritada siyah görünür.

---

## 3. Sonuçlar

![Karşılaştırma](karsilastirma.png)

Program çıktısı (özet):

```
[Dogrulama] Dongulu ve vektorize SAD sonuclari ayni mi? -> EVET
[Filtreli BM]  sure: 0.13 sn
               fark araligi: 0.00 - 29.22 piksel, gecersiz piksel: %28.0
[OpenCV StereoBM ile kiyas] ortak gecerli piksel: %64.3
   ortalama mutlak fark: 0.10 px, 1 pikselden az farkli olanlar: %99.8
```

| Nesne | Kendi BM (piksel) | Görev 1 SGBM (piksel) |
|---|---|---|
| Lamba | 28.3 | ≈ 28 |
| Ön kutu | 22.7 | ≈ 23 |
| Heykel (yüz) | 21.0 | ≈ 21 |
| Arka plan raf | 10.0 | ≈ 10 |

### Yorum

* Kendi fonksiyonum ile OpenCV StereoBM'in ikisinin de geçerli bulduğu piksellerde ortalama fark **0.1 piksel**; piksellerin **%99.8'i** 1 pikselden az farklı. Yani yazdığım fonksiyon StereoBM ile neredeyse aynı haritayı üretiyor.
* Nesne değerleri Görev 1'deki SGBM sonuçlarıyla da uyuşuyor: lamba en yakın (kırmızı), arka plan en uzak (mavi).
* Geçersiz piksel oranı benimkinde %28, StereoBM'de %21.5. Aradaki fark, doku ve benzersizlik eşiklerinin farklı ölçeklerde tanımlanmasından geliyor; eşikler düşürülürse daha az piksel atılır ama hatalı eşleşmeler artar.
* **Ham sonuç ile filtreli sonuç karşılaştırıldığında:** ham haritada tüm pikseller dolu ama nesne kenarlarında ve düz bölgelerde gürültülü değerler var. Filtreler bu güvenilmez pikselleri atıyor: nesnelerin sol kenarındaki oklüzyon şeritleri (sol-sağ tutarlılık) ve düz duvar bölgeleri (doku filtresi) siyah oluyor.
* **Blok eşleştirmenin temel sınırlaması:** her piksel yalnızca kendi bloğuna bakarak karar verir; komşu piksellerin farkları arasında bir süreklilik şartı yoktur. Bu yüzden nesne kenarlarında bloklar taşar ("şişme" etkisi) ve dokusuz bölgeler boş kalır. SGBM bu sorunu komşu pikseller arasına ceza ($P_1$, $P_2$) ekleyerek azaltır.

---

## 4. Parametrelerin Etkisi

* **Blok boyutu ($N$):** Küçük blok → ayrıntılar korunur ama gürültü artar. Büyük blok → daha pürüzsüz harita ama ince nesneler (lamba kolu, tripod) ve kenarlar bulanıklaşır.
* **Aranan fark sayısı ($D$):** Sahnedeki en yakın nesnenin farkından büyük olmalı (burada ~29 → 32). Ayrıca sol kenarda $D$ genişliğinde bir şerit hiç hesaplanamaz, çünkü o bölge sağ resimde görünmez.
