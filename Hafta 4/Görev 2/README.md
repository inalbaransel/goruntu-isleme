# Hafta 4 – Görev 2: Prewitt Filtresi `[[-1 -1 -1], [0 0 0], [1 1 1]]`

> **Görev:** Verilen 3×3 Prewitt filtresini gri tonlamalı bir görüntü üzerinde test etmek. Filtreden önce görüntü Gauss filtresi ile hafifçe yumuşatılacak.

```bash
python3 solution.py
```

Üretilen dosyalar: `prewitt_y.png`, `prewitt_y_ikili.png`, `karsilastirma.png`

---

## 1. Yöntem

Görev 1 ile aynı akış (gri okuma → Gauss 5×5 σ=1 → `filter2D` → `|Gy|` ölçekleme → `|Gy| > 80` eşik). Tek fark kernel:

$$G_y(x,y) = \sum_{j=-1}^{1} \big[I(x+j, y+1) - I(x+j, y-1)\big]$$

Bu kernel Görev 1'dekinin **transpozu**dur: **alt satır − üst satır** farkını alır, yani **y yönündeki türevi** ölçer → **YATAY kenarlar** öne çıkar. Pozitif cevap "üstü karanlık, altı aydınlık" demektir.

## 2. Sonuç

![karşılaştırma](karsilastirma.png)

| | Gauss YOK | Gauss VAR |
|---|---|---|
| Filtre çıktı aralığı | −720 … 640 | −412 … 395 |
| `|Gy| > 80` olan piksel oranı | **%11.4** | **%5.7** |

## 3. Yorum ve Görev 1 ile kıyas

* Bu kez **kaşların üst/alt kenarları, gözlerin üst ve alt yayları ve göğüsteki yatay beyaz bant** belirgin. Gözlerin sağ/sol kenarları ve gaganın dikey kenarları ise zayıf (Görev 1'in tam tersi).
* Daire şeklindeki gözlerde Görev 1 sol/sağ yayları, Görev 2 üst/alt yayları veriyor. Tek bir yönlü filtre bütün kenarı bulamaz; **tam kenar haritası için iki yön birleştirilmelidir**: $|G| = \sqrt{G_x^2 + G_y^2}$ (bu Görev 3'te Sobel ile yapıldı).
* Gauss'un etkisi Görev 1 ile aynı: eşik üstü piksel oranı yarıya iniyor (%11.4 → %5.7), tüy dokusundan gelen yalancı kenarlar azalıyor.
