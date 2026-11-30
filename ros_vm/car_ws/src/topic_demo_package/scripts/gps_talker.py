#! /usr/bin/env python3
import rospy
from  std_msgs.msg import String
from topic_demo_package.msg import gps

if __name__=="__main__":
    #1. 初始化节点
    rospy.init_node("talker_py_node")
    #2.实例化发布者对象
    pub=rospy.Publisher("gps_talker",gps,queue_size=10)
    #3.创建msg对象
    mymsg=gps()
    state="ok"
    x=3.0
    y=4.0
    count=0
    rate=rospy.Rate(10)
    while not rospy.is_shutdown():
        # mymsg.data="hello "+str(count)
        #4.发布数据
        x=x*1.01
        y=y*1.02
        pub.publish(gps(state,x,y))
        rate.sleep()
        # rospy.loginfo("talker发布数据:%s",mymsg.data)
        count+=1