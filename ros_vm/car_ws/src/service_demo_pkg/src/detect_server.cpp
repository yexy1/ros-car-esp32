#include "ros/ros.h"
#include "service_demo_pkg/detect_char.h"

bool handl_req(service_demo_pkg::detect_char::Request &req,service_demo_pkg::detect_char::Response &resp)
{
    int flag = req.detect_flag;
    ROS_INFO("I Got Request:%d",flag);//打印flag
    if(flag == 1)
    {
        resp.char_type = "I am server,detect yxy";
    }
    else
    {
        resp.char_type = "I am server,waiting for detect";
    }
    return true;
}
int main(int argc,char* argv[])
{
    ros::init(argc,argv,"detect_cpp_node");

    ros::NodeHandle nh;//通过句柄发布
    ros::ServiceServer service=nh.advertiseService("detect",handl_req);
    ros::spin();

    return 0;


}