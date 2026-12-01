cmake_minimum_required(VERSION 3.12)
project(Lab5_Mandelbrot LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(Threads REQUIRED)

add_executable(mandelbrot
    src/main.cpp
    src/mandelbrotSerial.cpp
    src/mandelbrotThread.cpp
    src/ppm.cpp
)

target_include_directories(mandelbrot PRIVATE src)
target_compile_options(mandelbrot PRIVATE -O3 -Wall -Wextra)
target_link_libraries(mandelbrot PRIVATE Threads::Threads)