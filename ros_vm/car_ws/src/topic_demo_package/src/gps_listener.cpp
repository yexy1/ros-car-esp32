#include "ros/ros.h"
#include "std_msgs/String.h"
#include "topic_demo_package/gps.h"
#include <std_msgs/Float32.h>

//4.处理订阅的消息(回调函数)
void listener_callback(const topic_demo_package::gps::ConstPtr& msg_p){
    std_msgs::Float32 distance;  //计算离原点(0,0)的距离
    distance.data = sqrt(pow(msg_p->x,2)+pow(msg_p->y,2));
    ROS_INFO("Listener: Distance to origin = %f, state: %s",distance.data,msg_p->state.c_str());
}

int main(int argc, char  *argv[])
{
    setlocale(LC_ALL,"");
    //1.初始化 ROS 节点:命名(唯一)
    ros::init(argc,argv,"listener_cpp_node");
    //2.实例化 ROS 句柄
    ros::NodeHandle nh;

    //3.实例化 订阅者 对象
    ros::Subscriber sub = nh.subscribe<topic_demo_package::gps>("gps_talker",10,listener_callback);

    //5.设置循环读取接收的数据，调用回调函数处理
    ros::spin();

    return 0;
}