# Węzeł do sterowania robotem poprzez klikanie w oknie OpenCV
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import cv2
import numpy as np


class ClickController(Node):
    def __init__(self):
        super().__init__('click_controller')
        # Tworzymy nadajnik (publisher) na topic /cmd_vel
        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)

        # Deklarujemy parametr prędkości (przyda się do pliku launch!)
        self.declare_parameter('robot_speed', 0.2)
        self.speed = self.get_parameter('robot_speed').value

        self.window_name = "Sterowanie Robotem (Kliknij gora/dol, Q zeby wyjsc)"
        self.height = 400
        self.width = 400
        self.center_y = self.height // 2

    def mouse_callback(self, event, x, y, flags, param):
        # Reagujemy tylko na kliknięcie lewym przyciskiem myszy
        if event == cv2.EVENT_LBUTTONDOWN:
            msg = Twist()
            if y < self.center_y:
                msg.linear.x = float(self.speed)  # Do przodu
                self.get_logger().info(
                    f'Kliknieto GORE -> Jade do przodu ({self.speed})'
                )
            else:
                msg.linear.x = -float(self.speed)  # Do tyłu
                self.get_logger().info(f'Kliknieto DOL -> Jade do tylu (-{self.speed})')

            self.publisher_.publish(msg)

    def run(self):
        cv2.namedWindow(self.window_name)
        cv2.setMouseCallback(self.window_name, self.mouse_callback)

        # Rysujemy proste tło z linią na środku
        img = np.zeros((self.height, self.width, 3), np.uint8)
        cv2.line(
            img,
            (0, self.center_y),
            (self.width, self.center_y),
            (255, 255, 255),
            2
        )
        cv2.putText(
            img,
            "DO PRZODU",
            (120, 100),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )
        cv2.putText(
            img,
            "DO TYLU",
            (140, 300),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 0, 255),
            2
        )

        while rclpy.ok():
            cv2.imshow(self.window_name, img)
            rclpy.spin_once(self, timeout_sec=0.01)
            # Naciśnięcie 'q' zamyka okno
            if cv2.waitKey(10) & 0xFF == ord('q'):
                break

        cv2.destroyAllWindows()


def main(args=None):
    rclpy.init(args=args)
    node = ClickController()
    try:
        node.run()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
