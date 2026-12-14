# Hafta 12 – Template Matching (Şablon Eşleştirme)

Veri seti (sentetik, doğru cevaplı) `veri/` klasöründedir. Ortak yardımcılar (`nms_bul`, video tespiti, takip ve sayım) `ortak.py` içindedir. Tüm görevler Python + OpenCV ile yazılmıştır.

| Görev | Konu | Sonuç |
|---|---|---|
| [Görev 1](Görev%201/README.md) | 6 `matchTemplate` yöntemi ile tek parça bulma | A'da 6/6 doğru; B'de TM_CCORR yanılıyor |
| [Görev 2](Görev%202/README.md) | Fikstür doluluk kontrolü (eşik + NMSBoxes) | A ve B'de 24/24 cep doğru |
| [Görev 3](Görev%203/README.md) | Kendi `my_ssd` / `my_ncc` (NumPy) | OpenCV ile aynı sonuç (göreli fark ≤ 5e-5) |
| [Görev 4](Görev%204/README.md) | Konveyör videosunda çizgi geçiş sayımı | kolay 19/19, zor 14/14, yanlış sayım 0 |
| [Görev 5](Görev%205/README.md) | Eşik taraması ve fikstür şablonunun videoda kullanımı | güvenli eşik 0.75–0.85 |

Gereksinimler ve çalıştırma (her görev klasöründe):

```bash
pip install opencv-python numpy matplotlib
python3 solution.py
```
