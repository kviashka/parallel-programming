#include "mandelbrot.h"
#include <algorithm>
#include <thread>
#include <vector>

static void workerThread(const WorkerArgs* args) {
    for (int row = args->threadId; row < args->height; row += args->numThreads) {
        mandelbrotSerial(args->x0, args->y0, args->x1, args->y1,
                         args->width, args->height, row, 1,
                         args->maxIterations, args->output);
    }
}

void mandelbrotThread(int numThreads, float x0, float y0, float x1, float y1,
                      int width, int height, int maxIterations, int output[]) {
    numThreads = std::max(1, numThreads);
    std::vector<std::thread> workers;
    std::vector<WorkerArgs> args(numThreads);
    workers.reserve(numThreads);

    for (int i = 0; i < numThreads; ++i) {
        args[i] = {x0, y0, x1, y1, width, height, maxIterations, i, numThreads, output};
        workers.emplace_back(workerThread, &args[i]);
    }

    for (auto& t : workers) {
        if (t.joinable()) {
            t.join();
        }
    }
}