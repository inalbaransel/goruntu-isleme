# Hafta 4 – Görev 3: 3×3 Yatay ve Dikey Sobel Filtreleri

> **Görev:** 3×3 yatay ve dikey Sobel filtrelerini uygulamak. Filtreden önce görüntü Gauss filtresi ile hafifçe yumuşatılacak.

```bash
python3 solution.py
```

Üretilen dosyalar: `sobel_x.png`, `sobel_y.png`, `sobel_buyukluk.png`, `sobel_ikili.png`, `sobel_yon.png`, `karsilastirma.png`

---

## 1. Kernel'ler

$$
S_x = \begin{bmatrix} -1 & 0 & 1 \\ -2 & 0 & 2 \\ -1 & 0 & 1 \end{bmatrix}
\qquad
S_y = \begin{bmatrix} -1 & -2 & -1 \\ 0 & 0 & 0 \\ 1 & 2 & 1 \end{bmatrix}
$$

Sobel, Prewitt ile aynı fikirdir; tek fark **orta satıra/sütuna 2 kat ağırlık** verilmesidir. Aslında Sobel iki 1B filtrenin çarpımıdır:

$$S_x = \begin{bmatrix}1\\2\\1\end{bmatrix} \cdot \begin{bmatrix}-1 & 0 & 1\end{bmatrix}$$

`[1 2 1]` küçük bir Gauss yumuşatmasıdır, `[-1 0 1]` türevdir. Yani Sobel kenara dik yönde türev alırken kenar boyunca **hafif Gauss yumuşatması** da yapar (Prewitt'te bu yumuşatma düz ortalamadır `[1 1 1]`).

## 2. Akış

1. Gri okuma → `GaussianBlur(5×5, σ=1)`
2. `filter2D` ile $G_x$ ve $G_y$
3. Büyüklük $|G| = \sqrt{G_x^2 + G_y^2}$, yön $\theta = \operatorname{atan2}(G_y, G_x)$
4. `|G| > 100` ile ikili harita
5. Doğrulama: kendi `filter2D` sonucumuz `cv2.Sobel(ksize=3)` ile karşılaştırıldı → **maksimum fark 0.0000** (birebir aynı)

## 3. Sonuç

![karşılaştırma](karsilastirma.png)

Kenar yönü (renk = yön, parlaklık = kenar gücü):

![yön](sobel_yon.png)

| | Gauss YOK | Gauss VAR |
|---|---|---|
| `|G| > 100` piksel oranı | **%24.9** | **%13.1** |
| `|G|` maksimum | – | 561 |

## 4. Yorum

* $G_x$ dikey, $G_y$ yatay kenarları veriyor; $|G|$ ikisini birleştirdiği için gözlerin halkaları ve başın konturu artık **tam (kapalı) daireler** halinde görünüyor.
* Yön haritasında gözün etrafında renk çemberi dönüyor: dairesel bir kenarda gradyan yönü 0°'den 360°'ye kadar sürekli değişiyor. Bu yön bilgisi Canny'nin non-maximum suppression adımında kullanılıyor.
* Gauss'suz sonuçta tüy dokusu da "kenar" sayılıyor (%24.9); Gauss bunu yarıya indiriyor (%13.1).
* Eşiklenmiş kenarlar **kalın** (2–4 piksel): gradyan, kenarın her iki tarafındaki piksellerde de büyük. Sadece eşikleme ile ince kenar elde edilemez; bunun çözümü Canny'deki non-maximum suppression.
