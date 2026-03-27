import serial
import threading
import numpy as np

class SerialReader:
    def __init__(self, port, baudrate):
        self.ser = serial.Serial(port, baudrate, timeout=1)

        self.alive = False
        self.thread = threading.Thread(target=self._read_loop, daemon=True)
        self.thread.start()
        
        self.usercon02 = False
        self.usercon03 = False
        self.usercon02_handler = None
        self.usercon03_handler = None        
        
    def set_usercon02_handler(self, usercon02_handler):
        self.usercon02_handler = usercon02_handler

    def set_usercon03_handler(self, usercon03_handler):
        self.usercon03_handler = usercon03_handler
        
    def start(self, usercon02, usercon03):
        print('Start')        
        self.usercon02 = usercon02
        self.usercon03 = usercon03
        self.ser.reset_input_buffer()
        self.ser.reset_output_buffer()
        self.alive = True

    def stop(self):
        print('Stop')
        self.alive = False
        
    def _read_loop(self):
        while True:
            if self.alive:
                if self.ser.readable():
                    try:                    
                        line = self.ser.readline().decode('utf-8').strip()                        
                        if line:
                            self.on_data_received(line)
                    except:
                        pass

    def on_data_received(self, line):
        try:
            data = [int(x.strip()) for x in line.split(',')]            
            
            if 7 <= len(data):
                if self.usercon02 is True and self.usercon03 is True:
                    self.usercon02_handler(data)
                    self.usercon03_handler(data[5], data[6])
                    
                elif self.usercon02 is True and self.usercon03 is False:
                    self.usercon02_handler(data)
                    
                elif self.usercon02 is False and self.usercon03 is True:
                    self.usercon03_handler(data[0], data[1])
  
        except ValueError:
            print(f'Parsing Erorr: {data}')




if __name__ == "__main__":
    reader = SerialReader(port='COM6', baudrate=115200)
    reader.start()

    try:
        while True:
            pass 
    except KeyboardInterrupt:
        reader.stop()
        print('Stop')