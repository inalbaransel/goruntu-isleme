# Hafta 5 – Görev 1: Kanal Histogramları

Renkli görüntü `cv2.imread` ile okunur (OpenCV kanalları **B, G, R** sırasıyla tutar), her kanal için `cv2.calcHist` ile 256 kutulu histogram çıkarılır.

```bash
python3 solution.py
```

![histogramlar](histogramlar.png)

| Kanal | Ortalama | En sık değer |
|---|---|---|
| B | 88.3 | 255 |
| G | 107.3 | 255 |
| R | 121.7 | 255 |

Üç kanalda da 255'teki tepe beyaz arka plandan geliyor. Kırmızı ortalamasının en yüksek, mavinin en düşük olması baykuşun kahverengi/sarı tonlarından kaynaklanıyor.
