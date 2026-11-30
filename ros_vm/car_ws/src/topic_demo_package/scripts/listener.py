#! /usr/bin/env python3
import rospy
from  std_msgs.msg import String

def listener_callback(msg):
    rospy.loginfo("I heard:%s",msg.data)


if __name__=="__main__":
    rospy.init_node("listener_py_node")
    sub=rospy.Subscriber("talker",String,listener_callback,queue_size=10)#要和发布者对应
    rospy.spin()
    