cmake_minimum_required(VERSION 3.12)
project(Lab3_MPI LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(MPI REQUIRED)

add_executable(matrix_mult_mpi src/main.cpp)
target_compile_options(matrix_mult_mpi PRIVATE -O3 -Wall -Wextra)
target_link_libraries(matrix_mult_mpi PRIVATE MPI::MPI_CXX)