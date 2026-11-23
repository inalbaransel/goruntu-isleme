// Hafta 10 - Görev 3: SAD / SSD / ZNCC blok benzerlik ölçütleri (C++, fonksiyon pointer)
//
// Üç ölçüt AYNI parametre sayısı ve türleriyle yazılmıştır:
//     double olcut(const cv::Mat& sol, const cv::Mat& sag, int x, int y, int d, int r)
// Böylece blok eşleştirme fonksiyonu, hangi ölçütü kullanacağını bir fonksiyon
// pointer'ı (BenzerlikFn) olarak parametre alır. Hepsi MALİYET döndürür
// (küçük = daha benzer); ZNCC için maliyet = 1 - ZNCC.

#include <opencv2/opencv.hpp>
#include <chrono>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <limits>
#include <random>
#include <string>
#include <vector>

constexpr int MAKS_FARK = 32;
constexpr int BLOK = 11;
constexpr double SONSUZ = std::numeric_limits<double>::infinity();

// ---------------------------------------------------------------------------
// Fonksiyon pointer tipi
//   sol, sag : CV_64F gri resimler
//   (x, y)   : sol resimdeki blok merkezi
//   d        : fark (sağ resimde blok merkezi x - d)
//   r        : blok yarıçapı (blok = 2r + 1)
// ---------------------------------------------------------------------------
typedef double (*BenzerlikFn)(const cv::Mat&, const cv::Mat&, int, int, int, int);

// Sum of Absolute Differences:  Σ |a - b|
double sad(const cv::Mat& sol, const cv::Mat& sag, int x, int y, int d, int r) {
    double toplam = 0.0;
    for (int i = -r; i <= r; ++i) {
        const double* a = sol.ptr<double>(y + i);
        const double* b = sag.ptr<double>(y + i);
        for (int j = -r; j <= r; ++j)
            toplam += std::abs(a[x + j] - b[x - d + j]);
    }
    return toplam;
}

// Sum of Squared Differences:  Σ (a - b)²
double ssd(const cv::Mat& sol, const cv::Mat& sag, int x, int y, int d, int r) {
    double toplam = 0.0;
    for (int i = -r; i <= r; ++i) {
        const double* a = sol.ptr<double>(y + i);
        const double* b = sag.ptr<double>(y + i);
        for (int j = -r; j <= r; ++j) {
            double f = a[x + j] - b[x - d + j];
            toplam += f * f;
        }
    }
    return toplam;
}

// Zero-mean Normalized Cross Correlation, maliyet olarak 1 - ZNCC
// ZNCC = Σ(a-ā)(b-b̄) / sqrt(Σ(a-ā)² Σ(b-b̄)²)
double zncc(const cv::Mat& sol, const cv::Mat& sag, int x, int y, int d, int r) {
    const int n = (2 * r + 1) * (2 * r + 1);
    double sA = 0, sB = 0, sAA = 0, sBB = 0, sAB = 0;
    for (int i = -r; i <= r; ++i) {
        const double* a = sol.ptr<double>(y + i);
        const double* b = sag.ptr<double>(y + i);
        for (int j = -r; j <= r; ++j) {
            double p = a[x + j], q = b[x - d + j];
            sA += p; sB += q; sAA += p * p; sBB += q * q; sAB += p * q;
        }
    }
    double kov = sAB - sA * sB / n;
    double varA = sAA - sA * sA / n;
    double varB = sBB - sB * sB / n;
    double payda = std::sqrt(std::max(varA, 0.0) * std::max(varB, 0.0));
    if (payda < 1e-6 * n) return SONSUZ;   // düz blok: korelasyon tanımsız
    return 1.0 - kov / payda;
}

// ---------------------------------------------------------------------------
// Blok eşleştirme: ölçüt fonksiyon pointer'ı ile verilir.
// yon = +1 : referans sol, sağda x-d aranır;  yon = -1 : referans sağ, solda x+d aranır.
// ---------------------------------------------------------------------------
cv::Mat tekYonEslestir(const cv::Mat& ref, const cv::Mat& hedef, BenzerlikFn olcut,
                       int yon, int maksFark, int blok) {
    const int r = blok / 2, h = ref.rows, w = ref.cols;
    cv::Mat fark(h, w, CV_32S, cv::Scalar(-1));
    for (int y = r; y < h - r; ++y) {
        for (int x = r; x < w - r; ++x) {
            double enIyi = SONSUZ;
            int enIyiD = -1;
            for (int d = 0; d < maksFark; ++d) {
                int xh = x - yon * d;                      // hedefteki blok merkezi
                if (xh - r < 0 || xh + r >= w) break;      // blok resim dışına taştı
                // ölçüt fonksiyonu sol/sağ sırası ile çağrılır; yon=-1'de rolleri değiştir
                double m = (yon > 0) ? olcut(ref, hedef, x, y, d, r)
                                     : olcut(ref, hedef, x, y, -d, r);
                if (m < enIyi) { enIyi = m; enIyiD = d; }
            }
            fark.at<int>(y, x) = enIyiD;
        }
    }
    return fark;
}

cv::Mat blokEslestir(const cv::Mat& sol, const cv::Mat& sag, BenzerlikFn olcut,
                     int maksFark = MAKS_FARK, int blok = BLOK, int lrTolerans = 1) {
    const int r = blok / 2, w = sol.cols;
    cv::Mat dSol = tekYonEslestir(sol, sag, olcut, +1, maksFark, blok);
    cv::Mat dSag = tekYonEslestir(sag, sol, olcut, -1, maksFark, blok);
    cv::Mat sonuc(sol.size(), CV_32F, cv::Scalar(-1));
    for (int y = 0; y < sol.rows; ++y) {
        for (int x = r + maksFark - 1; x < w - r; ++x) {   // sol kenar şeridi hesaplanamaz
            int d = dSol.at<int>(y, x);
            if (d < 0) continue;
            int d2 = dSag.at<int>(y, x - d);
            if (d2 >= 0 && std::abs(d - d2) <= lrTolerans)   // sol-sağ tutarlılık
                sonuc.at<float>(y, x) = static_cast<float>(d);
        }
    }
    return sonuc;
}

// ---------------------------------------------------------------------------
cv::Mat renklendir(const cv::Mat& fark, float dmin = 8, float dmax = 31) {
    cv::Mat o;
    cv::Mat(fark - dmin).convertTo(o, CV_8U, 255.0 / (dmax - dmin));
    cv::Mat r;
    cv::applyColorMap(o, r, cv::COLORMAP_JET);
    r.setTo(cv::Scalar(0, 0, 0), fark < 0);
    return r;
}

std::string kucukHarf(std::string s) {
    for (char& c : s) c = static_cast<char>(std::tolower(static_cast<unsigned char>(c)));
    return s;
}

void etiket(cv::Mat& img, const std::string& yazi) {
    cv::rectangle(img, {0, 0}, {img.cols, 22}, cv::Scalar(0, 0, 0), -1);
    cv::putText(img, yazi, {5, 16}, cv::FONT_HERSHEY_SIMPLEX, 0.5, cv::Scalar(255, 255, 255), 1);
}

int main(int argc, char** argv) {
    std::string klasor = (argc > 1) ? argv[1] : ".";
    cv::Mat solRenkli = cv::imread(klasor + "/scene1.row3.col1.ppm");
    cv::Mat sagRenkli = cv::imread(klasor + "/scene1.row3.col3.ppm");
    if (solRenkli.empty() || sagRenkli.empty()) {
        std::cerr << "Resimler okunamadi. Kullanim: ./gorev3 <ppm klasoru>\n";
        return 1;
    }
    cv::Mat solGri, sagGri, sol, sag;
    cv::cvtColor(solRenkli, solGri, cv::COLOR_BGR2GRAY);
    cv::cvtColor(sagRenkli, sagGri, cv::COLOR_BGR2GRAY);
    solGri.convertTo(sol, CV_64F);
    sagGri.convertTo(sag, CV_64F);

    std::cout << std::string(66, '=') << "\n"
              << "  GORUNTU ISLEME - HAFTA 10: GOREV 3 (C++, fonksiyon pointer)\n"
              << std::string(66, '=') << "\n"
              << "Blok: " << BLOK << "x" << BLOK << ", aranan fark: 0.." << MAKS_FARK - 1 << "\n";

    // Fonksiyon pointer tablosu
    struct Olcut { const char* ad; BenzerlikFn fn; };
    const Olcut olcutler[] = {{"SAD", &sad}, {"SSD", &ssd}, {"ZNCC", &zncc}};

    // Yaklaşık referans: OpenCV SGBM (orijinal resimler)
    auto sgbm = cv::StereoSGBM::create(0, MAKS_FARK, 9, 8 * 3 * 81, 32 * 3 * 81, 1, 0, 10, 100, 2,
                                       cv::StereoSGBM::MODE_SGBM_3WAY);
    cv::Mat ref16, ref;
    sgbm->compute(solRenkli, sagRenkli, ref16);
    ref16.convertTo(ref, CV_32F, 1.0 / 16);
    cv::Mat refGecerli = ref > 0;
    const int refSayi = cv::countNonZero(refGecerli);

    // Test senaryoları (yalnızca sağ resim değişir)
    std::mt19937 rng(0);
    cv::Mat parlak = sag * 0.8 + 40;
    cv::min(parlak, 255.0, parlak);
    cv::Mat gauss(sag.size(), CV_64F);
    cv::randn(gauss, 0, 10);
    gauss += sag;
    gauss = cv::max(cv::min(gauss, 255.0), 0.0);
    cv::Mat tuzBiber = sag.clone();
    std::uniform_real_distribution<double> u(0, 1);
    for (int y = 0; y < sag.rows; ++y)
        for (int x = 0; x < sag.cols; ++x)
            if (u(rng) < 0.05) tuzBiber.at<double>(y, x) = (u(rng) < 0.5) ? 0.0 : 255.0;

    struct Senaryo { std::string ad; cv::Mat sag; };
    std::vector<Senaryo> senaryolar = {
        {"Orijinal", sag},
        {"Parlaklik/kontrast (0.8*I+40)", parlak},
        {"Gauss gurultusu (sigma=10)", gauss},
        {"Tuz-biber gurultusu (%5)", tuzBiber},
    };

    std::cout << "\n" << std::left << std::setw(31) << "Senaryo" << std::setw(7) << "Yontem"
              << std::right << std::setw(12) << "Dogru(<1px)" << std::setw(10) << "Gecersiz"
              << std::setw(9) << "Sure" << "\n" << std::string(69, '-') << "\n";

    std::vector<cv::Mat> satirlar;
    std::cout << std::fixed << std::setprecision(1);
    for (const auto& s : senaryolar) {
        std::vector<cv::Mat> sutunlar;
        for (const auto& o : olcutler) {
            auto t0 = std::chrono::steady_clock::now();
            cv::Mat f = blokEslestir(sol, s.sag, o.fn);          // <-- fonksiyon pointer
            double sure = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();

            cv::Mat hata = cv::abs(f - ref);
            cv::Mat dogruMaske = refGecerli & (f >= 0) & (hata < 1);
            double dogru = 100.0 * cv::countNonZero(dogruMaske) / refSayi;
            double gecersiz = 100.0 * cv::countNonZero(f < 0) / f.total();
            std::cout << std::left << std::setw(31) << s.ad << std::setw(7) << o.ad << std::right
                      << std::setw(11) << dogru << "%" << std::setw(9) << gecersiz << "%"
                      << std::setprecision(2) << std::setw(8) << sure << "s" << std::setprecision(1) << "\n";

            cv::Mat r = renklendir(f);
            etiket(r, std::string(o.ad) + " | " + s.ad.substr(0, s.ad.find(" (")));
            sutunlar.push_back(r);
            if (s.ad == "Orijinal")
                cv::imwrite(klasor + "/cpp_fark_" + kucukHarf(o.ad) + ".png", r);
        }
        std::cout << std::string(69, '-') << "\n";
        cv::Mat satir;
        cv::hconcat(sutunlar, satir);
        satirlar.push_back(satir);
    }
    cv::Mat panel;
    cv::vconcat(satirlar, panel);
    cv::imwrite(klasor + "/cpp_karsilastirma.png", panel);
    std::cout << "\nKaydedildi: cpp_fark_*.png, cpp_karsilastirma.png\n";

    if (!std::getenv("GOSTERME")) {
        cv::imshow("Satir: senaryo, sutun: SAD / SSD / ZNCC", panel);
        cv::waitKey(0);
    }
    return 0;
}
