"""ROS 2 subscriber to a normalized telemetry topic (std_msgs/String JSON)."""
import os,json,rclpy
from rclpy.node import Node
from std_msgs.msg import String
from .common import forward
class Reader(Node):
    def __init__(self):
        super().__init__("digitaltwiniq_reader")
        self.subscription=self.create_subscription(String,os.environ["TWIN_ROS_TOPIC"],self.receive,10)
    def receive(self,msg):
        if len(msg.data)>8192:return
        try:forward(os.environ["TWIN_ASSET"],json.loads(msg.data))
        except Exception as e:self.get_logger().warn(type(e).__name__)
def main():
    rclpy.init();node=Reader()
    try:rclpy.spin(node)
    finally:node.destroy_node();rclpy.shutdown()
if __name__=="__main__":main()
