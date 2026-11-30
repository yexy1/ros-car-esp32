#! /usr/bin/env python3

import rospy
from service_demo_pkg.srv import *

def handle_req(req):
    rospy.loginfo("I Got request:%d",req.detect_flag)#打印
    if req.detect_flag !=0:
        resp = detect_charResponse("I am server,detected yxy")
    else:
        resp = detect_charResponse("I am server,waiting for detect")
    return resp

if __name__=="__main__":
    rospy.init_node("server_py_node")
     #创建server对象
    server = rospy.Service("detect",detect_char,handle_req)#service :detect     字节，请求处理的函数指针
    
    rospy.spin()