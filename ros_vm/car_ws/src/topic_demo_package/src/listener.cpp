#include "ros/ros.h"
#include "std_msgs/String.h"
#include "sstream"

void listener_callback(const std_msgs::String::ConstPtr& msg)//回调函数，通过静态指针传输，此外引用msg  ConstPtr避免被复制
{
    ROS_INFO("I heard %s",msg->data.c_str());//msg->data.c_str()
}

int main(int argc,char* argv[])
{
    ros::init(argc,argv,"listener_cpp_node");//初始化节点，数组
    ros::NodeHandle nh;
    ros::Subscriber sub=nh.subscribe<std_msgs::String>("talker",10,listener_callback);//发送talker话题
    ros::spin();
    return 0;
    
}