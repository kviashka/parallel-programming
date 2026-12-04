#include <mpi.h>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <random>
#include <string>
#include <vector>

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
    MPI_Init(&argc, &argv);

    int rank = 0;
    int size = 1;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);

    int n = 400;
    if (argc > 1) {
        n = std::stoi(argv[1]);
    }

    std::vector<double> A;
    std::vector<double> B(static_cast<size_t>(n) * n, 0.0);
    std::vector<double> C;

    if (rank == 0) {
        A.resize(static_cast<size_t>(n) * n);
        C.resize(static_cast<size_t>(n) * n, 0.0);

        std::mt19937 rng(42);
        std::uniform_real_distribution<double> dist(1.0, 10.0);
        for (size_t idx = 0; idx < static_cast<size_t>(n) * n; ++idx) {
            A[idx] = dist(rng);
            B[idx] = dist(rng);
        }

        saveMatrix("data/matrix_A.txt", A, n);
        saveMatrix("data/matrix_B.txt", B, n);
    }

    // Расчёт количества строк и смещений для неравномерного деления N на size
    std::vector<int> sendcounts(size);
    std::vector<int> displs(size);
    int base_rows = n / size;
    int rem_rows = n % size;
    int offset = 0;

    for (int p = 0; p < size; ++p) {
        int rows_p = base_rows + (p < rem_rows ? 1 : 0);
        sendcounts[p] = rows_p * n;
        displs[p] = offset;
        offset += sendcounts[p];
    }

    int local_rows = sendcounts[rank] / n;
    std::vector<double> local_A(static_cast<size_t>(local_rows) * n, 0.0);
    std::vector<double> local_C(static_cast<size_t>(local_rows) * n, 0.0);

    MPI_Barrier(MPI_COMM_WORLD);
    double t_start = MPI_Wtime();

    // Рассылка матрицы B всем процессам и раздача полос строк матрицы A
    MPI_Bcast(B.data(), n * n, MPI_DOUBLE, 0, MPI_COMM_WORLD);
    MPI_Scatterv(rank == 0 ? A.data() : nullptr, sendcounts.data(), displs.data(), MPI_DOUBLE,
                 local_A.data(), sendcounts[rank], MPI_DOUBLE, 0, MPI_COMM_WORLD);

    // Локальное перемножение полосы строк A на матрицу B
    for (int i = 0; i < local_rows; ++i) {
        for (int j = 0; j < n; ++j) {
            double sum = 0.0;
            for (int k = 0; k < n; ++k) {
                sum += local_A[i * n + k] * B[k * n + j];
            }
            local_C[i * n + j] = sum;
        }
    }

    // Сбор результирующих полос в матрицу C на процессе 0
    MPI_Gatherv(local_C.data(), sendcounts[rank], MPI_DOUBLE,
                rank == 0 ? C.data() : nullptr, sendcounts.data(), displs.data(), MPI_DOUBLE,
                0, MPI_COMM_WORLD);

    double t_end = MPI_Wtime();
    double elapsed_sec = t_end - t_start;

    double max_elapsed_sec = 0.0;
    MPI_Reduce(&elapsed_sec, &max_elapsed_sec, 1, MPI_DOUBLE, MPI_MAX, 0, MPI_COMM_WORLD);

    if (rank == 0) {
        double elapsed_ms = max_elapsed_sec * 1000.0;
        std::cout << "N=" << n << " | MPI processes=" << size
                  << " | Time=" << max_elapsed_sec << " s (" << elapsed_ms << " ms)" << std::endl;

        saveMatrix("result/matrix_C.txt", C, n);

        std::ofstream log("benchmark_log.csv", std::ios::app);
        log << n << "," << size << "," << max_elapsed_sec << "," << elapsed_ms << "\n";
    }

    MPI_Finalize();
    return 0;
}