#include "ros/ros.h"
#include "service_demo_pkg/detect_char.h"


int main(int argc,char* argv[])
{
    setlocale(LC_ALL,"");//设计程序编码格式

    ros::init(argc,argv,"client_cpp_node");

    ros::NodeHandle nh;

    ros::ServiceClient client=nh.serviceClient<service_demo_pkg::detect_char>("detect");
//创建srv对象
    ros::service::waitForService("detect");
//填充对象
    service_demo_pkg::detect_char srv;
//定义是否需要发送
    srv.request.detect_flag=1;

    bool result=client.call(srv);
    if(result)
    {
        ROS_INFO("请求成功，响应结果为%s",srv.response.char_type.c_str());
    }


}