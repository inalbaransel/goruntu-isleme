#include <opencv2/opencv.hpp>
#include <iostream>
#include <iomanip>
#include <filesystem>
#include <string>

namespace fs = std::filesystem;

// 1000x1000 boyutunda örnek renkli bir test görüntüsü üretir
void ornekRenkliResimOlustur(const std::string& dosyaAdi) {
    const int genislik = 1000;
    const int yukseklik = 1000;
    cv::Mat resim(yukseklik, genislik, CV_8UC3);

    for (int y = 0; y < yukseklik; ++y) {
        for (int x = 0; x < genislik; ++x) {
            // Gradyan ve desenler içeren renkli bir kompozisyon
            uchar b = static_cast<uchar>((x * 255) / genislik);
            uchar g = static_cast<uchar>((y * 255) / yukseklik);
            uchar r = static_cast<uchar>(((x + y) * 255) / (genislik + yukseklik));
            resim.at<cv::Vec3b>(y, x) = cv::Vec3b(b, g, r);
        }
    }

    // Üzerine ayırt edici daireler, dikdörtgen ve açıklama metni ekleyelim
    cv::circle(resim, cv::Point(500, 500), 220, cv::Scalar(0, 255, 255), -1); // Sarı daire
    cv::circle(resim, cv::Point(500, 500), 120, cv::Scalar(255, 0, 0), -1);   // Mavi daire
    cv::rectangle(resim, cv::Point(200, 200), cv::Point(800, 800), cv::Scalar(0, 0, 255), 4); // Kırmızı çerçeve
    cv::putText(resim, "1000x1000 BMP Test GORUNTUSU", cv::Point(140, 515),
                cv::FONT_HERSHEY_SIMPLEX, 1.2, cv::Scalar(255, 255, 255), 3);

    cv::imwrite(dosyaAdi, resim);
    std::cout << "[BILGI] 1000x1000 boyutunda ornek renkli BMP olusturuldu: " << dosyaAdi << std::endl;
}

int main(int argc, char** argv) {
    bool guiGoster = true;
    for (int i = 1; i < argc; ++i) {
        std::string arg = argv[i];
        if (arg == "--no-gui" || arg == "--headless") {
            guiGoster = false;
        }
    }

    const std::string renkliDosya = "renkli_1000x1000.bmp";
    const std::string griDosya = "gri_1000x1000.bmp";

    // 1. Diskte 1000x1000 renkli bmp resmi yoksa otomatik oluştur
    if (!fs::exists(renkliDosya)) {
        ornekRenkliResimOlustur(renkliDosya);
    }

    // 2. Renkli BMP resmini OpenCV kullanarak aç
    cv::Mat renkliResim = cv::imread(renkliDosya, cv::IMREAD_COLOR);
    if (renkliResim.empty()) {
        std::cerr << "[HATA] " << renkliDosya << " dosyasi okunamadi!" << std::endl;
        return -1;
    }

    std::cout << "==========================================================" << std::endl;
    std::cout << "         GORUNTU ISLEME - HAFTA 9: GOREV 2                " << std::endl;
    std::cout << "==========================================================" << std::endl;
    std::cout << "[1] Renkli resim basariyla acildi: " << renkliDosya << std::endl;
    std::cout << "    - Cozunurluk   : " << renkliResim.cols << " x " << renkliResim.rows << " piksel" << std::endl;
    std::cout << "    - Kanal Sayisi : " << renkliResim.channels() << " (Mavi, Yesil, Kirmizi - BGR)" << std::endl;

    // 3. Renkli resmi ekranda göster
    if (guiGoster) {
        cv::namedWindow("1 - Renkli Resim (1000x1000)", cv::WINDOW_AUTOSIZE);
        cv::imshow("1 - Renkli Resim (1000x1000)", renkliResim);
    }

    // 4. Renkli resmi gri tonlu (Grayscale) resme dönüştür
    cv::Mat griResim;
    cv::cvtColor(renkliResim, griResim, cv::COLOR_BGR2GRAY);
    std::cout << "\n[2] Resim gri seviyeye donusturuldu (cv::COLOR_BGR2GRAY)." << std::endl;
    std::cout << "    - Cozunurluk   : " << griResim.cols << " x " << griResim.rows << " piksel" << std::endl;
    std::cout << "    - Kanal Sayisi : " << griResim.channels() << " (Tek Kanal - Parlaklik / Luma)" << std::endl;

    // 5. Gri tonlu resmi BMP formatında diske kaydet
    bool kayit = cv::imwrite(griDosya, griResim);
    if (!kayit) {
        std::cerr << "[HATA] Gri resim kaydedilemedi: " << griDosya << std::endl;
        return -1;
    }
    std::cout << "    - Gri resim kaydedildi: " << griDosya << std::endl;

    // Gri resmi ekranda göster
    if (guiGoster) {
        cv::namedWindow("2 - Gri Tonlu Resim (1000x1000)", cv::WINDOW_AUTOSIZE);
        cv::imshow("2 - Gri Tonlu Resim (1000x1000)", griResim);
    }

    // 6. Resimlerin diskte kapladığı yeri çözünürlük ve kanal sayısı ile kıyasla
    std::uintmax_t renkliBoyut = fs::file_size(renkliDosya);
    std::uintmax_t griBoyut = fs::file_size(griDosya);

    double renkliMB = static_cast<double>(renkliBoyut) / (1024.0 * 1024.0);
    double griMB = static_cast<double>(griBoyut) / (1024.0 * 1024.0);
    double oran = static_cast<double>(renkliBoyut) / static_cast<double>(griBoyut);

    std::cout << "\n==========================================================" << std::endl;
    std::cout << "         DISK VE BELLEK BOYUTU KIYASLAMASI                " << std::endl;
    std::cout << "==========================================================" << std::endl;
    std::cout << std::left << std::setw(24) << "Metrik / Ozellik"
              << std::setw(22) << "Renkli Resim (.bmp)"
              << std::setw(22) << "Gri Resim (.bmp)" << std::endl;
    std::cout << "----------------------------------------------------------" << std::endl;
    std::cout << std::setw(24) << "Format"
              << std::setw(22) << "BMP (24-bit RGB/BGR)"
              << std::setw(22) << "BMP (8-bit Gray)" << std::endl;
    std::cout << std::setw(24) << "Cozunurluk (W x H)"
              << std::setw(22) << "1000 x 1000"
              << std::setw(22) << "1000 x 1000" << std::endl;
    std::cout << std::setw(24) << "Toplam Piksel"
              << std::setw(22) << "1.000.000 piksel"
              << std::setw(22) << "1.000.000 piksel" << std::endl;
    std::cout << std::setw(24) << "Kanal Sayisi"
              << std::setw(22) << "3 Kanal"
              << std::setw(22) << "1 Kanal" << std::endl;
    std::cout << std::setw(24) << "Piksel Basina Bayt"
              << std::setw(22) << "3 Bayt (24 bit)"
              << std::setw(22) << "1 Bayt (8 bit)" << std::endl;
    std::cout << std::setw(24) << "Ham Piksel Verisi"
              << std::setw(22) << "3.000.000 Bayt"
              << std::setw(22) << "1.000.000 Bayt" << std::endl;
    std::cout << std::setw(24) << "Gercek Dosya Boyutu"
              << std::to_string(renkliBoyut) + " Bayt"
              << "       " + std::to_string(griBoyut) + " Bayt" << std::endl;
    std::cout << std::setw(24) << "Boyut (MB)"
              << std::fixed << std::setprecision(3) << renkliMB << " MB"
              << "             " << griMB << " MB" << std::endl;
    std::cout << "----------------------------------------------------------" << std::endl;
    std::cout << "[ANALIZ] Cozunurluk ayni kalirken kanal sayisi 3'ten 1'e dusmustur.\n"
              << "         Buna bagli olarak disk boyutu yaklasik "
              << std::setprecision(2) << oran << " kat azalmistir.\n"
              << "         (Farkin tam 3.00 olmamasinin nedeni, 8-bit BMP dosyasindaki\n"
              << "          1024 baytlik renk paleti tablosudur)." << std::endl;
    std::cout << "==========================================================" << std::endl;

    if (guiGoster) {
        std::cout << "\nPencereleri kapatmak icin ekrandaki resim penceresine tiklayip bir tusa basin..." << std::endl;
        cv::waitKey(0);
        cv::destroyAllWindows();
    }

    return 0;
}
