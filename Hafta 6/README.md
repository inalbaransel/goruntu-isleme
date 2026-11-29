# Hafta 6 – Hough Dönüşümü

C++ / OpenCV ile doğru ve çember bulma. Test görüntüleri `goruntuler/uret.cpp` ile üretilir (`cizgiler.png`, `cemberler.png`, `es_merkezli.png`).

| Görev | Konu | Yöntem |
|---|---|---|
| [Görev 1](Görev%201/README.md) | Canny + medyan + doğru bulma | OpenCV `HoughLines` ve `HoughLinesP` |
| [Görev 2](Görev%202/README.md) | Hough doğru dönüşümü | Kendi kodumuz, (ρ, θ) oylama matrisi |
| [Görev 3](Görev%203/README.md) | Canny + medyan + çember bulma | OpenCV `HoughCircles` |
| [Görev 4](Görev%204/README.md) | Hough çember dönüşümü | Kendi kodumuz, 3B (a, b, r) oylama matrisi |
| [Görev 5](Görev%205/README.md) | Eş merkezli çemberler | Kendi kodumuz, gradyan yönlü oylama + ortak merkez matrisi |

Her görev kendi klasöründen çalıştırılır (görüntüler `../goruntuler/` yolundan okunur):

```bash
cd "Görev N"
cmake -S . -B build && cmake --build build && ./build/gorevN
```
