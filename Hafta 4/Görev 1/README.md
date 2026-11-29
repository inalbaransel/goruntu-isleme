# Hafta 4 – Görev 1: Prewitt Filtresi `[[-1 0 1], [-1 0 1], [-1 0 1]]`

> **Görev:** Verilen 3×3 Prewitt filtresini gri tonlamalı bir görüntü üzerinde test etmek. Filtreden önce görüntü Gauss filtresi ile hafifçe yumuşatılacak.

```bash
python3 solution.py
```

Üretilen dosyalar: `prewitt_x.png`, `prewitt_x_ikili.png`, `karsilastirma.png`

---

## 1. Yöntem

| Adım | İşlem |
|---|---|
| 1 | `kaynak.jpg` gri tonlamalı okunur (512×512) |
| 2 | `cv2.GaussianBlur(5×5, σ=1)` ile hafif yumuşatma |
| 3 | `cv2.filter2D` ile kernel uygulanır (çıktı `float32`, negatif değerler kaybolmasın diye) |
| 4 | Gösterim için `|Gx|` 0–255'e ölçeklenir; ikili harita için `|Gx| > 80` eşiği kullanılır |

Kernel her satırda **sağ sütun − sol sütun** farkını alır ve 3 satırın ortalamasını kullanır:

$$G_x(x,y) = \sum_{i=-1}^{1} \big[I(x+1, y+i) - I(x-1, y+i)\big]$$

Yani **x yönündeki türevi** ölçer → parlaklığın soldan sağa değiştiği yerler, yani **DİKEY kenarlar** öne çıkar. Yatay bir kenarda (üst/alt farklı) sağ ve sol sütun aynı olduğu için cevap ≈ 0'dır.

İşaretli gösterimde (sağ üst kare) **beyaz = karanlıktan aydınlığa**, **siyah = aydınlıktan karanlığa** geçiş, gri = değişim yok.

## 2. Sonuç

![karşılaştırma](karsilastirma.png)

| | Gauss YOK | Gauss VAR |
|---|---|---|
| Filtre çıktı aralığı | −593 … 678 | −368 … 396 |
| `|Gx| > 80` olan piksel oranı | **%12.7** | **%6.1** |

## 3. Yorum

* Baykuşun gözlerinin sağ/sol kenarları, gaganın iki yanı ve başın sağ/sol konturu çok net çıkıyor; **kaşların üst kenarı gibi yatay kenarlar ise zayıf** — kernel sadece dikey kenarlara duyarlı.
* Gauss olmadan, aynı eşikte iki kat fazla piksel "kenar" çıkıyor. Bu fazlalık gerçek kenar değil, tüylerdeki ince doku ve gürültü. Türev alma işlemi yüksek frekansı (gürültüyü) büyüttüğü için önce yumuşatmak gerekiyor.
* Gauss tepe değerleri de düşürüyor (678 → 396): gerçek kenarlar biraz yayılıp zayıflıyor. Bu yüzden yumuşatma **hafif** tutuldu (5×5, σ=1); daha güçlü Gauss ince kenarları da silerdi.
