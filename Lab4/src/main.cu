#include <cuda_runtime.h>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <random>
#include <string>
#include <vector>

#define CUDA_CHECK(call)                                                     \
    do {                                                                     \
        cudaError_t err = (call);                                            \
        if (err != cudaSuccess) {                                            \
            std::cerr << "CUDA error at " << __FILE__ << ":" << __LINE__     \
                      << " -> " << cudaGetErrorString(err) << std::endl;   \
            std::exit(EXIT_FAILURE);                                         \
        }                                                                    \
    } while (0)

// Ядро перемножения квадратных матриц C = A * B (глобальная память)
__global__ void matMulGlobalKernel(const double* A, const double* B, double* C, int n) {
    int row = blockIdx.y * blockDim.y + threadIdx.y;
    int col = blockIdx.x * blockDim.x + threadIdx.x;

    if (row < n && col < n) {
        double sum = 0.0;
        for (int k = 0; k < n; ++k) {
            sum += A[row * n + k] * B[k * n + col];
        }
        C[row * n + col] = sum;
    }
}

void saveMatrix(const std::string& filename, const std::vector<double>& matrix, int n) {
    std::ofstream out(filename);
    out << n << "\n";
    out << std::setprecision(10);
    for (int i = 0; i < n; ++i) {
        for (int j = 0; j < n; ++j) {
            out << matrix[i * n + j] << (j == n - 1 ? "" : " ");
        }
        out << "\n";
    }
}

int main(int argc, char* argv[]) {
    int n = 400;
    int block_x = 16;
    int block_y = 16;

    if (argc > 1) n = std::stoi(argv[1]);
    if (argc > 2) block_x = std::stoi(argv[2]);
    if (argc > 3) block_y = std::stoi(argv[3]);

    if (n <= 0 || block_x <= 0 || block_y <= 0 || block_x * block_y > 1024) {
        std::cerr << "Invalid parameters: n=" << n
                  << ", block=(" << block_x << "x" << block_y << ")" << std::endl;
        return EXIT_FAILURE;
    }

    std::cout << "CUDA matrix multiplication: N = " << n
              << ", block = (" << block_x << "x" << block_y << ")" << std::endl;

    size_t total_elements = static_cast<size_t>(n) * static_cast<size_t>(n);
    size_t bytes = total_elements * sizeof(double);

    std::vector<double> h_A(total_elements);
    std::vector<double> h_B(total_elements);
    std::vector<double> h_C(total_elements, 0.0);

    // Идентичная генерация данных (seed 42, диапазон [1.0, 10.0)), как в Lab1
    std::mt19937 rng(42);
    std::uniform_real_distribution<double> dist(1.0, 10.0);
    for (size_t idx = 0; idx < total_elements; ++idx) {
        h_A[idx] = dist(rng);
        h_B[idx] = dist(rng);
    }

    saveMatrix("data/matrix_A.txt", h_A, n);
    saveMatrix("data/matrix_B.txt", h_B, n);

    double *d_A = nullptr, *d_B = nullptr, *d_C = nullptr;
    CUDA_CHECK(cudaMalloc(&d_A, bytes));
    CUDA_CHECK(cudaMalloc(&d_B, bytes));
    CUDA_CHECK(cudaMalloc(&d_C, bytes));

    CUDA_CHECK(cudaMemcpy(d_A, h_A.data(), bytes, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(d_B, h_B.data(), bytes, cudaMemcpyHostToDevice));

    dim3 blockDim(block_x, block_y);
    dim3 gridDim((n + block_x - 1) / block_x, (n + block_y - 1) / block_y);

    cudaEvent_t start, stop;
    CUDA_CHECK(cudaEventCreate(&start));
    CUDA_CHECK(cudaEventCreate(&stop));

    CUDA_CHECK(cudaEventRecord(start));
    matMulGlobalKernel<<<gridDim, blockDim>>>(d_A, d_B, d_C, n);
    CUDA_CHECK(cudaGetLastError());
    CUDA_CHECK(cudaEventRecord(stop));
    CUDA_CHECK(cudaEventSynchronize(stop));

    float elapsed_ms = 0.0f;
    CUDA_CHECK(cudaEventElapsedTime(&elapsed_ms, start, stop));

    CUDA_CHECK(cudaMemcpy(h_C.data(), d_C, bytes, cudaMemcpyDeviceToHost));

    std::cout << "Kernel finished in " << elapsed_ms << " ms "
              << "(grid: " << gridDim.x << "x" << gridDim.y << ")." << std::endl;

    saveMatrix("result/matrix_C.txt", h_C, n);

    // Лог в CSV-формате для автоматического анализа
    std::ofstream log("benchmark_log.csv", std::ios::app);
    log << n << "," << block_x << "," << block_y << ","
        << gridDim.x << "," << gridDim.y << ","
        << elapsed_ms << "\n";

    CUDA_CHECK(cudaEventDestroy(start));
    CUDA_CHECK(cudaEventDestroy(stop));
    CUDA_CHECK(cudaFree(d_A));
    CUDA_CHECK(cudaFree(d_B));
    CUDA_CHECK(cudaFree(d_C));

    return 0;
}