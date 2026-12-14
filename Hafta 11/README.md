# Hafta 11 – Öznitelik Çıkarma (Histogram, LBP, HOG, SIFT, ORB)

Tüm görevler aynı resmi (`goruntu.jpg`, 512x512) kullanır ve Python + OpenCV + scikit-image ile yazılmıştır.

| Görev | Konu | Çıktılar |
|---|---|---|
| [Görev 1](Görev%201/README.md) | nxn komşulukta 8 seleli histogram, en yüksek sele id'si × 32 | `histogram_modu_n*.png`, `karsilastirma.png` |
| [Görev 2](Görev%202/README.md) | LBP (kendi + uniform) | `lbp.png`, `lbp_uniform.png`, `karsilastirma.png` |
| [Görev 3](Görev%203/README.md) | HOG | `hog.png`, `karsilastirma.png` |
| [Görev 4](Görev%204/README.md) | SIFT + döndürme/ölçek eşleştirme testi | `sift_noktalar.png`, `sift_eslesme.png` |
| [Görev 5](Görev%205/README.md) | ORB + SIFT ile karşılaştırma | `orb_noktalar.png`, `orb_eslesme.png` |
| [Görev 6](Görev%206/README.md) | FAST, BRIEF, ORB, HOG, SIFT, LBP, Color Histogram: avantaj / dezavantaj raporu | — |

Gereksinimler ve çalıştırma (her görev klasöründe):

```bash
pip install opencv-python scikit-image matplotlib
python3 solution.py
```
