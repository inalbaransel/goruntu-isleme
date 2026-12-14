# Hafta 11 – Görev 6: Öznitelik Yöntemlerinin Avantaj ve Dezavantajları

> **Görev:** FAST, BRIEF, ORB, HOG, SIFT, LBP ve Color Histogram özniteliklerinin avantaj ve dezavantajlarını araştırıp raporlamak.

Öznitelikler iki gruba ayrılır:

* **Yerel (anahtar nokta) öznitelikleri:** FAST (dedektör), BRIEF (tanımlayıcı), ORB ve SIFT (dedektör + tanımlayıcı). Resimdeki belirgin noktaları bulur ve her biri için bir vektör üretir. Eşleştirme, panorama, nesne takibi ve SLAM gibi işlerde kullanılır.
* **Global / bölgesel öznitelikler:** HOG, LBP, Color Histogram. Bir pencerenin ya da resmin tamamını tek bir vektörle özetler. Sınıflandırma ve tespit (SVM gibi) için kullanılır.

---

## 1. FAST (Features from Accelerated Segment Test)

Bir pikselin çevresindeki 16 piksellik çemberde, merkezden belirgin biçimde daha parlak ya da daha koyu olan **ardışık N piksel** (genelde 9 veya 12) varsa o piksel köşe kabul edilir.

| Avantajlar | Dezavantajlar |
|---|---|
| Çok hızlı. Önce 4 piksel test edilerek çoğu aday hemen elenir. Gerçek zamanlı ve gömülü sistemlere uygun | Yalnızca **dedektördür**, tanımlayıcı üretmez. Eşleştirme için BRIEF gibi bir tanımlayıcıyla birlikte kullanılmalıdır |
| Basit, tek eşik parametresi var | **Ölçek değişmezliği yoktur** (tek ölçek), **yön bilgisi yoktur** |
| Köşeleri iyi bulur | Gürültüye duyarlıdır. Kenar boyunca çok sayıda ve birbirine yakın yanıt verir (non-max suppression gerekir) |
| | Eşiğe bağlıdır. Köşe skorunun ölçüsü zayıftır (bu yüzden ORB'de Harris ile sıralanır) |

## 2. BRIEF (Binary Robust Independent Elementary Features)

Bulanıklaştırılmış yamada önceden seçilmiş rastgele piksel çiftleri karşılaştırılır ($I(p)<I(q)$ → 1). Sonuç 128/256/512 bitlik bir ikili vektördür.

| Avantajlar | Dezavantajlar |
|---|---|
| Hesaplaması ve **Hamming mesafesiyle eşleştirmesi çok hızlıdır** (XOR + popcount) | **Döndürmeye karşı değişmez değildir**. Yaklaşık 15°'den sonra performansı hızla düşer |
| Bellek dostu: 256 bit = 32 bayt (SIFT 512 bayt) | Ölçek değişmezliği yoktur |
| Aydınlatma değişimine kısmen dayanıklıdır (yalnızca karşılaştırmaya dayanır) | Gürültüye duyarlıdır, önceden yumuşatma gerektirir |
| | Yalnızca tanımlayıcıdır, bir dedektörle (FAST gibi) birlikte kullanılır |

## 3. ORB (Oriented FAST and Rotated BRIEF)

FAST + Harris sıralaması + görüntü piramidi + yoğunluk merkeziyle yön + döndürülmüş ve öğrenilmiş BRIEF (rBRIEF). Patentsiz bir SIFT/SURF alternatifi olarak geliştirildi.

| Avantajlar | Dezavantajlar |
|---|---|
| **Hızlı.** Bu ödevde SIFT'ten yaklaşık 2 kat hızlı ölçüldü (Görev 5); literatürde bir mertebe daha hızlı olduğu belirtilir | Doğruluğu SIFT'ten düşüktür (Görev 5: %88.6, SIFT: %95.3). Büyük ölçek ve perspektif değişiminde zayıflar |
| **Döndürmeye karşı değişmezdir**, piramit sayesinde kısmen ölçekten de bağımsızdır | Piramit kaba (1.2 adım, 8 seviye) olduğu için ölçek değişmezliği SIFT kadar sürekli değildir |
| İkili tanımlayıcı: küçük, Hamming ile hızlı eşleştirme | Noktalar yüksek kontrastlı yerlerde kümelenir (Görev 5 görseli), resme dengeli yayılmaz |
| Ücretsiz ve patentsiz, OpenCV'de hazır. ORB-SLAM gibi gerçek zamanlı sistemlerde standart | Dokusuz ve bulanık resimlerde az nokta bulur. İkili tanımlayıcının ayırt edicilik gücü sınırlıdır |

## 4. HOG (Histogram of Oriented Gradients)

8x8 hücrelerde gradyan yönü histogramları (9 sele) çıkarılır, 2x2 bloklarda normalize edilir ve art arda eklenir (Görev 3).

| Avantajlar | Dezavantajlar |
|---|---|
| **Şekil ve konturu** çok iyi temsil eder. Yaya ve araç tespitinde (HOG + SVM, Dalal–Triggs) klasik yöntemdir | **Döndürmeye ve ölçeğe karşı değişmez değildir**. Çok ölçekli kayan pencere taraması gerekir, bu da yavaştır |
| Blok normalizasyonu sayesinde aydınlatma ve kontrast değişimine dayanıklıdır | **Vektör çok büyüktür** (512x512 resim için 142 884 boyut, Görev 3) |
| Küçük kaymalara ve deformasyona toleranslıdır (hücre içi histogram) | Parametrelere (hücre, blok, sele sayısı) duyarlıdır. Örtüşen ve karmaşık arka planda performansı düşer |
| Basit ve yorumlanabilirdir, görselleştirilebilir | Renk ve doku bilgisini kullanmaz. Nesne pozu çok değişirse başarısız olur |

## 5. SIFT (Scale-Invariant Feature Transform)

DoG ölçek uzayında uç noktalar bulunur, baskın yön atanır ve 4x4x8 = 128 boyutlu gradyan histogramı tanımlayıcısı oluşturulur (Görev 4).

| Avantajlar | Dezavantajlar |
|---|---|
| **Ölçek ve döndürmeye karşı değişmezdir**. Aydınlatma ve sınırlı bakış açısı değişimine dayanıklıdır (Görev 4: 45° + 0.7x testinde %95 doğru eşleşme) | **Yavaştır** (ölçek uzayı + 128 float). Gerçek zamanlı uygulamalar için ağırdır |
| **Çok ayırt edicidir**. Büyük veritabanlarında bile güvenilir eşleştirme sağlar | Tanımlayıcı büyüktür: 128 × float32 = 512 bayt. L2 eşleştirmesi ikili tanımlayıcılardan pahalıdır |
| Yüzlerce nokta bulur, farklı ölçeklerde iyi dağılır | Patent sorunu vardı (2020'de süresi doldu; artık OpenCV ana paketinde) |
| Panorama, 3B rekonstrüksiyon (SfM) ve nesne tanımada uzun süre altın standart oldu | Dokusuz ve tekrarlı yüzeylerde ve büyük perspektif bozulmasında zayıftır. Renk bilgisini kullanmaz |

## 6. LBP (Local Binary Patterns)

Her komşu merkezle karşılaştırılarak 8 bitlik bir kod oluşturulur. Kodların histogramı dokuyu tanımlar (Görev 2).

| Avantajlar | Dezavantajlar |
|---|---|
| **Çok basit ve hızlıdır**: yalnızca karşılaştırma ve toplama | **Gürültüye duyarlıdır**: düz bölgelerde küçük gürültüler bitleri değiştirir (Görev 2'deki düz arka plan kod 255'e yığılır) |
| **Monoton aydınlatma değişimine karşı değişmezdir** | Yalnızca işarete bakar, farkın büyüklüğünü kaybeder (kontrast bilgisi yok) |
| Doku sınıflandırma ve yüz tanımada (LBPH) başarılıdır | Temel 3x3 sürüm döndürme ve ölçeğe duyarlıdır. Uniform / rotation-invariant / çok yarıçaplı varyantlar gerekir |
| Uniform varyantıyla kısa (10–59 boyut) ve döndürmeye dayanıklı hale getirilebilir | Şekil bilgisini zayıf temsil eder. Global histogram uzaysal düzeni kaybettiği için hücrelere bölmek gerekir |

## 7. Color Histogram (Renk Histogramı)

Resmin (ya da bölgenin) renk kanallarındaki değerlerin dağılımı sayılır (ör. HSV'de H-S 2B histogramı).

| Avantajlar | Dezavantajlar |
|---|---|
| **En basit ve en hızlı** özniteliktir | **Uzaysal bilgi yoktur**: aynı renklere sahip, tamamen farklı düzendeki iki resim aynı histogramı verir |
| **Döndürme, öteleme ve ölçeğe** (normalize edilince) **karşı değişmezdir**. Kısmi örtüşmeye ve deformasyona dayanıklıdır | **Aydınlatma ve renk sıcaklığı değişimine çok duyarlıdır** (RGB'de özellikle). HSV / normalize renk uzayları kısmen yardımcı olur |
| Görüntü erişimi (CBIR), ten rengi tespiti, nesne takibi (CamShift / back-projection) için etkilidir | Şekil ve doku bilgisi içermez. Aynı renkteki farklı nesneleri ayıramaz |
| Kısa ve sabit uzunluklu vektördür, karşılaştırması kolaydır (Bhattacharyya, χ², kesişim) | Sele sayısı seçimi kritiktir: az sele ayırt ediciliği düşürür, çok sele gürültüye karşı duyarlılığı artırır. Gri resimlerde işe yaramaz |

---

## Özet Karşılaştırma

| Öznitelik | Tür | Tanımlayıcı | Hız | Döndürme değişmez | Ölçek değişmez | Aydınlatma | Tipik kullanım |
|---|---|---|---|---|---|---|---|
| FAST | Dedektör | — | ★★★★★ | ✗ | ✗ | Orta | Köşe bulma, ORB'nin ilk adımı |
| BRIEF | Tanımlayıcı | 256 bit ikili | ★★★★★ | ✗ | ✗ | İyi | Hızlı eşleştirme (FAST ile) |
| ORB | Dedektör + tanımlayıcı | 256 bit ikili | ★★★★ | ✓ | Kısmen (piramit) | İyi | Gerçek zamanlı eşleştirme, SLAM |
| SIFT | Dedektör + tanımlayıcı | 128 float | ★★ | ✓ | ✓ | Çok iyi | Panorama, SfM, nesne tanıma |
| HOG | Bölgesel | Binlerce float | ★★★ | ✗ | ✗ | Çok iyi (blok norm.) | Yaya / nesne tespiti |
| LBP | Bölgesel doku | 256 (uniform 10–59) histogram | ★★★★★ | Varyantla | ✗ | Çok iyi (monoton) | Doku, yüz tanıma |
| Color Hist. | Global | N sele histogram | ★★★★★ | ✓ | ✓ | Zayıf | Görüntü erişimi, takip |

## Sonuç

Hiçbir öznitelik her durumda en iyi değildir. Seçim **hız, değişmezlik ve ayırt edicilik** arasındaki bir dengeye dayanır:

* **Doğruluk öncelikliyse** (panorama, 3B rekonstrüksiyon): **SIFT**.
* **Hız öncelikliyse** (mobil, robot, SLAM): **ORB** (ya da FAST + BRIEF).
* **Nesne şekli ve sınıfı önemliyse** (yaya tespiti): **HOG**.
* **Doku önemliyse** (malzeme, yüz): **LBP**.
* **Renk ayırt ediciyse ve şekil önemsizse** (görüntü arama, takip): **Color Histogram**.

Pratikte bu öznitelikler sıklıkla birlikte kullanılır (ör. HOG + LBP + renk histogramı birleştirilir). Günümüzde ise çoğu uygulamada yerlerini derin öğrenmeyle (CNN) öğrenilen özniteliklere bırakmışlardır. Yine de hızları, az veri gerektirmeleri ve yorumlanabilirlikleri sayesinde gömülü sistemlerde ve klasik boru hatlarında hâlâ kullanılmaktadırlar.
