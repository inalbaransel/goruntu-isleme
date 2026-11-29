# Hafta 4 – Görev 5: 3×3 Laplacian ile Kenar Tespiti ve Sobel / Prewitt ile Karşılaştırma

```bash
python3 solution.py
```

Üretilen dosyalar: `laplacian4.png`, `laplacian4_sifir_gecisi.png`, `laplacian8_sifir_gecisi.png`, `karsilastirma.png`, `sentetik_karsilastirma.png`, `cikti.txt`

---

## 1. Yöntem

Laplacian **ikinci türevin** toplamıdır: $\nabla^2 I = \dfrac{\partial^2 I}{\partial x^2} + \dfrac{\partial^2 I}{\partial y^2}$

$$
L_4 = \begin{bmatrix} 0 & 1 & 0 \\ 1 & -4 & 1 \\ 0 & 1 & 0 \end{bmatrix}
\qquad
L_8 = \begin{bmatrix} 1 & 1 & 1 \\ 1 & -8 & 1 \\ 1 & 1 & 1 \end{bmatrix}
$$

Bir basamak kenarda birinci türev **tepe** yapar, ikinci türev ise kenarın bir yanında pozitif, öbür yanında negatif olur ve **tam kenarın üstünde sıfırdan geçer**. Bu yüzden iki tür kenar haritası çıkarıldı:

* **`|L| > eşik`** – basit ama kenarı iki paralel çizgi olarak verir
* **Sıfır geçişi (zero-crossing)** – sağ veya alt komşusuyla işareti farklı olan ve aradaki fark eşikten büyük olan pikseller. Kenar **tek çizgi** halinde çıkar.

Hepsinden önce 5×5 Gauss (σ=1). Sobel ve Prewitt aynı Gauss'tan sonra $|G| > T$ ile eşiklendi. Adil kıyas için her yönteme sentetik görüntüde F1'i en yüksek yapan eşik verildi.

## 2. Sonuçlar

### Gerçek görüntü

![karşılaştırma](karsilastirma.png)

| Laplacian-4 sıfır geçişi (eşik %15) | Kenar piksel oranı |
|---|---|
| Gauss YOK | %29.8 |
| Gauss VAR | %22.1 |
| Gauss VAR, Laplacian-8 | %18.9 |

### Sentetik görüntü (gürültü σ=12, kenarlar biliniyor)

![sentetik](sentetik_karsilastirma.png)

| Yöntem | Precision | Recall | F1 | Kalınlık* |
|---|---|---|---|---|
| Laplacian-4, \|L\|>eşik | 0.942 | 0.892 | 0.916 | 1.51 |
| Laplacian-4, sıfır geçişi | 0.962 | 0.847 | 0.901 | **0.68** |
| Laplacian-8, \|L\|>eşik | 0.938 | 0.925 | 0.931 | 1.91 |
| Laplacian-8, sıfır geçişi | 0.933 | 0.903 | 0.918 | **0.82** |
| Sobel, \|G\|>eşik | 0.997 | 0.998 | **0.997** | 3.28 |
| Prewitt, \|G\|>eşik | 0.997 | 0.998 | **0.998** | 3.32 |

\* Kalınlık = bulunan kenar pikseli / gerçek kenar pikseli. 1'e yakın = tek piksellik ince kenar; 3 = kenar ~3 piksel kalın.

## 3. Karşılaştırma

| Özellik | Laplacian | Sobel / Prewitt |
|---|---|---|
| Türev derecesi | 2. türev | 1. türev |
| Kernel sayısı | **1** (yönden bağımsız) | 2 ($G_x$, $G_y$) + birleştirme |
| Kenar konumu | Sıfır geçişi → **ince, tam ortada** | Tepe etrafında **kalın bant** (3+ px) |
| Yön bilgisi | Yok | Var ($\theta = \operatorname{atan2}$) |
| Gürültü hassasiyeti | **Çok yüksek** | Orta |
| Doğruluk (F1, σ=12) | 0.90–0.93 | **≈ 0.998** |

### Yorum

1. **Gürültü:** İkinci türev, birinci türevin bir daha türevi olduğu için yüksek frekansı iki kez büyütür. Laplacian'da merkez katsayı −4 (veya −8) olduğu için tek bir gürültülü piksel bile güçlü cevap üretiyor. Gauss'suz gerçek görüntüde piksellerin **%30'u** sıfır geçişi sayılıyor; neredeyse bütün tüy dokusu "kenar". Gauss ile bile Sobel/Prewitt'in gerisinde kalıyor.
2. **Kesik kenarlar:** Sentetik görüntüde sıfır geçişi kenarları noktalı/kesik çıkıyor (recall 0.85). Gürültü yüzünden kenar boyunca işaret değişimi bazı yerlerde kayboluyor ya da eşiğin altında kalıyor.
3. **İncelik:** Buna karşılık bulunan kenarlar **tek piksel** kalınlığında (kalınlık 0.7–0.8), Sobel/Prewitt ise 3 kat kalın. Laplacian'ın kenarı "tam ortadan" bulma özelliği gerçekten işe yarıyor.
4. **L4 vs L8:** 8-komşulu kernel çaprazları da hesaba kattığı için daha izotropik ve biraz daha iyi (F1 0.918 > 0.901), gerçek görüntüde de daha az yalancı kenar veriyor (%18.9 < %22.1).
5. **Sonuç:** Gürültülü görüntülerde **Sobel/Prewitt daha doğru**, Laplacian ise **daha ince** kenar verir ama tek başına gürültüye çok açıktır. Laplacian'ı kullanılabilir yapmak için Gauss yumuşatmanın kernel'in içine alınması gerekir → bu Görev 6'daki **LoG**'dur.
