#include "mandelbrot.h"
#include <algorithm>
#include <fstream>

void writePPMImage(const int* data, int width, int height, const char* filename) {
    std::ofstream out(filename);
    out << "P3\n" << width << " " << height << "\n255\n";

    for (int j = 0; j < height; ++j) {
        for (int i = 0; i < width; ++i) {
            int val = data[j * width + i];
            int color = std::min(255, std::max(0, val));
            out << color << " " << (color / 2) << " " << ((color * 2) % 256);
            out << (i == width - 1 ? "\n" : " ");
        }
    }
}