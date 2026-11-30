#include "ros/ros.h"
#include "std_msgs/String.h"
#include "sstream"
#include "topic_demo_package/gps.h"

int main(int argc,char* argv[])
{
    ros::init(argc,argv,"talk_cpp_node");
    ros::NodeHandle nh;
    ros::Publisher pub=nh.advertise<topic_demo_package::gps>("gps_talker",10);//bgps.h文件
    topic_demo_package::gps msg;
    msg.state="ok";
    msg.x=3.0;
    msg.y=4.0;
    int count=0;
    ros::Rate r(10);
    while (ros::ok())
    {
        /* code */
        // std::stringstream ss;
        // ss<<"hello "<<count;
        // msg.data=ss.str();
        msg.x=1.01*msg.x;
        msg.y=1.02*msg.y;
        pub.publish(msg);
        r.sleep();
        //count++;
        ros::spinOnce();
    }
    return 0;
    
}