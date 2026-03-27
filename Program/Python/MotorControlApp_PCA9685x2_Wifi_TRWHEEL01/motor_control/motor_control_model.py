# --------------------------------------------------------------------------------
#   File        motor_control_model.py
#
#   Version     v0.1  2026.03.09  Tony Kwon
#                   Initial revision
# --------------------------------------------------------------------------------

# --------------------------------------------------------------------------------
#   Import
# --------------------------------------------------------------------------------
import numpy as np

from .wifi_comm import WifiComm
from .serial_reader import SerialReader

# --------------------------------------------------------------------------------
#   Class - Motor
# --------------------------------------------------------------------------------
class Motor:
    def __init__(self, ticks, channel):
        self.tick = ticks[0]
        self.tick_init = ticks[0]
        self.tick_min = ticks[1]
        self.tick_max = ticks[2]
        self.channel = channel
        
    def set_channel(self, channel):
        self.channel = channel
        
    def set_tick(self, tick):
        self.tick = tick        
        
    def get_tick(self):
        return self.tick
        
    def get_tick_init(self):
        return self.tick_init

    def get_tick_min(self):
        return self.tick_min

    def get_tick_max(self):
        return self.tick_max
        
# --------------------------------------------------------------------------------
#   Class - MotorControlModel
# --------------------------------------------------------------------------------
MOTOR_LT = 1
MOTOR_RT = 2
MOTOR_LB = 3
MOTOR_RB = 4

ROTATION_STOP = 0
ROTATION_FORWARD = 1
ROTATION_BACKWARD = 2

SPEED_MAX = 2000
SPEED_DELTA = 20

X_MID = 509
Y_MID = 510
OFFSET = 20

class MotorControlModel:
    def __init__(self):
        # Comm
        self.comm = WifiComm()
        self.connected = False

        # Motors
        self.motors = []

        # Control
        self.speed = 0
        self.speed_max = SPEED_MAX
        self.speed_delta = SPEED_DELTA
        
        self.is_stop = True
        
    # ----------------------------------------
    # Communication
    # ----------------------------------------
    def connect(self, ip, port):
        ret = self.comm.connect(ip, port)
        if ret is True:
            self.connected = True
        else:
            self.connected = False
        return ret

    def disconnect(self):
        ret = self.comm.disconnect()
        if ret is True:
            self.connected = False
        return ret

    def is_connected(self):
        return self.connected

    # ----------------------------------------
    # Motor control
    # ----------------------------------------
    def add_motor(self, motor):
        self.motors.append(motor)

    def get_motor_cnt(self):
        return len(self.motors)

    def set_tick(self, index, tick):
        self.motors[index].set_tick(tick)
            
    def get_tick(self, index):
        return self.motors[index].get_tick()
        
    def get_tick_init(self, index):
        return self.motors[index].get_tick_init()
        
    def get_tick_min(self, index):
        return self.motors[index].get_tick_min()

    def get_tick_max(self, index):
        return self.motors[index].get_tick_max()
       
    def rotate_all(self):
        # Set comm data
        data = [0xFF, 0xFF, len(self.motors)]
        for motor in self.motors:
            data.append(0xFF & motor.channel)
            data.append(0xFF & (motor.tick >> 8))
            data.append(0xFF & motor.tick)

        print(data)

        # TX comm data
        if self.connected:
            self.comm.write_bytes(data)

    def rotate(self, index):
        # Set comm data
        data = [0xFF, 0xFF, 0x01]
        data.append(0xFF & self.motors[index].channel)
        data.append(0xFF & (self.motors[index].tick >> 8))
        data.append(0xFF & self.motors[index].tick)

        print(data)

        # TX comm data
        if self.connected:
            self.comm.write_bytes(data)      
        
    # ----------------------------------------
    # Robot Wheel Control
    # ----------------------------------------
    def set_speed_max(self, speed_max):
        self.speed_max = speed_max
        
    def set_speed_delta(self, speed_delta):
        self.speed_delta = speed_delta
        
    def upleft(self):
        print('Up Left')
        self.speed = self.speed + self.speed_delta
        if self.speed_max < self.speed:
            self.speed = self.speed_max
        self.dcmotor_moveforward(int(self.speed / 2), self.speed)   
        
    def up(self):       
        print('Up:' + str(self.speed))
        self.speed = self.speed + self.speed_delta
        if self.speed_max < self.speed:
            self.speed = self.speed_max
        self.dcmotor_moveforward(self.speed, self.speed)
        
    def upright(self):
        print('Up Right')
        self.speed = self.speed + self.speed_delta
        if self.speed_max < self.speed:
            self.speed = self.speed_max
        self.dcmotor_moveforward(self.speed, int(self.speed / 2))
        
    def left(self):
        print('Left' + str(self.speed))
        self.speed = self.speed + self.speed_delta
        if self.speed_max < self.speed:
            self.speed = self.speed_max
        self.dcmotor_turnleft(self.speed)    

    def stop(self):
        print('Stop')
        self.dcmotor_stop()
        
    def right(self):
        print('Right' + str(self.speed))
        self.speed = self.speed + self.speed_delta
        if self.speed_max < self.speed:
            self.speed = self.speed_max
        self.dcmotor_turnright(self.speed)
        
    def downleft(self):
        print('Down Left')
        self.speed = self.speed + self.speed_delta
        if self.speed_max < self.speed:
            self.speed = self.speed_max
        self.dcmotor_movebackward(int(self.speed / 2), self.speed)
        
    def down(self):
        print('Down:' + str(self.speed))
        self.speed = self.speed + self.speed_delta
        if self.speed_max < self.speed:
            self.speed = self.speed_max
        self.dcmotor_movebackward(self.speed, self.speed)
        
    def downright(self):
        print('Down Right')
        self.speed = self.speed + self.speed_delta
        if self.speed_max < self.speed:
            self.speed = self.speed_max
        self.dcmotor_movebackward(self.speed, int(self.speed / 2))
        
    def set_dcmotor(self, motor, rotation, speed):
        if motor == MOTOR_LT:
            if rotation == ROTATION_STOP:
                self.set_tick(0, 0)
                self.set_tick(1, 0)
            elif rotation == ROTATION_FORWARD:
                self.set_tick(0, speed)
                self.set_tick(1, 0)
            elif rotation == ROTATION_BACKWARD:
                self.set_tick(0, 0)
                self.set_tick(1, speed)
        elif motor == MOTOR_RT:
            if rotation == ROTATION_STOP:
                self.set_tick(2, 0)
                self.set_tick(3, 0)
            elif rotation == ROTATION_FORWARD:
                self.set_tick(2, speed)
                self.set_tick(3, 0)
            elif rotation == ROTATION_BACKWARD:
                self.set_tick(2, 0)
                self.set_tick(3, speed)
        elif motor == MOTOR_LB:
            if rotation == ROTATION_STOP:
                self.set_tick(4, 0)
                self.set_tick(5, 0)
            elif rotation == ROTATION_FORWARD:
                self.set_tick(4, speed)
                self.set_tick(5, 0)
            elif rotation == ROTATION_BACKWARD:
                self.set_tick(4, 0)
                self.set_tick(5, speed)
        elif motor == MOTOR_RB:
            if rotation == ROTATION_STOP:
                self.set_tick(6, 0)
                self.set_tick(7, 0)
            elif rotation == ROTATION_FORWARD:
                self.set_tick(6, speed)
                self.set_tick(7, 0)
            elif rotation == ROTATION_BACKWARD:
                self.set_tick(6, 0)
                self.set_tick(7, speed)
                
    def dcmotor_stop(self):
        self.set_dcmotor(MOTOR_LT, ROTATION_STOP, 0)
        self.set_dcmotor(MOTOR_RT, ROTATION_STOP, 0)
        self.set_dcmotor(MOTOR_LB, ROTATION_STOP, 0)
        self.set_dcmotor(MOTOR_RB, ROTATION_STOP, 0)
        self.rotate_all()
        
    def dcmotor_moveforward(self, speed_left, speed_right):
        self.set_dcmotor(MOTOR_LT, ROTATION_FORWARD, speed_left)
        self.set_dcmotor(MOTOR_RT, ROTATION_FORWARD, speed_right)
        self.set_dcmotor(MOTOR_LB, ROTATION_FORWARD, speed_left)
        self.set_dcmotor(MOTOR_RB, ROTATION_FORWARD, speed_right)
        self.rotate_all()

    def dcmotor_movebackward(self, speed_left, speed_right):
        self.set_dcmotor(MOTOR_LT, ROTATION_BACKWARD, speed_left)
        self.set_dcmotor(MOTOR_RT, ROTATION_BACKWARD, speed_right)
        self.set_dcmotor(MOTOR_LB, ROTATION_BACKWARD, speed_left)
        self.set_dcmotor(MOTOR_RB, ROTATION_BACKWARD, speed_right)
        self.rotate_all()        
        
    def dcmotor_turnleft(self, speed):
        self.set_dcmotor(MOTOR_LT, ROTATION_BACKWARD, speed)
        self.set_dcmotor(MOTOR_RT, ROTATION_FORWARD, speed)
        self.set_dcmotor(MOTOR_LB, ROTATION_BACKWARD, speed)
        self.set_dcmotor(MOTOR_RB, ROTATION_FORWARD, speed)
        self.rotate_all()
        
    def dcmotor_turnright(self, speed):        
        self.set_dcmotor(MOTOR_LT, ROTATION_FORWARD, speed)
        self.set_dcmotor(MOTOR_RT, ROTATION_BACKWARD, speed)
        self.set_dcmotor(MOTOR_LB, ROTATION_FORWARD, speed)
        self.set_dcmotor(MOTOR_RB, ROTATION_BACKWARD, speed)
        self.rotate_all()
        
    # ----------------------------------------
    # User Controller 
    # ----------------------------------------
    def usercon_connect(self, port):
        # Serial data read
        self.reader = SerialReader(port=port, baudrate=115200)
        self.reader.set_usercon02_handler(self.usercon02_handler)
        self.reader.set_usercon03_handler(self.usercon03_handler)

    def usercon_start(self, usercon02, usercon03):
        self.reader.start(usercon02, usercon03)
        
    def usercon_stop(self):
        self.reader.stop()
        self.stop()        
        
    def usercon02_handler(self, adc_raw):
        adc_min = [336, 367, 341, 346, 500]
        adc_max = [670, 702, 692, 687, 650]
        adc = [0, 0, 0, 0, 0]        
        for i in range(len(adc)):
            adc[i] = max(adc_min[i], min(adc_raw[i], adc_max[i]))
        
        tick_min = [294, 262, 294, 292, 340]
        tick_max = [510, 463, 510, 497, 446]
        tick = [0, 0, 0, 0, 0]
        for i in range(len(tick)):
            tick[i] = np.interp(adc[i], [adc_min[i], adc_max[i]], [tick_min[i], tick_max[i]])            
        tick[0] = (tick_max[0] - (tick[0] - tick_min[0]));
        tick[1] = (tick_max[1] - (tick[1] - tick_min[1]));
        tick[2] = (tick_max[2] - (tick[2] - tick_min[2]));

        tick_pwm = np.round(tick).astype(np.int64).tolist()

        self.set_tick(8, tick_pwm[0])
        self.set_tick(9, tick_pwm[1])    
        self.set_tick(10, tick_pwm[2])      
        self.set_tick(11, tick_pwm[3])      
        self.set_tick(12, tick_pwm[4])
        self.rotate_all()

    def usercon03_handler(self, x, y):
        if (X_MID - OFFSET) < x and x < (X_MID + OFFSET):
            updown = 0
        elif (X_MID + OFFSET) <= x:
            updown = 1
        elif x <= (X_MID - OFFSET):
            updown = -1           

        if (Y_MID - OFFSET) < y and y < (Y_MID + OFFSET):
            leftright = 0
        elif (Y_MID + OFFSET) <= y:
            leftright = 1
        elif y <= (Y_MID - OFFSET):
            leftright = -1
        
        if updown == 1:
            if leftright == -1:
                print('Up Left')
                self.upleft()
                self.is_stop = False
            elif leftright == 0:
                print('Up')
                self.up()
                self.is_stop = False
            elif leftright == 1:
                print('Up Right')
                self.upright()
                self.is_stop = False
            
        elif updown == 0:
            if leftright == -1:
                print('Left')
                self.left()
                self.is_stop = False
            elif leftright == 0:                
                if self.is_stop is False:
                    print('Stop')
                    self.stop()
                    self.is_stop = True
            elif leftright == 1:
                print('Right')
                self.right()
                self.is_stop = False
                
        elif updown == -1:
            if leftright == -1:
                print('Down Left')
                self.downleft()
                self.is_stop = False
            elif leftright == 0:
                print('Down')
                self.down()
                self.is_stop = False
            elif leftright == 1:
                print('Down Right')
                self.downright()
                self.is_stop = False    