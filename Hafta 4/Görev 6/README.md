# Hafta 4 – Görev 6: 7×7 Laplacian of Gaussian (LoG) ile Kenar Tespiti

> **Görev:** 7×7 LoG kernel'i ile kenarları bulmak; sonucu Gauss filtresinden geçirilmiş ve geçirilmemiş diğer kenar filtrelerinin (Sobel, Prewitt, Laplacian) sonuçlarıyla kıyaslamak ve raporlamak.

```bash
python3 solution.py
```

Üretilen dosyalar: `log_cevap.png`, `log_sifir_gecisi.png`, `log_kernel.png`, `karsilastirma.png`, `sentetik_karsilastirma.png`, `cikti.txt`

---

## 1. LoG kernel'i

Laplacian türev olduğu için konvolüsyonla yer değiştirebilir:

$$\nabla^2 (G_\sigma * I) = (\nabla^2 G_\sigma) * I$$

Yani "önce Gauss, sonra Laplacian" yerine Gauss'un Laplacian'ı **önceden** hesaplanıp tek bir kernel olarak uygulanabilir:

$$\text{LoG}(x,y) = -\frac{1}{\pi\sigma^4}\left(1 - \frac{x^2+y^2}{2\sigma^2}\right) e^{-\frac{x^2+y^2}{2\sigma^2}}$$

Kernel formülden üretildi (`ortak.log_kernel(7, sigma=1.0)`). 7×7 boyut, merkezden ±3 piksel = ±3σ'yı kapsar, yani Gauss'un neredeyse tamamı kernel'in içinde kalır. Ayrık hale getirince toplam tam 0 çıkmadığı için ortalama çıkarıldı (toplam = −1.1·10⁻⁸): düz bir bölgede cevap 0 olmalı.

```
[[ 0.     0.003  0.009  0.013  0.009  0.003  0.   ]
 [ 0.003  0.018  0.039  0.043  0.039  0.018  0.003]
 [ 0.009  0.039  0.    -0.096  0.     0.039  0.009]
 [ 0.013  0.043 -0.096 -0.318 -0.096  0.043  0.013]
 [ 0.009  0.039  0.    -0.096  0.     0.039  0.009]
 [ 0.003  0.018  0.039  0.043  0.039  0.018  0.003]
 [ 0.     0.003  0.009  0.013  0.009  0.003  0.   ]]
```

Ortası negatif, etrafı pozitif bir "Meksika şapkası" (ters çevrilmiş). Doğrulama: LoG çıktısı ile `GaussianBlur(7×7, σ=1)` → `Laplacian-4` iki adımlı sonucun korelasyonu **0.984**.

Kenarlar, Görev 5'teki gibi **sıfır geçişlerinden** bulundu.

## 2. Sonuçlar

### Gerçek görüntü

![karşılaştırma](karsilastirma.png)

### Sentetik görüntü – farklı gürültü seviyelerinde F1

Her yönteme kendi en iyi eşiği verildi, tolerans 2 px. "ham" = Gauss uygulanmadan, "Gauss" = önce 5×5 Gauss (σ=1).

| Yöntem | σ = 5 | σ = 15 | σ = 30 |
|---|---|---|---|
| Sobel (ham) | 1.000 | 0.959 | 0.745 |
| Sobel (Gauss) | 1.000 | 0.988 | 0.932 |
| Prewitt (ham) | 1.000 | 0.961 | 0.769 |
| Prewitt (Gauss) | 1.000 | **0.990** | **0.937** |
| Laplacian (ham) | 0.932 | 0.470 | 0.175 |
| Laplacian (Gauss) | 0.975 | 0.836 | 0.509 |
| **LoG 7×7** | **0.996** | 0.841 | 0.495 |

σ=30'da ikili kenar haritaları:

![sentetik](sentetik_karsilastirma.png)

## 3. Yorum

1. **LoG vs ham Laplacian:** En büyük fark burada. Ham Laplacian σ=15'te zaten çöküyor (F1 0.47), σ=30'da görüntü tamamen gürültü noktaları (0.175). LoG aynı ikinci türevi alıyor ama içindeki Gauss sayesinde F1 σ=15'te **0.47 → 0.84**, σ=30'da **0.18 → 0.50**'ye çıkıyor.
2. **LoG vs "Gauss + Laplacian":** Sonuçlar neredeyse aynı (0.841 / 0.836, 0.495 / 0.509). Bu beklenen: matematiksel olarak aynı işlem. LoG'un avantajı **tek kernel** olması (iki ayrı geçiş yerine bir geçiş) ve yumuşatma miktarının (σ) kernel'in kendisine gömülü olmasıdır. Düşük gürültüde (σ=5) LoG biraz daha iyi (0.996 > 0.975): 7×7 kernel Gauss'u kesmeden tam uyguluyor.
3. **LoG vs Sobel/Prewitt:** Düşük gürültüde hepsi ~1.0. Gürültü arttıkça **birinci türev yöntemleri açık ara daha iyi** (σ=30'da 0.93 vs 0.50). Sıfır geçişi, kenarın tam ortasında işaretin temiz biçimde değişmesine dayanır; gürültü bu işaret değişimini her yerde üretir veya kenarda bozar. Eşiği yükseltmek yalancı kenarları azaltır ama gerçek kenarları da kesik hale getirir (resimde noktalı daireler).
4. **İnce kenar:** LoG kenarları tek piksel genişliğinde; Sobel/Prewitt eşiklemesi 3 piksellik bantlar veriyor. Konum doğruluğu açısından LoG daha iyi.
5. **Gauss'un genel etkisi:** Tablodaki her "ham → Gauss" çifti, Gauss'un her operatörde F1'i artırdığını gösteriyor; etki ikinci türevde birinci türevden çok daha büyük (Laplacian'da +0.37, Sobel'de +0.03, σ=15).

**Özet:** LoG, Laplacian'ı kullanılabilir hale getiren yöntemdir ve ince kenar verir; ancak bu σ değeriyle yüksek gürültüde Gauss + Sobel/Prewitt'ten belirgin biçimde daha zayıftır. Daha büyük σ (ve buna uygun 9×9, 11×11 kernel) gürültüye dayanıklılığı artırır ama ince detayları siler. Bu iki yaklaşımın iyi yanlarını (birinci türevin gürültü dayanıklılığı + ince, tek pikselik kenar) birleştiren algoritma Canny'dir (Görev 7).
