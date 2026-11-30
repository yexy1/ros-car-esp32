#include "ros/ros.h"
#include "service_demo_pkg/detect_char.h"


int main(int argc,char* argv[])
{
    setlocale(LC_ALL,"");

    ros::init(argc,argv,"client_cpp_node");

    ros::NodeHandle nh;

    ros::ServiceClient client=nh.serviceClient<service_demo_pkg::detect_char>("detect");

    ros::service::waitForService("detect");

    service_demo_pkg::detect_char srv;

    srv.request.detect_flag=0;

    bool result=client.call(srv);
    if(result)
    {
        ROS_INFO("请求成功，响应结果为%s",srv.response.char_type.c_str());
    }


}