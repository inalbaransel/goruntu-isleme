cmake_minimum_required(VERSION 3.16)
project(Hafta10Gorev3 CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()

find_package(OpenCV REQUIRED)

add_executable(gorev3 main.cpp)
target_link_libraries(gorev3 ${OpenCV_LIBS})
