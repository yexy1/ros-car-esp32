#! /usr/bin/env python3

import rospy
from service_demo_pkg.srv import *


if  __name__=="__main__":
    rospy.init_node("client_py_node")

    client=rospy.ServiceProxy("detect",detect_char)

    #rospy.wait_for_service("detect")
    client.wait_for_service()

    req=detect_charRequest()

    req=1

    resp=client.call(req)
    # resp=client(detect_charRequest(0))

    rospy.loginfo("响应结果：%s",resp)

