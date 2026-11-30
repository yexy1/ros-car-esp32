#! /usr/bin/env python3

import rospy
from service_demo_pkg.srv import *

if __name__=="__main__":
    #初始化节点
    rospy.init_node("client_py_node")
     #创建client对象 调用客户端代理
    client = rospy.ServiceProxy("detect",detect_char)#service :detect     字节，请求处理的函数指针
    #等待客户端服务接收到detect
           #rospy.wait_for_service("detect")
    client.wait_for_service()
    #判断是否需要发送
    # req = detect_char()
    # #是否要发送
    # req  =  1
    
    # resp=client.call(req)
    resp = client(0)
    #打印结果
    rospy.loginfo("响应结果: %s",resp)