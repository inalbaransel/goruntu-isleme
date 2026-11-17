#include <opencv2/opencv.hpp>
#include <iostream>
#include <cmath>
#include <filesystem>
#include <vector>

namespace fs = std::filesystem;

// Zengin renkler ve geçişler içeren örnek bir renkli test BMP görüntüsü üretir
void ornekRenkliResimOlustur(const std::string& dosyaAdi) {
    const int genislik = 800;
    const int yukseklik = 600;
    cv::Mat resim(yukseklik, genislik, CV_8UC3, cv::Scalar(0, 0, 0));

    // Renk gradyanı
    for (int y = 0; y < yukseklik; ++y) {
        uchar* satir = resim.ptr<uchar>(y);
        for (int x = 0; x < genislik; ++x) {
            satir[x * 3 + 0] = static_cast<uchar>((x * 255) / genislik);                     // Mavi
            satir[x * 3 + 1] = static_cast<uchar>((y * 255) / yukseklik);                    // Yeşil
            satir[x * 3 + 2] = static_cast<uchar>(((x + y) * 255) / (genislik + yukseklik)); // Kırmızı
        }
    }

    // Temel renk blokları ekleyelim (Kırmızı, Yeşil, Mavi, Sarı, Camgöbeği, Eflatun)
    cv::rectangle(resim, cv::Rect(50,  50, 100, 100), cv::Scalar(0, 0, 255), -1);   // Kırmızı
    cv::rectangle(resim, cv::Rect(170, 50, 100, 100), cv::Scalar(0, 255, 0), -1);   // Yeşil
    cv::rectangle(resim, cv::Rect(290, 50, 100, 100), cv::Scalar(255, 0, 0), -1);   // Mavi
    cv::rectangle(resim, cv::Rect(410, 50, 100, 100), cv::Scalar(0, 255, 255), -1); // Sarı
    cv::rectangle(resim, cv::Rect(530, 50, 100, 100), cv::Scalar(255, 255, 0), -1); // Cyan
    cv::rectangle(resim, cv::Rect(650, 50, 100, 100), cv::Scalar(255, 0, 255), -1); // Magenta

    // Merkezde daireler ve açıklayıcı metin
    cv::circle(resim, cv::Point(400, 380), 120, cv::Scalar(255, 255, 255), -1);
    cv::circle(resim, cv::Point(400, 380), 80, cv::Scalar(0, 165, 255), -1); // Turuncu
    cv::putText(resim, "RENK UZAYI TESTI", cv::Point(230, 390),
                cv::FONT_HERSHEY_SIMPLEX, 1.0, cv::Scalar(0, 0, 0), 2);

    cv::imwrite(dosyaAdi, resim);
    std::cout << "[BILGI] Test resmi olusturuldu: " << dosyaAdi << std::endl;
}

// BGR görüntüsünü matematiksel formüllerle HSI (Hue, Saturation, Intensity) uzayına dönüştürür
cv::Mat bgrToHsi(const cv::Mat& bgrImg) {
    cv::Mat hsiImg(bgrImg.rows, bgrImg.cols, CV_8UC3);

    for (int y = 0; y < bgrImg.rows; ++y) {
        const cv::Vec3b* bgrSatir = bgrImg.ptr<cv::Vec3b>(y);
        cv::Vec3b* hsiSatir = hsiImg.ptr<cv::Vec3b>(y);

        for (int x = 0; x < bgrImg.cols; ++x) {
            double b = bgrSatir[x][0] / 255.0;
            double g = bgrSatir[x][1] / 255.0;
            double r = bgrSatir[x][2] / 255.0;

            // 1. Intensity (Yoğunluk / Parlaklık)
            double I = (r + g + b) / 3.0;

            // 2. Saturation (Doygunluk)
            double S = 0.0;
            double minVal = std::min({r, g, b});
            double toplam = r + g + b;
            if (toplam > 1e-6) {
                S = 1.0 - (3.0 / toplam) * minVal;
            }

            // 3. Hue (Ton)
            double H = 0.0;
            double pay = 0.5 * ((r - g) + (r - b));
            double payda = std::sqrt((r - g) * (r - g) + (r - b) * (g - b));

            if (payda > 1e-6) {
                double theta = std::acos(std::clamp(pay / payda, -1.0, 1.0)); // radyan
                double thetaDeg = theta * 180.0 / CV_PI;                       // derece
                if (b > g) {
                    H = 360.0 - thetaDeg;
                } else {
                    H = thetaDeg;
                }
            } else {
                H = 0.0;
            }

            // 8-bit BMP için [0, 255] aralığına ölçekleme:
            // H: [0, 360] -> [0, 255]
            // S: [0, 1]   -> [0, 255]
            // I: [0, 1]   -> [0, 255]
            uchar hByte = static_cast<uchar>(std::round((H / 360.0) * 255.0));
            uchar sByte = static_cast<uchar>(std::round(S * 255.0));
            uchar iByte = static_cast<uchar>(std::round(I * 255.0));

            // OpenCV BGR sırasına uygun saklama: Kanal 0: H, Kanal 1: S, Kanal 2: I
            hsiSatir[x] = cv::Vec3b(hByte, sByte, iByte);
        }
    }

    return hsiImg;
}

int main(int argc, char** argv) {
    const std::string girisDosya = "orijinal_rgb.bmp";
    const std::string hsvDosya   = "renk_hsv.bmp";
    const std::string hsiDosya   = "renk_hsi.bmp";
    const std::string yuvDosya   = "renk_yuv.bmp";
    const std::string labDosya   = "renk_lab.bmp";

    std::cout << "==========================================================" << std::endl;
    std::cout << "         GORUNTU ISLEME - HAFTA 9: GOREV 4                " << std::endl;
    std::cout << "==========================================================" << std::endl;

    // 1. Orijinal renkli BMP resmi yoksa oluştur
    if (!fs::exists(girisDosya)) {
        ornekRenkliResimOlustur(girisDosya);
    }

    // 2. RGB (BGR) renk uzayında BMP görüntüsünü aç
    std::cout << "[ADIM 1] Orijinal BMP resmi aciliyor: " << girisDosya << std::endl;
    cv::Mat resimBgr = cv::imread(girisDosya, cv::IMREAD_COLOR);
    if (resimBgr.empty()) {
        std::cerr << "[HATA] " << girisDosya << " acilamadi!" << std::endl;
        return -1;
    }

    std::cout << "    - Cozunurluk : " << resimBgr.cols << " x " << resimBgr.rows << std::endl;
    std::cout << "    - Kanal      : " << resimBgr.channels() << " (RGB / BGR)" << std::endl;

    // 3. Farklı Renk Uzaylarına Dönüştürme
    std::cout << "\n[ADIM 2] Renk uzayi donusumleri gerceklestiriliyor..." << std::endl;

    // 3.1. HSV Dönüşümü
    cv::Mat resimHsv;
    cv::cvtColor(resimBgr, resimHsv, cv::COLOR_BGR2HSV);
    cv::imwrite(hsvDosya, resimHsv);
    std::cout << "    [1] HSV donusumu tamamlandi  -> " << hsvDosya << std::endl;

    // 3.2. HSI Dönüşümü (Matematiksel Algoritma ile)
    cv::Mat resimHsi = bgrToHsi(resimBgr);
    cv::imwrite(hsiDosya, resimHsi);
    std::cout << "    [2] HSI donusumu tamamlandi  -> " << hsiDosya << std::endl;

    // 3.3. YUV Dönüşümü
    cv::Mat resimYuv;
    cv::cvtColor(resimBgr, resimYuv, cv::COLOR_BGR2YUV);
    cv::imwrite(yuvDosya, resimYuv);
    std::cout << "    [3] YUV donusumu tamamlandi  -> " << yuvDosya << std::endl;

    // 3.4. CIE L*a*b* Dönüşümü
    cv::Mat resimLab;
    cv::cvtColor(resimBgr, resimLab, cv::COLOR_BGR2Lab);
    cv::imwrite(labDosya, resimLab);
    std::cout << "    [4] CIE Lab donusumu tamamlandi -> " << labDosya << std::endl;

    // 4. Dönüştürülen Resimlerin Dosya Boyutlarını Kontrol Etme
    std::cout << "\n==========================================================" << std::endl;
    std::cout << "              KAYDEDILEN DOSYALARIN LISTESI               " << std::endl;
    std::cout << "==========================================================" << std::endl;
    std::cout << std::left << std::setw(25) << "Dosya Adi"
              << std::setw(15) << "Renk Uzayi"
              << std::setw(18) << "Diskteki Boyut" << std::endl;
    std::cout << "----------------------------------------------------------" << std::endl;

    auto dosyaYazdir = [](const std::string& dosya, const std::string& uzay) {
        if (fs::exists(dosya)) {
            std::cout << std::setw(25) << dosya
                      << std::setw(15) << uzay
                      << fs::file_size(dosya) << " Bayt" << std::endl;
        }
    };

    dosyaYazdir(girisDosya, "RGB (BGR)");
    dosyaYazdir(hsvDosya,   "HSV");
    dosyaYazdir(hsiDosya,   "HSI");
    dosyaYazdir(yuvDosya,   "YUV");
    dosyaYazdir(labDosya,   "CIE Lab");
    std::cout << "==========================================================" << std::endl;

    return 0;
}
