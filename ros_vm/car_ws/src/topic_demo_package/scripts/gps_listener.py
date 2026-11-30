#! /usr/bin/env python3
import rospy
from  std_msgs.msg import String
from topic_demo_package.msg import gps
import math

def listener_callback(gps):
    distance=math.sqrt(math.pow(gps.x,2)+math.pow(gps.y,2))
    rospy.loginfo("GPS state:%s,,distance:%.2f",gps.state,distance)


if __name__=="__main__":
    rospy.init_node("listener_py_node")
    sub=rospy.Subscriber("gps_talker",gps,listener_callback,queue_size=10)
    rospy.spin()