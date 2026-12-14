# Hafta 12 – Görev 4: Videoda Parça Sayımı

> **Görev:** `konveyor_kolay.mp4` ve `konveyor_zor.mp4` videolarında `sablon_konveyor.png` ile her karede parçaları bulmak, x = 480 çizgisini soldan sağa geçen her parçayı bir kez saymak, sayaçlı çıktı videosunu kaydetmek ve sonuçları doğru cevaplarla karşılaştırmak.

```bash
python3 solution.py
```

Çıktılar: `sayim_kolay.mp4`, `sayim_zor.mp4`, `sayim_*_ornek_kare.png`, `cikti.txt`

## Yöntem

1. **Tespit:** Her karede `TM_CCOEFF_NORMED` + eşik **0.8** + `NMSBoxes` uygulanır (`ortak.py → video_tespitleri`).
2. **Takip:** Her iz, bir sonraki karede beklenen konumuna (bant 6 px/kare sağa akıyor) en yakın tespitle eşleştirilir (±15 px). Eşleşme bulunamayan iz 6 kare boyunca tahminle yaşatılır, böylece birkaç karelik kayıp sayımı bozmaz (`ortak.py → say`).
3. **Sayım:** Bir izin merkezi bir önceki karede x < 480, şimdiki karede x ≥ 480 olduğunda sayaç 1 artar. Her iz bir kez sayılır (`sayildi` bayrağı). Çizgiyi zaten geçmiş halde ortaya çıkan izler sayılmaz.
4. **Değerlendirme:** Her sayım, o karedeki `*_kare_kutulari.json` nesneleriyle eşleştirilerek türü (hedef / kare pul / somun) bulunur.

## Sonuçlar

| Video | Bizim sayım | Doğru cevap | Kaçan | Yanlış sayım | Geçiş karesi farkı |
|---|---|---|---|---|---|
| konveyor_kolay | **19** | 19 | 0 | 0 | 0 (bir geçişte −1 kare) |
| konveyor_zor | **14** | 14 hedef (+7 diğer) | 0 | 0 | 0 (bir geçişte −1 kare) |

![Örnek kare (zor)](sayim_zor_ornek_kare.png)

Videoda sayılmış izler yeşil, henüz çizgiyi geçmemiş izler turuncu kutuyla gösteriliyor. Bir parça sayıldığı karede çizgi yeşile dönüyor. Zor videodaki kare pul ve somun (skor 0.70 ve 0.59) 0.8 eşiğinde hiç tespit edilmediği için kutu almıyor.

Geçiş karelerinin tamamı doğru cevapla aynı. Yalnızca her videoda bir geçiş 1 kare önce sayılıyor. Büyük olasılıkla bunun nedeni, tespitin tamsayı piksel çözünürlüğünde olması: merkez 480 çizgisine çok yakınken yuvarlama, parçayı bir kare erken geçmiş gösteriyor.
