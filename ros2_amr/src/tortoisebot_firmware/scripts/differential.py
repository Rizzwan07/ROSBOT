#!/usr/bin/env python3
import rclpy 
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import Int32, Bool
from gpiozero import PWMOutputDevice, DigitalOutputDevice
from math import pi

# Motor Pins
leftEn = 13
rightEn = 12

leftBackward = 5
leftForward = 6
rightForward = 16
rightBackward = 20

# Motor Parameters
motor_rpm = 200
wheel_diameter = 0.065
wheel_separation = 0.17
max_pwm_val = 1.0      # gpiozero uses 0–1 instead of 0–100
min_pwm_val = 0.15

wheel_radius = wheel_diameter / 2
circumference_of_wheel = 2 * pi * wheel_radius
max_speed = (circumference_of_wheel * motor_rpm) / 60

# GPIOZERO Setup
pwmL = PWMOutputDevice(leftEn)
pwmR = PWMOutputDevice(rightEn)

lf = DigitalOutputDevice(leftForward)
lb = DigitalOutputDevice(leftBackward)
rf = DigitalOutputDevice(rightForward)
rb = DigitalOutputDevice(rightBackward)

lPWM = Int32()
rPWM = Int32()
lDIR = Bool()
rDIR = Bool()


def stop(self):
    pwmL.value = 0
    pwmR.value = 0

    lf.on()
    lb.on()
    rf.on()
    rb.on()

    lPWM.data = 0
    rPWM.data = 0
    lDIR.data = True
    rDIR.data = True

    self.lpwm_pub.publish(lPWM)
    self.rpwm_pub.publish(rPWM)
    self.ldir_pub.publish(lDIR)
    self.rdir_pub.publish(rDIR)


def wheel_vel_executer(self, left_speed, right_speed):
    global max_pwm_val, min_pwm_val

    lspeedPWM = max(min(abs(left_speed) / max_speed, max_pwm_val), min_pwm_val)
    rspeedPWM = max(min(abs(right_speed) / max_speed, max_pwm_val), min_pwm_val)

    pwmL.value = lspeedPWM
    pwmR.value = rspeedPWM

    lPWM.data = int(lspeedPWM * 100)
    rPWM.data = int(rspeedPWM * 100)

    self.lpwm_pub.publish(lPWM)
    self.rpwm_pub.publish(rPWM)

    # Left motor direction
    if left_speed >= 0:
        lf.on()
        lb.off()
        lDIR.data = True
    else:
        lf.off()
        lb.on()
        lDIR.data = False

    self.ldir_pub.publish(lDIR)

    # Right motor direction
    if right_speed >= 0:
        rf.on()
        rb.off()
        rDIR.data = True
    else:
        rf.off()
        rb.on()
        rDIR.data = False

    self.rdir_pub.publish(rDIR)


class Differential(Node):
    def __init__(self):
        super().__init__('differential')

        self.create_subscription(Twist, "cmd_vel", self.callback, 10)

        self.lpwm_pub = self.create_publisher(Int32, 'lpwm', 10)
        self.rpwm_pub = self.create_publisher(Int32, 'rpwm', 10)
        self.ldir_pub = self.create_publisher(Bool, 'ldir', 10)
        self.rdir_pub = self.create_publisher(Bool, 'rdir', 10)

    def callback(self, data):
        linear_vel = data.linear.x
        angular_vel = data.angular.z

        VrplusVl = 2 * linear_vel
        VrminusVl = angular_vel * wheel_separation

        right_vel = (VrplusVl + VrminusVl) / 2
        left_vel = VrplusVl - right_vel

        if left_vel == 0.0 and right_vel == 0.0:
            stop(self)
        else:
            wheel_vel_executer(self, left_vel, right_vel)


def main(args=None):
    rclpy.init(args=args)
    node = Differential()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    print('Tortoisebot Differential Drive Initialized')
    main()
