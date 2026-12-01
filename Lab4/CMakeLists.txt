cmake_minimum_required(VERSION 3.18)
project(Lab4 LANGUAGES CXX CUDA)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CUDA_STANDARD 17)
set(CMAKE_CUDA_STANDARD_REQUIRED ON)

add_executable(matrix_mult_cuda src/main.cu)

target_compile_options(matrix_mult_cuda PRIVATE $<$<COMPILE_LANGUAGE:CUDA>:-O3>)