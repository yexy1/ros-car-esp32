#include "ros/ros.h"
#include "std_msgs/String.h"
#include "sstream"

int main(int argc,char* argv[])
{
    ros::init(argc,argv,"talk_cpp_node");
    ros::NodeHandle nh;
    ros::Publisher pub=nh.advertise<std_msgs::String>("talker",10);
    std_msgs::String msg;
    int count=0;
    ros::Rate r(10);
    while (ros::ok())
    {
        /* code */
        std::stringstream ss;
        ss<<"hello "<<count;
        msg.data=ss.str();
        pub.publish(msg);
        r.sleep();
        count++;
        ros::spinOnce();
    }
    return 0;
    
}