import math
import cv2
import rclpy
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge

def main():
    rclpy.init()
    node = rclpy.create_node('overhead_aruco_detector')
    bridge = CvBridge()

    aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_100)
    aruco_params = cv2.aruco.DetectorParameters_create()
    aruco_params.minMarkerPerimeterRate = 0.01

    ids_validos = set(range(20, 24)) | set(range(51, 60))
    pubs = {}

    def image_cb(msg):
        frame = bridge.imgmsg_to_cv2(msg, 'bgr8')
        corners, ids, _ = cv2.aruco.detectMarkers(frame, aruco_dict, parameters=aruco_params)
        if ids is not None:
            for c, m_id in zip(corners, ids.flatten()):
                m_id = int(m_id)
                if m_id in ids_validos:
                    if m_id not in pubs:
                        pubs[m_id] = node.create_publisher(String, f'/overhead_camera/aruco_{m_id}', 10)
                    pts = c[0]
                    cx, cy = pts.mean(axis=0)
                    ang = math.atan2(pts[0][1] - pts[1][1], pts[0][0] - pts[1][0])
                    pubs[m_id].publish(String(data=f'id: {m_id}, x: {cx:.1f}, y: {cy:.1f}, ang: {ang:.3f}'))

    node.create_subscription(Image, '/overhead_camera/image_raw', image_cb, 10)
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()