# Hafta 4 – Kenar Tespiti (Prewitt, Sobel, Laplacian, LoG, Canny)

Bütün görevler Python + OpenCV ile yazıldı. Ortak fonksiyonlar (`gauss`, kernel tanımları, sıfır geçişi, sentetik test görüntüsü, F1 hesabı) `ortak.py` içinde.

```bash
cd "Görev 1" && python3 solution.py          # pencere açmadan çalıştırmak için: GOSTERME=1 python3 solution.py
```

| Klasör | İçerik |
|---|---|
| [Görev 1](Görev%201/) | Prewitt `[[-1 0 1]×3]` – dikey kenarlar, Gauss ön yumuşatma |
| [Görev 2](Görev%202/) | Prewitt `[[-1-1-1],[000],[111]]` – yatay kenarlar |
| [Görev 3](Görev%203/) | 3×3 Sobel X / Y, gradyan büyüklüğü ve yönü |
| [Görev 4](Görev%204/) | **Sobel vs Prewitt karşılaştırma metni** |
| [Görev 5](Görev%205/) | 3×3 Laplacian (sıfır geçişi), Sobel/Prewitt ile karşılaştırma dokümanı |
| [Görev 6](Görev%206/) | 7×7 LoG, Gauss'lu/Gauss'suz diğer filtrelerle karşılaştırma raporu |
| [Görev 7](Görev%207/) | `cv2.Canny`, tüm yöntemlerin süre ve doğruluk kıyası |
| [Ödev](Ödev/) | Canny'nin sıfırdan (NumPy) yazılması |
| `goruntuler/` | `kaynak.jpg` (baykuş), `sentetik.png` + `sentetik_kenar.png` (kenarları bilinen test görüntüsü) |

**Doğruluk ölçümü:** Gerçek bir fotoğrafta "doğru kenar" bilinmediği için, `ortak.sentetik_uret()` ile kenarları kesin bilinen bir test görüntüsü (dikdörtgen, daire, üçgen, elips, düşük kontrastlı kare + Gauss gürültüsü) üretildi. Yöntemler bu görüntüde Precision / Recall / F1 (2 piksel tolerans) ile ölçüldü; her yönteme kendi en iyi eşiği verildi.
