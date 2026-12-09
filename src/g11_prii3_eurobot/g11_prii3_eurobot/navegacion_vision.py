import math
import rclpy
from std_msgs.msg import String
from geometry_msgs.msg import Twist

def main():
    rclpy.init()
    node = rclpy.create_node('navegacion_vision')

    ROBOT_ID = 53
    ESQUINAS = [20, 21, 22, 23]
    ruta = [20, 21, 22, 23, 'CENTRO']
    datos, paso = {}, 0

    pub = node.create_publisher(Twist, '/cmd_vel', 10)

    def aruco_cb(msg, m_id):
        p = {k.strip(): float(v) for k, v in (item.split(':') for item in msg.data.split(','))}
        datos[m_id] = (p['x'], p['y'], p.get('ang', 0.0))

    for m_id in [ROBOT_ID] + ESQUINAS:
        node.create_subscription(String, f'/overhead_camera/aruco_{m_id}', lambda m, i=m_id: aruco_cb(m, i), 10)

    def loop():
        nonlocal paso
        if paso >= len(ruta):
            pub.publish(Twist())
            return

        if any(k not in datos for k in [ROBOT_ID] + ESQUINAS):
            return

        obj = ruta[paso]
        if obj == 'CENTRO':
            tx = sum(datos[i][0] for i in ESQUINAS) / 4.0
            ty = sum(datos[i][1] for i in ESQUINAS) / 4.0
        else:
            tx, ty, _ = datos[obj]

        rx, ry, ang_frente = datos[ROBOT_ID]
        ex, ey = tx - rx, ty - ry
        dist = math.hypot(ex, ey)

        if dist < 24.0:
            pub.publish(Twist())
            node.get_logger().info(f'Alcanzado: {obj} (|e|={dist:.1f}px)')
            paso += 1
            return

        ang_e = math.atan2(ey, ex)
        theta_e = math.atan2(math.sin(ang_e - ang_frente), math.cos(ang_e - ang_frente))

        cmd = Twist()
        cmd.angular.z = max(-0.75, min(0.75, -1.6 * theta_e))
        if abs(theta_e) < 0.16:
            cmd.linear.x = min(0.12, max(0.025, 0.0008 * dist))
        pub.publish(cmd)
        node.get_logger().info(f'Objetivo {obj} | |e|={dist:.1f}px | theta_e={theta_e:.2f}rad', throttle_duration_sec=0.8)

    node.create_timer(0.1, loop)
    rclpy.spin(node)
    pub.publish(Twist())
    rclpy.shutdown()

if __name__ == '__main__':
    main()