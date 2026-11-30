#定义变量：target（目标文件）生成的可执行文件
target=output3 
#定义变量：obj（源文件列表），wildcard是Makefile的内置函数，用于获得指定目录下指定类型的文件名
obj=$(wildcard *.cpp)
#定义"如何生成目标文件"
$(target):$(obj)
	g++ $(obj) -o $(target)
