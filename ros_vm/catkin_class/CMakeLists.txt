cmake_minimum_required(VERSION 3.10)
project(test)

# 包含头文件目录
include_directories(include)

# 收集 src 目录下的所有 cpp 文件赋值给变量 SRC_LIST
aux_source_directory(./src SRC_LIST)

# 生成可执行文件
add_executable(output4 ${SRC_LIST})