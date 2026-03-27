//--------------------------------------------------------------------------------
//  File        AnalogIn_SerialOut_Ch7.ino
//
//  Version     v0.1  2026.03.17  Tony Kwon
//                  Initial revision
//--------------------------------------------------------------------------------

//--------------------------------------------------------------------------------
//  Serial communication
//--------------------------------------------------------------------------------
#define SERIAL_BAUD 115200

void setupSerial() {
  Serial.begin(SERIAL_BAUD);
  while (! Serial);
}

//--------------------------------------------------------------------------------
//  Setup
//--------------------------------------------------------------------------------
void setup() {
  setupSerial();
}

//--------------------------------------------------------------------------------
//  Loop
//--------------------------------------------------------------------------------
void loop() {
  // Read ADC value
  int adc0 = analogRead(A0); 
  int adc1 = analogRead(A1);
  int adc2 = analogRead(A2);
  int adc3 = analogRead(A3);
  int adc4 = analogRead(A4);
  int adc5 = analogRead(A5);
  int adc6 = analogRead(A6);

  // Print to Serial
  Serial.println(String(adc0) + "," + String(adc1) + "," + String(adc2) + "," + 
                 String(adc3) + "," + String(adc4) + "," + String(adc5) + "," + 
                 String(adc6));

  delay(20);
}