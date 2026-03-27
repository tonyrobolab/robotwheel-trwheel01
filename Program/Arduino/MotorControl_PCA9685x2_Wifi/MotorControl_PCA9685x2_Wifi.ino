//--------------------------------------------------------------------------------
//  File      MotorControl_PCA9685x2_Wifi.ino
//
//  Version
//            v0.1  2026.03.05  Tony Kwon
//                Initial revision
//
//            v0.2  2026.03.13  Tony Kwon
//                Fix IP address
//--------------------------------------------------------------------------------

//--------------------------------------------------------------------------------
//  Configuration
//  
//  Microcontroller 
//  - esp8266 LOLIN(WeMos) D1 R1
//
//  Motor driver
//  - PCA9685 x 2
//--------------------------------------------------------------------------------

//--------------------------------------------------------------------------------
//  Serial communication
//--------------------------------------------------------------------------------
#define SERIAL_BAUD 115200

void setupSerial() {
  Serial.begin(SERIAL_BAUD);
  while(!Serial);
}

//--------------------------------------------------------------------------------
//  Wifi communication
//--------------------------------------------------------------------------------
#include <ESP8266WiFi.h>

const char* WIFI_SSID = "DLive_F7D6";
const char* WIFI_PASSWORD = "E001C1F7D5";
const int WIFI_PORT = 20000;

IPAddress local_ip(192, 168, 200, 100);
IPAddress gateway(192, 168, 200, 1);
IPAddress subnet(255, 255, 255, 0);
IPAddress dns(8, 8, 8, 8); 

WiFiServer wifiServer(WIFI_PORT);

void setupWifi() {
  /*
  Serial.print("Connecting to ");
  Serial.print(WIFI_SSID);
  WiFi.disconnect(true);
  delay(1000);
  */
  if(!WiFi.config(local_ip, gateway, subnet, dns)) {
    Serial.println("STA Failed to configure");
  }

  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  while(WiFi.status() != WL_CONNECTED){
    delay(500);
    Serial.print(".");
  }  
  Serial.println("");
  Serial.println("WiFi connected");
  Serial.print("IP Address: ");
  Serial.println(WiFi.localIP());

  wifiServer.begin();
}

//--------------------------------------------------------------------------------
//  Servo motor driver for PCA9685
//--------------------------------------------------------------------------------
#include <Adafruit_PWMServoDriver.h>

#define MOTOR_PWM_FREQ 50  // 50[Hz] frequency = 20[ms] period
#define MOTOR_CH_MAX 16

Adafruit_PWMServoDriver servoDriver0 = Adafruit_PWMServoDriver(0x40);
Adafruit_PWMServoDriver servoDriver1 = Adafruit_PWMServoDriver(0x41);

void setupMotor() {
  servoDriver0.begin();
  servoDriver0.setPWMFreq(MOTOR_PWM_FREQ);
  servoDriver0.setPWM(0, 0, 0);
  servoDriver0.setPWM(1, 0, 0);
  servoDriver0.setPWM(2, 0, 0);
  servoDriver0.setPWM(3, 0, 0);
  servoDriver0.setPWM(4, 0, 0);
  servoDriver0.setPWM(5, 0, 0);
  servoDriver0.setPWM(6, 0, 0);
  servoDriver0.setPWM(7, 0, 0);
  servoDriver0.setPWM(8, 0, 0);
  servoDriver0.setPWM(9, 0, 0);
  servoDriver0.setPWM(10, 0, 0);
  servoDriver0.setPWM(11, 0, 0);
  servoDriver0.setPWM(12, 0, 0);
  servoDriver0.setPWM(13, 0, 0);
  servoDriver0.setPWM(14, 0, 0);
  servoDriver0.setPWM(15, 0, 0);

  servoDriver1.begin();
  servoDriver1.setPWMFreq(MOTOR_PWM_FREQ);
  servoDriver1.setPWM(0, 0, 0);
  servoDriver1.setPWM(1, 0, 0);
  servoDriver1.setPWM(2, 0, 0);
  servoDriver1.setPWM(3, 0, 0);
  servoDriver1.setPWM(4, 0, 0);
  servoDriver1.setPWM(5, 0, 0);
  servoDriver1.setPWM(6, 0, 0);
  servoDriver1.setPWM(7, 0, 0);
  servoDriver1.setPWM(8, 0, 0);
  servoDriver1.setPWM(9, 0, 0);
  servoDriver1.setPWM(10, 0, 0);
  servoDriver1.setPWM(11, 0, 0);
  servoDriver1.setPWM(12, 0, 0);
  servoDriver1.setPWM(13, 0, 0);
  servoDriver1.setPWM(14, 0, 0);
  servoDriver1.setPWM(15, 0, 0);
}

//--------------------------------------------------------------------------------
//  RX state process
//--------------------------------------------------------------------------------
#define RX_STATE_START  0
#define RX_STATE_COUNT  1
#define RX_STATE_DATA   2

int rxState = RX_STATE_START;
int rxMotorCnt;
int rxDataCnt;
byte rxData[256];
byte rxDataPre = 0x00;

void processRxState(byte data) {
  //  'Start' state
  if(rxState == RX_STATE_START) {    
    if(rxDataPre == 0xFF && data == 0xFF) {
      rxState = RX_STATE_COUNT;              
    }

  //  'Count' state
  } else if(rxState == RX_STATE_COUNT) {
    if(data == 0xFF || data == 0x00) {
      rxState = RX_STATE_START;
    } else {
      rxMotorCnt = data;
      rxDataCnt = 0;
      rxState = RX_STATE_DATA;      
    }
 
  //  'Data' state
  } else if(rxState == RX_STATE_DATA) {
    if(rxDataPre == 0xFF && data == 0xFF) {
      rxState = RX_STATE_COUNT;      
    } else {      
      rxData[rxDataCnt] = data;
      rxDataCnt++;
      if((rxMotorCnt * 3) <= rxDataCnt) {
        /*
        for (int i = 0; i < rxMotorCnt; i++) {
          int motorTick = (((int)rxData[i * 2]) << 8) + rxData[(i * 2) + 1];
          servoDriver.setPWM(i, 0, motorTick);
        }
        */
        for(int i = 0; i < rxMotorCnt; i++) {
          int motorIndex = rxData[i * 3];
          int motorTick = (((int)rxData[(i * 3) + 1]) << 8) + rxData[(i * 3) + 2];
          if(0 <= motorIndex && motorIndex < 16) {
            servoDriver0.setPWM(motorIndex, 0, motorTick);
          } else if(16 <= motorIndex && motorIndex < 32){
            servoDriver1.setPWM(motorIndex - 16, 0, motorTick);
          } else {
            // Do nothing
          }
        }
        rxState = RX_STATE_START;
      }
    }

  //  Else
  } else {
    rxState = RX_STATE_START;
     
  }

  rxDataPre = data;
}

//--------------------------------------------------------------------------------
//  Setup
//--------------------------------------------------------------------------------
void setup() {
  setupSerial();
  setupMotor();
  setupWifi();
}

//--------------------------------------------------------------------------------
//  Loop
//--------------------------------------------------------------------------------
void loop() {
  WiFiClient client = wifiServer.available();
  if(client) {
    Serial.println("Client connected");
    while(client.connected()) {
      while(0 < client.available()) {
        byte data = client.read();
        processRxState(data);
      }
    }
    client.stop();
    Serial.println("\nClient disconnected");
  }
}