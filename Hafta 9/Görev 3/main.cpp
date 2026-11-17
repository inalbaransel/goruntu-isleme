#include <opencv2/opencv.hpp>
#include <iostream>
#include <iomanip>
#include <chrono>
#include <filesystem>
#include <string>

namespace fs = std::filesystem;

// 8K UHD (7680x4320, 3 kanal) renkli test BMP görüntüsü oluşturur
void sekizKResimOlustur(const std::string& dosyaAdi) {
    const int genislik = 7680;
    const int yukseklik = 4320;
    std::cout << "[BILGI] 8K (7680x4320) ornek test resmi uretiliyor..." << std::endl;

    cv::Mat resim(yukseklik, genislik, CV_8UC3);

    for (int y = 0; y < yukseklik; ++y) {
        uchar* satir = resim.ptr<uchar>(y);
        for (int x = 0; x < genislik; ++x) {
            satir[x * 3 + 0] = static_cast<uchar>((x * 255) / genislik);                     // Mavi (B)
            satir[x * 3 + 1] = static_cast<uchar>((y * 255) / yukseklik);                    // Yesil (G)
            satir[x * 3 + 2] = static_cast<uchar>(((x + y) * 255) / (genislik + yukseklik)); // Kirmizi (R)
        }
    }

    // Belirgin sekil ve yazilar ekleme
    cv::circle(resim, cv::Point(genislik / 2, yukseklik / 2), 1200, cv::Scalar(0, 255, 255), -1);
    cv::circle(resim, cv::Point(genislik / 2, yukseklik / 2), 600, cv::Scalar(255, 0, 0), -1);
    cv::putText(resim, "8K UHD (7680x4320) TEST GORUNTUSU",
                cv::Point(genislik / 2 - 1600, yukseklik / 2 + 30),
                cv::FONT_HERSHEY_SIMPLEX, 3.5, cv::Scalar(255, 255, 255), 8);

    cv::imwrite(dosyaAdi, resim);
    std::cout << "[BILGI] 8K test resmi kaydedildi: " << dosyaAdi << std::endl;
}

int main(int argc, char** argv) {
    const std::string girisDosya = "resim_8k.bmp";
    const std::string cikisDosya = "resim_8k_duzenlenmis.bmp";

    std::cout << "==========================================================" << std::endl;
    std::cout << "         GORUNTU ISLEME - HAFTA 9: GOREV 3                " << std::endl;
    std::cout << "==========================================================" << std::endl;

    // 1. 8K dosya mevcut degilse olustur
    if (!fs::exists(girisDosya)) {
        sekizKResimOlustur(girisDosya);
    }

    // 2. 8K goruntuyu OpenCV kullanarak ac (imread) - SURE OLCUMUNE DAHIL DEGIL
    std::cout << "\n[ADIM 1] 8K resim diskten aciliyor (cv::imread)..." << std::endl;
    cv::Mat resim = cv::imread(girisDosya, cv::IMREAD_COLOR);

    if (resim.empty()) {
        std::cerr << "[HATA] " << girisDosya << " acilamadi!" << std::endl;
        return -1;
    }

    int genislik = resim.cols;
    int yukseklik = resim.rows;
    int kanalSayisi = resim.channels();
    size_t toplamPiksel = static_cast<size_t>(genislik) * yukseklik;
    size_t toplamKanalDegeri = toplamPiksel * kanalSayisi;

    std::cout << "    - Cozunurluk         : " << genislik << " x " << yukseklik << " (8K UHD)" << std::endl;
    std::cout << "    - Kanal Sayisi       : " << kanalSayisi << " (BGR - 3 Kanal)" << std::endl;
    std::cout << "    - Toplam Piksel      : " << toplamPiksel << " piksel (33.18 Milyon)" << std::endl;
    std::cout << "    - Toplam Islem       : " << toplamKanalDegeri << " kanal degeri (99.53 Milyon bayt)" << std::endl;

    // =========================================================================
    // 3. RESMI DUZENLEME (HER PIKSEL DEGERINI 2'YE BOLME) - HASSAS SURE OLCUMU
    // =========================================================================
    std::cout << "\n[ADIM 2] Resmi duzenleme islemi (her piksel / 2) basliyor..." << std::endl;

    // A) Standart Isaretci (Pointer) Yontemi ile Duzenleme ve Ana Sure Olcumu
    cv::Mat duzenlenenResim = resim.clone();

    auto baslangic = std::chrono::high_resolution_clock::now();

    if (duzenlenenResim.isContinuous()) {
        uchar* p = duzenlenenResim.data;
        for (size_t i = 0; i < toplamKanalDegeri; ++i) {
            p[i] = p[i] / 2;
        }
    } else {
        for (int y = 0; y < yukseklik; ++y) {
            uchar* satir = duzenlenenResim.ptr<uchar>(y);
            for (int x = 0; x < genislik * kanalSayisi; ++x) {
                satir[x] = satir[x] / 2;
            }
        }
    }

    auto bitis = std::chrono::high_resolution_clock::now();
    // =========================================================================
    // SURE OLCUMU BITISI
    // =========================================================================

    std::chrono::duration<double, std::milli> sureMilli = bitis - baslangic;
    std::chrono::duration<double, std::micro> sureMikro = bitis - baslangic;
    std::chrono::duration<double, std::nano> sureNano = bitis - baslangic;
    double sureSaniye = std::chrono::duration<double>(bitis - baslangic).count();

    std::cout << "    [V] Duzenleme basariyla tamamlandi." << std::endl;
    std::cout << "\n==========================================================" << std::endl;
    std::cout << "         HASSAS SURE OLCUMU (YALNIZCA DUZENLEME)          " << std::endl;
    std::cout << "==========================================================" << std::endl;
    std::cout << std::fixed << std::setprecision(4);
    std::cout << "  - Gecen Sure (Milisaniye) : " << sureMilli.count() << " ms" << std::endl;
    std::cout << "  - Gecen Sure (Mikrosaniye): " << sureMikro.count() << " us" << std::endl;
    std::cout << "  - Gecen Sure (Saniye)     : " << sureSaniye << " s" << std::endl;
    std::cout << "  - Piksel Basina Islem     : " << (sureNano.count() / toplamPiksel) << " ns / piksel" << std::endl;
    std::cout << "  - Kanal Basina Islem      : " << (sureNano.count() / toplamKanalDegeri) << " ns / kanal" << std::endl;
    std::cout << "==========================================================" << std::endl;

    // B) Farklı Piksel Erişim Yöntemlerinin Karşılaştırmalı Benchmark Analizi
    std::cout << "\n[EK ANALIZ] Farkli Piksel Erisim Yontemleri Karsilastirmasi:" << std::endl;

    // Yöntem 1: Satır İşaretçisi (ptr<uchar>)
    cv::Mat testPtr = resim.clone();
    auto t1 = std::chrono::high_resolution_clock::now();
    for (int y = 0; y < yukseklik; ++y) {
        uchar* row = testPtr.ptr<uchar>(y);
        for (int i = 0; i < genislik * 3; ++i) {
            row[i] /= 2;
        }
    }
    auto t2 = std::chrono::high_resolution_clock::now();
    double ms_ptr = std::chrono::duration<double, std::milli>(t2 - t1).count();

    // Yöntem 2: OpenCV Vektörel Matris Operatörü (resim /= 2)
    cv::Mat testMat = resim.clone();
    auto t3 = std::chrono::high_resolution_clock::now();
    testMat /= 2;
    auto t4 = std::chrono::high_resolution_clock::now();
    double ms_mat = std::chrono::duration<double, std::milli>(t4 - t3).count();

    // Yöntem 3: Klasik at<cv::Vec3b>(y, x)
    cv::Mat testAt = resim.clone();
    auto t5 = std::chrono::high_resolution_clock::now();
    for (int y = 0; y < yukseklik; ++y) {
        for (int x = 0; x < genislik; ++x) {
            cv::Vec3b& px = testAt.at<cv::Vec3b>(y, x);
            px[0] /= 2;
            px[1] /= 2;
            px[2] /= 2;
        }
    }
    auto t6 = std::chrono::high_resolution_clock::now();
    double ms_at = std::chrono::duration<double, std::milli>(t6 - t5).count();

    std::cout << std::left << std::setw(38) << "  Erisim Yontemi" << std::setw(16) << "Sure (ms)" << std::endl;
    std::cout << "  --------------------------------------------------------" << std::endl;
    std::cout << std::setw(38) << "  1. Surekli Pointer (data ptr)" << std::setw(16) << sureMilli.count() << " ms" << std::endl;
    std::cout << std::setw(38) << "  2. Satir Isaretcisi (ptr<uchar>)" << std::setw(16) << ms_ptr << " ms" << std::endl;
    std::cout << std::setw(38) << "  3. OpenCV Vektorel (resim /= 2)" << std::setw(16) << ms_mat << " ms" << std::endl;
    std::cout << std::setw(38) << "  4. Klasik Piksel (at<cv::Vec3b>)" << std::setw(16) << ms_at << " ms" << std::endl;
    std::cout << "==========================================================" << std::endl;

    // 4. Duzenlenmis resmi BMP olarak diske kaydet (imwrite) - SURE OLCUMUNE DAHIL DEGIL
    std::cout << "\n[ADIM 3] Duzenlenmis 8K resim diske kaydediliyor (cv::imwrite)..." << std::endl;
    bool kayit = cv::imwrite(cikisDosya, duzenlenenResim);
    if (!kayit) {
        std::cerr << "[HATA] Duzenlenmis resim kaydedilemedi: " << cikisDosya << std::endl;
        return -1;
    }
    std::cout << "    - Duzenlenmis resim kaydedildi: " << cikisDosya << std::endl;

    std::uintmax_t girisBoyut = fs::file_size(girisDosya);
    std::uintmax_t cikisBoyut = fs::file_size(cikisDosya);

    std::cout << "\n[BILGI] Diskteki Dosya Boyutlari:" << std::endl;
    std::cout << "  - Orijinal 8K Resim    : " << girisBoyut << " Bayt ("
              << std::setprecision(2) << (double)girisBoyut / (1024.0 * 1024.0) << " MB)" << std::endl;
    std::cout << "  - Duzenlenmis 8K Resim : " << cikisBoyut << " Bayt ("
              << (double)cikisBoyut / (1024.0 * 1024.0) << " MB)" << std::endl;
    std::cout << "==========================================================" << std::endl;

    return 0;
}
