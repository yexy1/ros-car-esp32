#include "show.h"
#include <iostream>    
#include <string>     

int main(int argc, char* argv[]) 
{

    std::string exe_path = argv[0];  
    show();
    std::cout << "result from: " << exe_path << std::endl;//打印结果

} 