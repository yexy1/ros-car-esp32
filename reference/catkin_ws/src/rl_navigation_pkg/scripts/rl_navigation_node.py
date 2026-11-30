#!/usr/bin/env python3
"""
Real Robot Navigation Node using Trained TD3 Model
This node loads a trained TD3 model and controls the real robot
"""

import os
import sys
import time

import numpy as np
import rospy
import torch
import torch.nn as nn
import torch.nn.functional as F
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan
from squaternion import Quaternion
from std_srvs.srv import Empty, SetBool, SetBoolResponse
from visualization_msgs.msg import Marker, MarkerArray


class Actor(nn.Module):
    """Actor Network for TD3"""

    def __init__(self, state_dim, action_dim):
        super(Actor, self).__init__()

        self.layer_1 = nn.Linear(state_dim, 800)
        self.layer_2 = nn.Linear(800, 600)
        self.layer_3 = nn.Linear(600, action_dim)
        self.tanh = nn.Tanh()

    def forward(self, s):
        s = F.relu(self.layer_1(s))
        s = F.relu(self.layer_2(s))
        a = self.tanh(self.layer_3(s))
        return a


class RLNavigationNode:
    """Deep Reinforcement Learning Navigation Node for Real Robot"""

    def __init__(self):
        rospy.init_node('rl_navigation_node', anonymous=True)

        # Parameters
        self.environment_dim = rospy.get_param('~environment_dim', 20)
        self.robot_dim = 4
        self.state_dim = self.environment_dim + self.robot_dim
        self.action_dim = 2
        self.max_action = 1.0

        self.model_path = rospy.get_param('~model_path', './pytorch_models')
        self.model_name = rospy.get_param('~model_name', 'TD3_robot')

        self.goal_x = rospy.get_param('~goal_x', 1.0)
        self.goal_y = rospy.get_param('~goal_y', 0.0)
        self.goal_reached_dist = rospy.get_param('~goal_reached_dist', 0.3)
        self.collision_dist = rospy.get_param('~collision_dist', 0.35)

        # Device
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        # State variables
        self.odom_x = 0.0
        self.odom_y = 0.0
        self.laser_data = np.ones(self.environment_dim) * 10.0
        self.last_odom = None
        self.current_state = None
        self.is_navigating = False
        self.goal_reached = False

        # Load model
        self.actor = Actor(self.state_dim, self.action_dim).to(self.device)
        self.load_model()

        # Publishers
        self.vel_pub = rospy.Publisher('/cmd_vel', Twist, queue_size=1)
        self.goal_marker_pub = rospy.Publisher('/rl_goal_marker', MarkerArray, queue_size=1)

        # Subscribers
        self.laser_sub = rospy.Subscriber('/scan', LaserScan, self.laser_callback, queue_size=1)
        self.odom_sub = rospy.Subscriber('/odom', Odometry, self.odom_callback, queue_size=1)

        # Services
        self.start_nav_service = rospy.Service('/rl_navigation/start', SetBool, self.start_navigation)
        self.stop_nav_service = rospy.Service('/rl_navigation/stop', SetBool, self.stop_navigation)
        self.set_goal_service = rospy.Service('/rl_navigation/set_goal', SetBool, self.set_goal_callback)

        # Timer for control loop
        self.control_rate = rospy.Rate(10)  # 10 Hz
        self.control_timer = rospy.Timer(rospy.Duration(0.1), self.control_loop)

        rospy.loginfo("RL Navigation Node initialized")
        rospy.loginfo(f"Model loaded from: {self.model_path}/{self.model_name}")

    def load_model(self):
        """Load trained model"""
        try:
            model_file = os.path.join(self.model_path, f"{self.model_name}_actor.pth")
            if os.path.exists(model_file):
                self.actor.load_state_dict(torch.load(model_file))
                self.actor.eval()
                rospy.loginfo("Model loaded successfully!")
            else:
                rospy.logwarn(f"Model file not found: {model_file}")
                rospy.logwarn("Navigation will not work properly")
        except Exception as e:
            rospy.logerr(f"Failed to load model: {e}")

    def laser_callback(self, msg):
        """Process laser scan data"""
        self.laser_data = np.array(msg.ranges)
        # Filter invalid values
        self.laser_data[self.laser_data > 10] = 10
        self.laser_data[self.laser_data < 0] = 10

    def odom_callback(self, msg):
        """Process odometry data"""
        self.last_odom = msg
        self.odom_x = msg.pose.pose.position.x
        self.odom_y = msg.pose.pose.position.y

    def get_robot_heading(self):
        """Get robot heading angle from odometry"""
        if self.last_odom is not None:
            quaternion = Quaternion(
                self.last_odom.pose.pose.orientation.w,
                self.last_odom.pose.pose.orientation.x,
                self.last_odom.pose.pose.orientation.y,
                self.last_odom.pose.pose.orientation.z,
            )
            euler = quaternion.to_euler(degrees=False)
            return round(euler[2], 4)
        return 0.0

    def get_state(self):
        """Get current state for the RL agent"""
        # Robot heading
        angle = self.get_robot_heading()

        # Distance to goal
        distance = np.linalg.norm([self.odom_x - self.goal_x, self.odom_y - self.goal_y])

        # Relative angle to goal
        skew_x = self.goal_x - self.odom_x
        skew_y = self.goal_y - self.odom_y
        dot = skew_x * 1 + skew_y * 0
        mag1 = np.sqrt(skew_x**2 + skew_y**2)
        mag2 = np.sqrt(1**2 + 0**2)
        beta = np.arccos(dot / (mag1 * mag2))

        if skew_y < 0:
            if skew_x < 0:
                beta = -beta
            else:
                beta = 0 - beta

        theta = beta - angle
        if theta > np.pi:
            theta = np.pi - theta
            theta = -np.pi - theta
        if theta < -np.pi:
            theta = -np.pi - theta
            theta = np.pi - theta

        # Get last action (initialize to zeros)
        if self.current_state is not None:
            last_linear_vel = self.current_state[-2]
            last_angular_vel = self.current_state[-1]
        else:
            last_linear_vel = 0.0
            last_angular_vel = 0.0

        # Combine laser data and robot state
        laser_state = self.laser_data
        robot_state = [distance, theta, last_linear_vel, last_angular_vel]
        state = np.concatenate([laser_state, robot_state])

        return state

    def get_action(self, state):
        """Get action from the trained model"""
        with torch.no_grad():
            state_tensor = torch.FloatTensor(state.reshape(1, -1)).to(self.device)
            action = self.actor(state_tensor).cpu().data.numpy().flatten()
        return action

    def check_collision(self):
        """Check if robot is about to collide"""
        min_laser = min(self.laser_data)
        return min_laser < self.collision_dist

    def check_goal_reached(self):
        """Check if goal is reached"""
        distance = np.linalg.norm([self.odom_x - self.goal_x, self.odom_y - self.goal_y])
        return distance < self.goal_reached_dist

    def publish_goal_marker(self):
        """Publish goal marker for visualization"""
        marker_array = MarkerArray()
        marker = Marker()
        marker.header.frame_id = "odom"
        marker.header.stamp = rospy.Time.now()
        marker.type = Marker.CYLINDER
        marker.action = Marker.ADD
        marker.id = 0

        marker.scale.x = 0.2
        marker.scale.y = 0.2
        marker.scale.z = 0.05

        marker.color.a = 1.0
        marker.color.r = 0.0
        marker.color.g = 1.0
        marker.color.b = 0.0

        marker.pose.orientation.w = 1.0
        marker.pose.position.x = self.goal_x
        marker.pose.position.y = self.goal_y
        marker.pose.position.z = 0.0

        marker_array.markers.append(marker)
        self.goal_marker_pub.publish(marker_array)

    def control_loop(self, event):
        """Main control loop"""
        if not self.is_navigating:
            return

        # Check for collision
        if self.check_collision():
            rospy.logwarn("Collision detected! Stopping navigation.")
            self.stop_navigation(True)
            return

        # Check if goal is reached
        if self.check_goal_reached():
            rospy.loginfo("Goal reached! Stopping navigation.")
            self.goal_reached = True
            self.stop_navigation(True)
            return

        # Get current state
        state = self.get_state()
        self.current_state = state

        # Get action from model
        action = self.get_action(state)

        # Scale action to velocity commands
        linear_vel = (action[0] + 1) / 2  # Map [-1, 1] to [0, 1]
        angular_vel = action[1]

        # Safety limits
        linear_vel = np.clip(linear_vel, 0.0, 0.5)
        angular_vel = np.clip(angular_vel, -1.0, 1.0)

        # Publish velocity command
        vel_cmd = Twist()
        vel_cmd.linear.x = linear_vel
        vel_cmd.angular.z = angular_vel
        self.vel_pub.publish(vel_cmd)

        # Publish goal marker
        self.publish_goal_marker()

    def start_navigation(self, req):
        """Start navigation service callback"""
        if req.data:
            self.is_navigating = True
            self.goal_reached = False
            rospy.loginfo("Navigation started")
            return SetBoolResponse(True, "Navigation started")
        else:
            return SetBoolResponse(False, "Navigation not started (request data is False)")

    def stop_navigation(self, req):
        """Stop navigation service callback"""
        self.is_navigating = False

        # Stop the robot
        vel_cmd = Twist()
        vel_cmd.linear.x = 0.0
        vel_cmd.angular.z = 0.0
        self.vel_pub.publish(vel_cmd)

        if req.data:
            rospy.loginfo("Navigation stopped")
            return SetBoolResponse(True, "Navigation stopped")
        else:
            return SetBoolResponse(False, "Navigation not stopped")

    def set_goal_callback(self, req):
        """Set goal service callback (placeholder - in real implementation, use proper goal service)"""
        if req.data:
            rospy.loginfo(f"Goal set to: ({self.goal_x}, {self.goal_y})")
            return SetBoolResponse(True, "Goal set successfully")
        else:
            return SetBoolResponse(False, "Goal not set")

    def run(self):
        """Run the node"""
        rospy.loginfo("RL Navigation Node is running...")
        rospy.spin()


if __name__ == '__main__':
    try:
        node = RLNavigationNode()
        node.run()
    except rospy.ROSInterruptException:
        pass
    except Exception as e:
        rospy.logerr(f"Error in RL Navigation Node: {e}")