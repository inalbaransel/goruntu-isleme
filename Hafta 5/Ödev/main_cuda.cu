// Hafta 5 - Ödev: Görev 1-5'in CUDA ile gerçeklenmesi
//
//   1-2) Kanal histogramları : her blok paylaşımlı bellekte kendi histogramını
//                              atomicAdd ile çıkarır, sonra global histograma ekler
//   3)   BGR -> gri          : piksel başına bir thread (OpenCV ile aynı sabit nokta katsayılar)
//   4)   Renk uzayları       : HSV / YCrCb / XYZ dönüşümleri __device__ FONKSİYON POINTER
//                              tablosundan seçilir (tek kernel, hangi dönüşüm olduğu parametre)
//   5)   X-ışını renklendirme: gri -> 256 elemanlı LUT (constant memory)
//
// Her sonuç OpenCV'nin CPU sonucu ile karşılaştırılıp hata (mutlak fark toplamı) yazılır.
//
// Kullanım: ./odev_cuda <renkli_resim> [xray_klasoru]

#include <opencv2/opencv.hpp>
#include <cuda_runtime.h>

#include <chrono>
#include <cstdio>
#include <string>
#include <vector>

#define CUDA_KONTROL(x)                                                              \
    do {                                                                             \
        cudaError_t e = (x);                                                         \
        if (e != cudaSuccess) {                                                      \
            std::fprintf(stderr, "CUDA hatasi %s:%d: %s\n", __FILE__, __LINE__,      \
                         cudaGetErrorString(e));                                     \
            std::exit(1);                                                            \
        }                                                                            \
    } while (0)

typedef unsigned char uchar;

// ---------------------------------------------------------------------------
// 1-2) Histogram
// ---------------------------------------------------------------------------
__global__ void histogram_kernel(const uchar* bgr, int n, unsigned int* hist /*3*256*/) {
    __shared__ unsigned int yerel[3 * 256];
    for (int i = threadIdx.x; i < 3 * 256; i += blockDim.x) yerel[i] = 0;
    __syncthreads();

    for (int i = blockIdx.x * blockDim.x + threadIdx.x; i < n; i += gridDim.x * blockDim.x) {
        atomicAdd(&yerel[0 * 256 + bgr[3 * i + 0]], 1u);
        atomicAdd(&yerel[1 * 256 + bgr[3 * i + 1]], 1u);
        atomicAdd(&yerel[2 * 256 + bgr[3 * i + 2]], 1u);
    }
    __syncthreads();
    for (int i = threadIdx.x; i < 3 * 256; i += blockDim.x) atomicAdd(&hist[i], yerel[i]);
}

// ---------------------------------------------------------------------------
// 3) Gri dönüşüm: Y = 0.299R + 0.587G + 0.114B  (x 2^15, OpenCV ile birebir)
// ---------------------------------------------------------------------------
__global__ void gri_kernel(const uchar* bgr, uchar* gri, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n) return;
    int b = bgr[3 * i], g = bgr[3 * i + 1], r = bgr[3 * i + 2];
    gri[i] = (uchar)((r * 9798 + g * 19235 + b * 3735 + (1 << 14)) >> 15);
}

// ---------------------------------------------------------------------------
// 4) Renk uzayı dönüşümleri + fonksiyon pointer tablosu
// ---------------------------------------------------------------------------
__device__ __forceinline__ uchar doyur(int x) { return (uchar)(x < 0 ? 0 : (x > 255 ? 255 : x)); }

__device__ void hsv_donustur(int b, int g, int r, uchar* o) {
    int v = max(max(r, g), b), vmin = min(min(r, g), b), diff = v - vmin;
    // OpenCV'nin tablo yöntemi: bölme yerine (255<<12)/v ve (180<<12)/(6*diff) ile çarpma
    int sdiv = v ? __double2int_rn((255 << 12) / (double)v) : 0;
    int hdiv = diff ? __double2int_rn((180 << 12) / (6.0 * diff)) : 0;
    int s = (diff * sdiv + (1 << 11)) >> 12;
    int h = (v == r) ? g - b : (v == g) ? 2 * diff + b - r : 4 * diff + r - g;
    h = (h * hdiv + (1 << 11)) >> 12;
    if (h < 0) h += 180;
    o[0] = (uchar)h; o[1] = (uchar)s; o[2] = (uchar)v;
}

__device__ void ycrcb_donustur(int b, int g, int r, uchar* o) {
    int y = (r * 4899 + g * 9617 + b * 1868 + (1 << 13)) >> 14;
    o[0] = (uchar)y;
    o[1] = doyur(((r - y) * 11682 + (128 << 14) + (1 << 13)) >> 14);
    o[2] = doyur(((b - y) * 9241 + (128 << 14) + (1 << 13)) >> 14);
}

__device__ void xyz_donustur(int b, int g, int r, uchar* o) {
    // 0.412453 0.357580 0.180423 / 0.212671 0.715160 0.072169 / 0.019334 0.119193 0.950227  (x 4096)
    o[0] = doyur((r * 1689 + g * 1465 + b * 739 + (1 << 11)) >> 12);
    o[1] = doyur((r * 871 + g * 2929 + b * 296 + (1 << 11)) >> 12);
    o[2] = doyur((r * 79 + g * 488 + b * 3892 + (1 << 11)) >> 12);
}

typedef void (*DonusumFn)(int, int, int, uchar*);
__device__ DonusumFn d_donusumler[] = {hsv_donustur, ycrcb_donustur, xyz_donustur};

__global__ void renk_uzayi_kernel(const uchar* bgr, uchar* out, int n, int secim) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n) return;
    DonusumFn f = d_donusumler[secim];          // fonksiyon pointer'ı tablodan al
    f(bgr[3 * i], bgr[3 * i + 1], bgr[3 * i + 2], out + 3 * i);
}

// ---------------------------------------------------------------------------
// 5) X-ışını renklendirme (LUT constant memory'de)
// ---------------------------------------------------------------------------
__constant__ uchar c_lut[256 * 3];

__global__ void renklendir_kernel(const uchar* gri, uchar* bgr, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n) return;
    int g = gri[i];
    bgr[3 * i] = c_lut[3 * g]; bgr[3 * i + 1] = c_lut[3 * g + 1]; bgr[3 * i + 2] = c_lut[3 * g + 2];
}

// Görev 5'teki (Python) bagaj paletiyle aynı ara noktalar
static cv::Mat bagaj_paleti() {
    struct N { int x; int b, g, r; };
    N nk[] = {{0, 0, 0, 0}, {40, 160, 30, 0}, {100, 60, 170, 30},
              {170, 0, 140, 255}, {235, 170, 235, 255}, {255, 255, 255, 255}};
    cv::Mat lut(256, 1, CV_8UC3);
    for (int k = 0; k < 5; ++k)
        for (int x = nk[k].x; x <= nk[k + 1].x; ++x) {
            double t = double(x - nk[k].x) / (nk[k + 1].x - nk[k].x);
            lut.at<cv::Vec3b>(x) = cv::Vec3b(
                (uchar)std::lround(nk[k].b + (nk[k + 1].b - nk[k].b) * t),
                (uchar)std::lround(nk[k].g + (nk[k + 1].g - nk[k].g) * t),
                (uchar)std::lround(nk[k].r + (nk[k + 1].r - nk[k].r) * t));
        }
    return lut;
}

// ---------------------------------------------------------------------------
static long long sad(const cv::Mat& a, const cv::Mat& b) {
    cv::Mat d; cv::absdiff(a, b, d);
    cv::Scalar s = cv::sum(d);
    return (long long)(s[0] + s[1] + s[2] + s[3]);
}

int main(int argc, char** argv) {
    if (argc < 2) { std::fprintf(stderr, "Kullanim: %s <renkli_resim> [xray_klasoru]\n", argv[0]); return 1; }
    cv::Mat img = cv::imread(argv[1], cv::IMREAD_COLOR);
    if (img.empty()) { std::fprintf(stderr, "Resim okunamadi\n"); return 1; }
    const int n = img.rows * img.cols;
    const int T = 256, B = (n + T - 1) / T;

    cudaDeviceProp p; CUDA_KONTROL(cudaGetDeviceProperties(&p, 0));
    std::printf("GPU: %s   Resim: %dx%d\n\n", p.name, img.cols, img.rows);

    uchar *d_bgr, *d_gri, *d_out; unsigned int* d_hist;
    CUDA_KONTROL(cudaMalloc(&d_bgr, n * 3));
    CUDA_KONTROL(cudaMalloc(&d_gri, n));
    CUDA_KONTROL(cudaMalloc(&d_out, n * 3));
    CUDA_KONTROL(cudaMalloc(&d_hist, 3 * 256 * sizeof(unsigned int)));
    CUDA_KONTROL(cudaMemcpy(d_bgr, img.data, n * 3, cudaMemcpyHostToDevice));

    cudaEvent_t e0, e1; cudaEventCreate(&e0); cudaEventCreate(&e1);
    float ms;

    // ---- 1-2) Histogram ----
    CUDA_KONTROL(cudaMemset(d_hist, 0, 3 * 256 * sizeof(unsigned int)));
    cudaEventRecord(e0);
    histogram_kernel<<<p.multiProcessorCount * 4, T>>>(d_bgr, n, d_hist);
    cudaEventRecord(e1); CUDA_KONTROL(cudaEventSynchronize(e1)); cudaEventElapsedTime(&ms, e0, e1);
    std::vector<unsigned int> h(3 * 256);
    CUDA_KONTROL(cudaMemcpy(h.data(), d_hist, h.size() * 4, cudaMemcpyDeviceToHost));
    std::printf("[Gorev 1-2] Kanal histogramlari (%.3f ms)\n", ms);
    const char* kad[] = {"B", "G", "R"};
    for (int c = 0; c < 3; ++c) {
        cv::Mat cvh; int ch[] = {c}; int sz[] = {256}; float r[] = {0, 256}; const float* rr[] = {r};
        cv::calcHist(&img, 1, ch, cv::Mat(), cvh, 1, sz, rr);
        long long hata = 0;
        for (int i = 0; i < 256; ++i) hata += std::llabs((long long)h[c * 256 + i] - (long long)cvh.at<float>(i));
        std::printf("  Kanal %s : |GPU - cv::calcHist| toplami = %lld\n", kad[c], hata);
    }

    // ---- 3) Gri ----
    cudaEventRecord(e0);
    gri_kernel<<<B, T>>>(d_bgr, d_gri, n);
    cudaEventRecord(e1); CUDA_KONTROL(cudaEventSynchronize(e1)); cudaEventElapsedTime(&ms, e0, e1);
    cv::Mat gri_gpu(img.size(), CV_8UC1), gri_cv;
    CUDA_KONTROL(cudaMemcpy(gri_gpu.data, d_gri, n, cudaMemcpyDeviceToHost));
    cv::cvtColor(img, gri_cv, cv::COLOR_BGR2GRAY);
    std::printf("\n[Gorev 3] BGR -> gri (%.3f ms) : hata (SAD) = %lld\n", ms, sad(gri_gpu, gri_cv));
    cv::imwrite("gpu_gri.png", gri_gpu);

    // ---- 4) Renk uzayları (fonksiyon pointer tablosu) ----
    std::printf("\n[Gorev 4] Renk uzayi donusumleri (device fonksiyon pointer tablosu)\n");
    const char* ad[] = {"HSV", "YCrCb", "XYZ"};
    int kod[] = {cv::COLOR_BGR2HSV, cv::COLOR_BGR2YCrCb, cv::COLOR_BGR2XYZ};
    for (int s = 0; s < 3; ++s) {
        cudaEventRecord(e0);
        renk_uzayi_kernel<<<B, T>>>(d_bgr, d_out, n, s);
        cudaEventRecord(e1); CUDA_KONTROL(cudaEventSynchronize(e1)); cudaEventElapsedTime(&ms, e0, e1);
        cv::Mat gpu(img.size(), CV_8UC3), ref;
        CUDA_KONTROL(cudaMemcpy(gpu.data, d_out, n * 3, cudaMemcpyDeviceToHost));
        cv::cvtColor(img, ref, kod[s]);
        cv::Mat d; cv::absdiff(gpu, ref, d); double mx; cv::minMaxLoc(d.reshape(1), nullptr, &mx);
        std::printf("  %-6s (%.3f ms) : hata (SAD) = %lld   max fark = %.0f\n", ad[s], ms, sad(gpu, ref), mx);
        cv::imwrite(std::string("gpu_") + ad[s] + ".png", gpu);
    }

    // ---- 5) X-ışını renklendirme ----
    cv::Mat lut = bagaj_paleti();
    CUDA_KONTROL(cudaMemcpyToSymbol(c_lut, lut.data, 256 * 3));
    std::vector<cv::String> dosyalar;
    if (argc >= 3) cv::glob(std::string(argv[2]) + "/*", dosyalar, false);
    std::printf("\n[Gorev 5] X-isini renklendirme: %zu resim\n", dosyalar.size());
    cv::Ptr<cv::CLAHE> clahe = cv::createCLAHE(2.0, cv::Size(8, 8));
    int say = 0;
    for (const auto& f : dosyalar) {
        cv::Mat x = cv::imread(f, cv::IMREAD_COLOR);
        if (x.empty() || say >= 5) continue;
        ++say;
        int m = x.rows * x.cols;
        uchar *dx, *dg, *dc;
        CUDA_KONTROL(cudaMalloc(&dx, m * 3)); CUDA_KONTROL(cudaMalloc(&dg, m)); CUDA_KONTROL(cudaMalloc(&dc, m * 3));
        CUDA_KONTROL(cudaMemcpy(dx, x.data, m * 3, cudaMemcpyHostToDevice));
        gri_kernel<<<(m + T - 1) / T, T>>>(dx, dg, m);
        cv::Mat g(x.size(), CV_8UC1);
        CUDA_KONTROL(cudaMemcpy(g.data, dg, m, cudaMemcpyDeviceToHost));
        clahe->apply(g, g);                                   // CLAHE CPU'da (Hafta 3'te CUDA'sı yazıldı)
        CUDA_KONTROL(cudaMemcpy(dg, g.data, m, cudaMemcpyHostToDevice));
        renklendir_kernel<<<(m + T - 1) / T, T>>>(dg, dc, m);
        cv::Mat renkli(x.size(), CV_8UC3), ref;
        CUDA_KONTROL(cudaMemcpy(renkli.data, dc, m * 3, cudaMemcpyDeviceToHost));
        cv::Mat g3; cv::cvtColor(g, g3, cv::COLOR_GRAY2BGR); cv::LUT(g3, lut, ref);
        std::printf("  %-40s  |GPU - cv::LUT| = %lld\n", f.c_str(), sad(renkli, ref));
        cv::imwrite("gpu_xray_" + std::to_string(say) + ".png", renkli);
        cudaFree(dx); cudaFree(dg); cudaFree(dc);
    }

    cudaFree(d_bgr); cudaFree(d_gri); cudaFree(d_out); cudaFree(d_hist);
    return 0;
}
