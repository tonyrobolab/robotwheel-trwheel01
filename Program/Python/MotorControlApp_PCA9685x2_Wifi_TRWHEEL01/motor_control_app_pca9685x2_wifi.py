# --------------------------------------------------------------------------------
#   File        motor_control_app_pca9685x2_wifi.py
#
#   Version     v0.1  2026.03.05  Tony Kwon
#                   Initial revision
# --------------------------------------------------------------------------------

# --------------------------------------------------------------------------------
#   Import
# --------------------------------------------------------------------------------
import sys
from PySide6.QtWidgets import (
    QApplication,
)
from motor_control.motor_control import MotorControl

# --------------------------------------------------------------------------------
#   Run
# --------------------------------------------------------------------------------
if __name__ == '__main__':
    # Set configuration data
    motor_cnt = 13
    motor_ticks = [
        #Init   Min     Max
        [0,     0,      4095],
        [0,     0,      4095],
        [0,     0,      4095],
        [0,     0,      4095],
        [0,     0,      4095],
        [0,     0,      4095],
        [0,     0,      4095],
        [0,     0,      4095],
        [402,   294,    510],
        [362,   262,    463],   
        [402,   294,    510],
        [394,   292,    497],
        [357,   340,    446]
    ]

    motor_index = [
        0,
        1,
        2,
        3,
        4,
        5,
        6,
        7,
        16,
        17,
        18,
        19,
        20
    ]

    # Init application
    app = QApplication(sys.argv)
    control = MotorControl(motor_cnt, motor_ticks, motor_index)
    control.show()
    sys.exit(app.exec())
