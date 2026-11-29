# Hafta 7 – Sinyaller, Gürültü, Filtreleme ve DFT

Bu haftanın görevleri tek boyutlu sinyaller üzerinde ilerler: önce sinüs vektörü üretilir, gürültü eklenir, gürültü filtrelerle temizlenir ve son olarak Ayrık Fourier Dönüşümü (DFT) ile sinyal frekans uzayında incelenir. Her görev bir önceki görevin fonksiyonlarını kullanır. Tüm görevler C++ ve OpenCV ile yazılmıştır.

| Görev | Konu | Çıktılar |
|---|---|---|
| [Görev 1](Görev%201/README.md) | Sinüs vektörü oluşturma ve görselleştirme | `sinus.png`, `sinus_dalgasi.png`, `sinus_vektoru.png` |
| [Görev 2](Görev%202/README.md) | Vektöre oranlı rastgele gürültü ekleme | `gurultulu_sinus.png` |
| [Görev 3](Görev%203/README.md) | Gauss ve medyan filtrelerle gürültü temizleme | `filtreler.png` |
| [Görev 4](Görev%204/README.md) | DFT ve harmonik vektörü (gürültüsüz / gürültülü) | `harmonikler.png` |
| [Görev 5](Görev%205/README.md) | İki gürültülü sinyalin DFT'si ve toplamı | `iki_sinyal_dft.png`, `toplam_sinyal_dft.png` |

Her görev klasöründe derleyip çalıştırmak için:

```bash
cmake -S . -B build && cmake --build build && ./build/gorevN
```

(`N` görev numarasıdır: `gorev1` … `gorev5`.)
