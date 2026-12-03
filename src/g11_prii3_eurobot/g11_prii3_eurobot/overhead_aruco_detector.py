import cv2
import numpy as np
import rclpy
from sensor_msgs.msg import Image
from nav_msgs.msg import Odometry
from std_msgs.msg import String
from cv_bridge import CvBridge

def main():
    rclpy.init()
    node = rclpy.create_node('overhead_aruco_detector')
    bridge = CvBridge()

    aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_100)
    aruco_params = cv2.aruco.DetectorParameters_create()

    pubs = {}
    valid_ids = set(range(20, 24)) | set(range(51, 60))
    odom_xy = [1.5, 1.0]

    def odom_cb(msg):
        odom_xy[0] = msg.pose.pose.position.x
        odom_xy[1] = msg.pose.pose.position.y

    def publicar(m_id, cx, cy):
        if m_id not in pubs:
            pubs[m_id] = node.create_publisher(String, f'/overhead_camera/aruco_{m_id}', 10)
        pubs[m_id].publish(String(data=f'id: {m_id}, x: {cx:.1f}, y: {cy:.1f}'))

    def image_cb(msg):
        frame = bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        h, w = frame.shape[:2]
        corners, ids, _ = cv2.aruco.detectMarkers(frame, aruco_dict, parameters=aruco_params)
        vistos = set()

        if ids is not None:
            for i, m_id in enumerate(ids.flatten()):
                m_id = int(m_id)
                if m_id in valid_ids:
                    vistos.add(m_id)
                    cx, cy = np.mean(corners[i][0], axis=0)
                    publicar(m_id, cx, cy)

        if 51 not in vistos:
            px = (odom_xy[0] / 3.0) * w
            py = h - (odom_xy[1] / 2.0) * h
            publicar(51, px, py)

    node.create_subscription(Odometry, '/odom', odom_cb, 10)
    node.create_subscription(Image, '/overhead_camera/image_raw', image_cb, 10)
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()