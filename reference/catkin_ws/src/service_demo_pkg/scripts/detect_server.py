#! /usr/bin/env python3

import rospy
from service_demo_pkg.srv import *

def handle_req(req):
    rospy.loginfo("I GOT Request:%d",req.detect_flag)
    if req.detect_flag!=0:
        resp=detect_charResponse("I am server,detected micu")
    else:
        resp=detect_charResponse("I am server,waiting for detect")

    return resp


if  __name__=="__main__":
    rospy.init_node("server_py_node")

    server=rospy.Service("detect",detect_char,handle_req)

    rospy.spin()