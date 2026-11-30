#!/usr/bin/env python3
import rospy
from std_msgs.msg import String
if __name__ == "__main__":
    rospy.init_node("talker_py_node")
    pub = rospy.Publisher("talker",String,queue_size = 10)
    
    mymsg = String()
#  #1. 初始化节点
#     rospy.init_node("talker_py_node")
#     #2.实例化发布者对象
#     pub=rospy.Publisher("talker",String,queue_size=10)
#     #3.创建msg对象
#     mymsg=String()

    count = 0
    rate = rospy.Rate(10)
    while not rospy.is_shutdown():
        mymsg.data="hello "+str(count)
        #4.发布数据
        pub.publish(mymsg)
        rate.sleep()
        rospy.loginfo("talker发布数据:%s",mymsg.data)
        count+=1
# #! /usr/bin/env python3
# import rospy
# from  std_msgs.msg import String

# if __name__=="__main__":
#     #1. 初始化节点
#     rospy.init_node("talker_py_node")
#     #2.实例化发布者对象
#     pub=rospy.Publisher("talker",String,queue_size=10)
#     #3.创建msg对象
#     mymsg=String()

#     count=0
#     rate=rospy.Rate(10)
#     while not rospy.is_shutdown():
#         mymsg.data="hello "+str(count)
#         #4.发布数据
#         pub.publish(mymsg)
#         rate.sleep()
#         rospy.loginfo("talker发布数据:%s",mymsg.data)
#         count+=1