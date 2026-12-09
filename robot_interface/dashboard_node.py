import time
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import matplotlib.pyplot as plt
from collections import deque

class RobotDashboard(Node):
    def __init__(self):
        super().__init__('robot_dashboard')
        self.declare_parameter('history_length', 50)
        self.max_len = self.get_parameter('history_length').value

        # Subskrypcja /cmd_vel
        self.cmd_sub = self.create_subscription(
            Twist, '/cmd_vel', self.cmd_callback, 10)

        self.lin_vel = deque([0.0] * self.max_len, maxlen=self.max_len)
        self.current_lin = 0.0
        self.position = 0.0
        self.last_time = time.time()

    def cmd_callback(self, msg):
        self.current_lin = msg.linear.x

    def run(self):
        plt.ion()
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6, 5), gridspec_kw={'height_ratios': [2, 1]})
        fig.canvas.manager.set_window_title('Dashboard Robota')

        while rclpy.ok():
            rclpy.spin_once(self, timeout_sec=0.05)

            # Liczenie zmiany pozycji: droga = prędkość * czas
            now = time.time()
            dt = now - self.last_time
            self.last_time = now
            self.position += self.current_lin * dt

            self.lin_vel.append(self.current_lin)

            # Panel 1: Wykres prędkości liniowej
            ax1.clear()
            ax1.plot(self.lin_vel, color='green', linewidth=2)
            ax1.set_title('Predkosc liniowa (m/s)')
            ax1.set_ylim(-1.0, 1.0)
            ax1.grid(True)

            # Panel 2: Licznik pozycji
            ax2.clear()
            ax2.axis('off') # Ukrywamy osie, żeby wyglądało jak licznik
            ax2.set_title('Licznik pozycji (m)')

            if self.current_lin > 0:
                color = 'green'
                status = 'JAZDA DO PRZODU'
            elif self.current_lin < 0:
                color = 'red'
                status = 'JAZDA DO TYLU'
            else:
                color = 'gray'
                status = 'STOP'

            ax2.text(
                0.5, 0.55, f'{self.position:+.2f} m',
                fontsize=36, fontweight='bold', color=color,
                ha='center', va='center'
            )
            ax2.text(
                0.5, 0.15, status,
                fontsize=12, color=color,
                ha='center', va='center'
            )

            plt.tight_layout()
            plt.pause(0.1)

def main(args=None):
    rclpy.init(args=args)
    node = RobotDashboard()
    try:
        node.run()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()