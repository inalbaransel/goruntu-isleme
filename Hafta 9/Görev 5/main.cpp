#include <opencv2/opencv.hpp>
#include <iostream>
#include <iomanip>
#include <filesystem>
#include <algorithm>
#include <cmath>

namespace fs = std::filesystem;

// Örnek insan teni ve arka plan içeren sentetik bir test resmi üretir (eğer resim bulunamazsa)
void ornekTenResmiOlustur(const std::string& dosyaAdi) {
    const int genislik = 512;
    const int yukseklik = 512;
    cv::Mat resim(yukseklik, genislik, CV_8UC3, cv::Scalar(180, 120, 70)); // Arka plan

    // Yüz (Ten rengi BGR: ~ (140, 175, 225))
    cv::ellipse(resim, cv::Point(256, 256), cv::Size(120, 160), 0, 0, 360, cv::Scalar(140, 175, 225), -1);

    // Boyun ve omuzlar (Ten)
    cv::rectangle(resim, cv::Rect(206, 400, 100, 80), cv::Scalar(135, 170, 220), -1);

    // Gözler (Mavi / Beyaz)
    cv::circle(resim, cv::Point(210, 230), 18, cv::Scalar(255, 255, 255), -1);
    cv::circle(resim, cv::Point(302, 230), 18, cv::Scalar(255, 255, 255), -1);
    cv::circle(resim, cv::Point(210, 230), 8, cv::Scalar(220, 50, 30), -1);
    cv::circle(resim, cv::Point(302, 230), 8, cv::Scalar(220, 50, 30), -1);

    // Saç (Siyah / Koyu Kahve)
    cv::ellipse(resim, cv::Point(256, 150), cv::Size(130, 80), 0, 180, 360, cv::Scalar(30, 30, 40), -1);

    // Giysi (Yeşil)
    cv::rectangle(resim, cv::Rect(100, 470, 312, 42), cv::Scalar(40, 160, 50), -1);

    // Gölgeli bölge (yüzün sağında gölge)
    cv::ellipse(resim, cv::Point(320, 280), cv::Size(40, 70), 0, 0, 360, cv::Scalar(90, 115, 150), -1);

    cv::imwrite(dosyaAdi, resim);
    std::cout << "[BILGI] Ornek ten/yuz resmi olusturuldu: " << dosyaAdi << std::endl;
}

int main(int argc, char** argv) {
    bool guiGoster = true;
    for (int i = 1; i < argc; ++i) {
        std::string arg = argv[i];
        if (arg == "--no-gui" || arg == "--headless") {
            guiGoster = false;
        }
    }

    std::string girisDosya = "insan.bmp";

    // Dosya yoksa Hafta 2'deki goruntu.jpg'yi kontrol et veya yeni üret
    if (!fs::exists(girisDosya)) {
        if (fs::exists("../../Hafta 2/goruntu.jpg")) {
            cv::Mat tmp = cv::imread("../../Hafta 2/goruntu.jpg", cv::IMREAD_COLOR);
            if (!tmp.empty()) {
                cv::imwrite(girisDosya, tmp);
            }
        } else if (fs::exists("../goruntu.jpg")) {
            cv::Mat tmp = cv::imread("../goruntu.jpg", cv::IMREAD_COLOR);
            if (!tmp.empty()) {
                cv::imwrite(girisDosya, tmp);
            }
        } else {
            ornekTenResmiOlustur(girisDosya);
        }
    }

    // 1. Resmi OpenCV ile aç
    cv::Mat resimOrijinal = cv::imread(girisDosya, cv::IMREAD_COLOR);
    if (resimOrijinal.empty()) {
        std::cerr << "[HATA] " << girisDosya << " acilamadi!" << std::endl;
        return -1;
    }

    const int genislik = resimOrijinal.cols;
    const int yukseklik = resimOrijinal.rows;
    const size_t toplamPiksel = static_cast<size_t>(genislik) * yukseklik;

    std::cout << "==========================================================" << std::endl;
    std::cout << "         GORUNTU ISLEME - HAFTA 9: GOREV 5                " << std::endl;
    std::cout << "           INSAN TENI TESPITI VE MASKELENMESI             " << std::endl;
    std::cout << "==========================================================" << std::endl;
    std::cout << "[1] Goruntu acildi: " << girisDosya << " (" << genislik << "x" << yukseklik << ")" << std::endl;

    // Tam kırmızı renk (BGR: Mavi=0, Yeşil=0, Kırmızı=255)
    const cv::Vec3b tamKirmizi(0, 0, 255);

    // =========================================================================
    // 2. YÖNTEM 1: RGB RENK UZAYINDA TEN TESPİTİ
    // =========================================================================
    // Literatürde kabul gören standart RGB ten rengi kural kümesi (Peer et al. / Kovac et al.):
    // R > 95, G > 40, B > 20
    // max(R,G,B) - min(R,G,B) > 15
    // |R - G| > 15
    // R > G ve R > B
    cv::Mat resimRGB = resimOrijinal.clone();
    cv::Mat maskeRGB = cv::Mat::zeros(yukseklik, genislik, CV_8UC1);
    size_t tenPikselRGB = 0;

    for (int y = 0; y < yukseklik; ++y) {
        for (int x = 0; x < genislik; ++x) {
            cv::Vec3b piksel = resimOrijinal.at<cv::Vec3b>(y, x);
            uchar b = piksel[0];
            uchar g = piksel[1];
            uchar r = piksel[2];

            uchar maxVal = std::max({r, g, b});
            uchar minVal = std::min({r, g, b});

            bool tenMi = (r > 95) && (g > 40) && (b > 20) &&
                         ((maxVal - minVal) > 15) &&
                         (std::abs(r - g) > 15) &&
                         (r > g) && (r > b);

            if (tenMi) {
                maskeRGB.at<uchar>(y, x) = 255;
                tenPikselRGB++;
            } else {
                // Ten olmayan bölgeler TAM KIRMIZI yapılır
                resimRGB.at<cv::Vec3b>(y, x) = tamKirmizi;
            }
        }
    }

    cv::imwrite("ten_rgb.bmp", resimRGB);
    std::cout << "\n[2] RGB Ten Tespiti Tamamlandi:" << std::endl;
    std::cout << "    - Ten tespit edilen piksel sayisi : " << tenPikselRGB
              << " (%" << std::fixed << std::setprecision(2)
              << (100.0 * tenPikselRGB / toplamPiksel) << ")" << std::endl;
    std::cout << "    - Kaydedilen dosya                : ten_rgb.bmp" << std::endl;

    // =========================================================================
    // 3. YÖNTEM 2: YCbCr RENK UZAYINDA TEN TESPİTİ (DAHA UYGUN RENK UZAYI)
    // =========================================================================
    // Neden YCbCr?
    // Parlaklık (Y) ile renk farkı (Cb, Cr) ayrılmıştır. İnsan ten rengi pigmenti (melanin),
    // ırk ve ten tonundan bağımsız olarak Cb-Cr düzleminde dar ve kararlı bir elipste toplanır:
    // Standart kabul gören aralık (Chai & Ngan, 1999):
    // 77 <= Cb <= 127
    // 133 <= Cr <= 173
    // (OpenCV COLOR_BGR2YCrCb sırasında: Kanal 0: Y, Kanal 1: Cr, Kanal 2: Cb)
    cv::Mat resimYCrCb;
    cv::cvtColor(resimOrijinal, resimYCrCb, cv::COLOR_BGR2YCrCb);

    cv::Mat resimYCbCrSonuc = resimOrijinal.clone();
    cv::Mat maskeYCbCr = cv::Mat::zeros(yukseklik, genislik, CV_8UC1);
    size_t tenPikselYCbCr = 0;

    for (int y = 0; y < yukseklik; ++y) {
        for (int x = 0; x < genislik; ++x) {
            cv::Vec3b ycrcb = resimYCrCb.at<cv::Vec3b>(y, x);
            uchar Y_val  = ycrcb[0];
            uchar Cr_val = ycrcb[1];
            uchar Cb_val = ycrcb[2];

            // Ten rengi eşikleme kuralları
            bool tenMi = (Cr_val >= 133 && Cr_val <= 173) &&
                         (Cb_val >= 77  && Cb_val <= 127) &&
                         (Y_val >= 50); // Çok karanlık gölgeleri ayıkla

            if (tenMi) {
                maskeYCbCr.at<uchar>(y, x) = 255;
                tenPikselYCbCr++;
            } else {
                // Ten olmayan bölgeler TAM KIRMIZI yapılır
                resimYCbCrSonuc.at<cv::Vec3b>(y, x) = tamKirmizi;
            }
        }
    }

    cv::imwrite("ten_ycrcb.bmp", resimYCbCrSonuc);
    std::cout << "\n[3] YCbCr (Daha Uygun Uzay) Ten Tespiti Tamamlandi:" << std::endl;
    std::cout << "    - Ten tespit edilen piksel sayisi : " << tenPikselYCbCr
              << " (%" << (100.0 * tenPikselYCbCr / toplamPiksel) << ")" << std::endl;
    std::cout << "    - Kaydedilen dosya                : ten_ycrcb.bmp" << std::endl;

    // =========================================================================
    // 4. YÖNTEM 3: HSV RENK UZAYINDA TEN TESPİTİ (ALTERNATİF KIYASLAMA)
    // =========================================================================
    // Hue: 0 - 25, Saturation: 40 - 255, Value: 50 - 255
    cv::Mat resimHsv;
    cv::cvtColor(resimOrijinal, resimHsv, cv::COLOR_BGR2HSV);
    cv::Mat resimHsvSonuc = resimOrijinal.clone();
    size_t tenPikselHSV = 0;

    for (int y = 0; y < yukseklik; ++y) {
        for (int x = 0; x < genislik; ++x) {
            cv::Vec3b hsv = resimHsv.at<cv::Vec3b>(y, x);
            uchar h = hsv[0];
            uchar s = hsv[1];
            uchar v = hsv[2];

            bool tenMi = (h >= 0 && h <= 25) && (s >= 40 && s <= 170) && (v >= 50);

            if (tenMi) {
                tenPikselHSV++;
            } else {
                resimHsvSonuc.at<cv::Vec3b>(y, x) = tamKirmizi;
            }
        }
    }
    cv::imwrite("ten_hsv.bmp", resimHsvSonuc);

    // =========================================================================
    // 5. YAN YANA KARŞILAŞTIRMA PANOSU OLUŞTURMA
    // =========================================================================
    cv::Mat karsilastirma;
    cv::Mat panel1 = resimOrijinal.clone();
    cv::Mat panel2 = resimRGB.clone();
    cv::Mat panel3 = resimYCbCrSonuc.clone();

    // Üzerlerine etiket metinleri ekleyelim
    cv::putText(panel1, "Orijinal Resim", cv::Point(20, 40),
                cv::FONT_HERSHEY_SIMPLEX, 0.9, cv::Scalar(0, 255, 0), 2);
    cv::putText(panel2, "RGB Ten Tespiti", cv::Point(20, 40),
                cv::FONT_HERSHEY_SIMPLEX, 0.9, cv::Scalar(0, 255, 0), 2);
    cv::putText(panel3, "YCbCr Ten Tespiti", cv::Point(20, 40),
                cv::FONT_HERSHEY_SIMPLEX, 0.9, cv::Scalar(0, 255, 0), 2);

    std::vector<cv::Mat> paneller = {panel1, panel2, panel3};
    cv::hconcat(paneller, karsilastirma);
    cv::imwrite("karsilastirma.png", karsilastirma);
    cv::imwrite("karsilastirma.bmp", karsilastirma);
    std::cout << "\n[4] Karsilastirma panosu olusturuldu : karsilastirma.bmp / .png" << std::endl;

    // 6. Ekranda Gösterme
    if (guiGoster) {
        cv::namedWindow("Karsilastirma: Orijinal | RGB Ten | YCbCr Ten", cv::WINDOW_NORMAL);
        cv::resizeWindow("Karsilastirma: Orijinal | RGB Ten | YCbCr Ten", 1200, 400);
        cv::imshow("Karsilastirma: Orijinal | RGB Ten | YCbCr Ten", karsilastirma);
        std::cout << "\nPencereleri kapatmak icin bir tusa basin..." << std::endl;
        cv::waitKey(0);
        cv::destroyAllWindows();
    }

    std::cout << "\n==========================================================" << std::endl;
    std::cout << "         RENK UZAYI KIYASLAMA DEGERLENDIRMESI             " << std::endl;
    std::cout << "==========================================================" << std::endl;
    std::cout << "1. RGB KISITI: RGB uzayinda aydinlatma siddeti ve renk birbiriyle\n"
              << "   dogrudan baglantilidir (korelasyonludur). Isik dustugunde veya\n"
              << "   golge olustugunda R, G ve B degerleri ayni anda duser ve kural\n"
              << "   kumeleri golgedeki ten bolgelerini kacirir veya ten disi\n"
              << "   parlak nesneleri ten zanneder.\n\n"
              << "2. YCbCr USTUNLUGU: Parlaklik (Y) ayrilmistir. Ten rengi kumesi\n"
              << "   yalnizca krominans (Cb ve Cr) bilesenlerinde dar ve aydinlatmadan\n"
              << "   bagimsiz kume olusturur. Bu sayede golgeli ve parlamali alanlarda\n"
              << "   RGB'ye gore belirgin sekilde daha dogru ve puruzsuz ten tespiti yapar." << std::endl;
    std::cout << "==========================================================" << std::endl;

    return 0;
}
