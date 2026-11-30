#include "ros/ros.h"
#include "service_demo_pkg/detect_char.h"

bool handle_req(service_demo_pkg::detect_char::Request &req,service_demo_pkg::detect_char::Response &resp)
{
    int flag=req.detect_flag;
    ROS_INFO("I got request:%d",flag);
    if(flag!=0)
    {
        resp.char_type="I am server,detected micu";
    }
    else
    {
        resp.char_type="I am server,waiting for detect";
    }

    return true;
}

int main(int argc,char* argv[])
{
    ros::init(argc,argv,"server_cpp_node");

    ros::NodeHandle nh;

    ros::ServiceServer service=nh.advertiseService("detect",handle_req);

    ros::spin();

    return 0;


}
