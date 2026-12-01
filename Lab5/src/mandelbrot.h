#pragma once

struct WorkerArgs {
    float x0;
    float y0;
    float x1;
    float y1;
    int width;
    int height;
    int maxIterations;
    int threadId;
    int numThreads;
    int* output;
};

void mandelbrotSerial(float x0, float y0, float x1, float y1,
                     int width, int height, int startRow, int totalRows,
                     int maxIterations, int output[]);

void mandelbrotThread(int numThreads, float x0, float y0, float x1, float y1,
                      int width, int height, int maxIterations, int output[]);

void writePPMImage(const int* data, int width, int height, const char* filename);