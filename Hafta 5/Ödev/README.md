# Hafta 5 – Ödev: Görev 1–5'in CUDA ile Gerçeklenmesi

Mac'te NVIDIA GPU olmadığı için kod **Google Colab (T4 GPU)** üzerinde çalışacak şekilde hazırlandı: `odev_colab.ipynb` dosyasını Colab'da aç, GPU'yu seç, hücreleri sırayla çalıştır (renkli resim + 5 X-ray resmi yüklemeni isteyecek).

| Dosya | İçerik |
|---|---|
| `main_cuda.cu` | Tüm CUDA kernel'leri + OpenCV ile karşılaştırma |
| `odev_colab.ipynb` | Kurulum → derleme → çalıştırma → çıktı resimlerini gösterme |

## Kernel'ler

| Görev | Kernel | Yaklaşım |
|---|---|---|
| 1–2 Histogram | `histogram_kernel` | Her blok **paylaşımlı bellekte** 3×256'lık kendi histogramını `atomicAdd` ile tutar, sonunda global histograma ekler (global bellekte çakışma azalır) |
| 3 Gri | `gri_kernel` | Piksel başına bir thread, OpenCV ile aynı sabit noktalı katsayılar (9798, 19235, 3735 ≫ 15) |
| 4 Renk uzayları | `renk_uzayi_kernel` | HSV / YCrCb / XYZ `__device__` fonksiyonları bir **fonksiyon pointer tablosunda** (`d_donusumler[]`); kernel'e hangi dönüşümün kullanılacağı indeks olarak veriliyor |
| 5 X-ray renklendirme | `gri_kernel` + `renklendir_kernel` | Gri dönüşüm GPU'da, 256×3'lük palet **constant memory**'de (tüm thread'ler aynı tabloyu okuduğu için önbellekten hızlı) |

Program her adımda GPU sonucunu OpenCV'nin CPU sonucuyla karşılaştırıp hata (SAD) ve kernel süresini yazdırıyor. Beklenen: histogram, gri, YCrCb, XYZ ve renklendirmede hata **0**; HSV'de Görev 4'te açıklanan ±1'lik yuvarlama farkı.

> Not: Kod Colab'da derlenmek üzere yazıldı. Bu bilgisayarda CUDA olmadığı için burada derlenip test edilemedi.
