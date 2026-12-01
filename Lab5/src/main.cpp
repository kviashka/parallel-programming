#include "mandelbrot.h"
#include <chrono>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

int main(int argc, char* argv[]) {
    int numThreads = 2;
    int view = 1;

    for (int i = 1; i < argc; ++i) {
        std::string arg = argv[i];
        if ((arg == "--threads" || arg == "-t") && i + 1 < argc) {
            numThreads = std::stoi(argv[++i]);
        } else if ((arg == "--view" || arg == "-v") && i + 1 < argc) {
            view = std::stoi(argv[++i]);
        }
    }

    int width = 1200;
    int height = 800;
    int maxIterations = 256;

    float x0 = -2.2f, x1 = 1.0f;
    float y0 = -1.2f, y1 = 1.2f;

    if (view == 2) {
        x0 = -0.8f; x1 = -0.2f;
        y0 = 0.05f; y1 = 0.55f;
    }

    std::vector<int> serialBuf(width * height, 0);
    std::vector<int> threadBuf(width * height, 0);

    auto t0 = std::chrono::high_resolution_clock::now();
    mandelbrotSerial(x0, y0, x1, y1, width, height, 0, height, maxIterations, serialBuf.data());
    auto t1 = std::chrono::high_resolution_clock::now();

    auto t2 = std::chrono::high_resolution_clock::now();
    mandelbrotThread(numThreads, x0, y0, x1, y1, width, height, maxIterations, threadBuf.data());
    auto t3 = std::chrono::high_resolution_clock::now();

    double serialSec = std::chrono::duration<double>(t1 - t0).count();
    double threadSec = std::chrono::duration<double>(t3 - t2).count();

    writePPMImage(serialBuf.data(), width, height, "mandelbrot-serial.ppm");
    writePPMImage(threadBuf.data(), width, height, "mandelbrot-thread.ppm");

    std::cout << "View: " << view
              << " | Threads: " << numThreads
              << " | Serial: " << serialSec << " s"
              << " | Thread: " << threadSec << " s"
              << " | Speedup: " << (serialSec / threadSec) << "x\n";

    std::ofstream log("benchmark_log.csv", std::ios::app);
    log << view << "," << numThreads << "," << serialSec << "," << threadSec << "\n";

    return 0;
}