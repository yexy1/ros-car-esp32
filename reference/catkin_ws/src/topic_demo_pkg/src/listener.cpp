#include "ros/ros.h"
#include "std_msgs/String.h"
#include "sstream"

void listener_callback(const std_msgs::String::ConstPtr& msg)
{
    ROS_INFO("I heard %s",msg->data.c_str());
}

int main(int argc,char* argv[])
{
    ros::init(argc,argv,"listener_cpp_node");
    ros::NodeHandle nh;
    ros::Subscriber sub=nh.subscribe<std_msgs::String>("talker",10,listener_callback);
    ros::spin();
    return 0;
    
}