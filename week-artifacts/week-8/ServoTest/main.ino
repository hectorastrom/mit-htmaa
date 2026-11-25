// Code credit: Gemini web search
// Use the Arduino IDE with the ESP32Servo
// (https://madhephaestus.github.io/ESP32Servo/classESP32PWM.html) library
// installed 

#include <ESP32Servo.h>

Servo myServo;  // Create a servo object

// On the XIAO ESP32-S3 pin 1 corresponds to D0
const int servoPin = 1; 

void setup() {
  // Explicitly allocate hardware timers for the ESP32-S3
  ESP32PWM::allocateTimer(0);
  ESP32PWM::allocateTimer(1);
  ESP32PWM::allocateTimer(2);
  ESP32PWM::allocateTimer(3);

  // Set the standard servo frequency (50Hz)
  // This defines the rate of positional updates
  myServo.setPeriodHertz(50); 
  
  // Attach the servo using typical pulse-width limits (500us min, 2400us max)
  // This defines the range of motion
  myServo.attach(servoPin, 500, 2400); 
}

void loop() {
  // Sweep from 0 to 180 degrees
  for (int pos = 0; pos <= 180; pos += 1) {
    myServo.write(pos);
    delay(15);
  }
  
  // Sweep back from 180 to 0 degrees
  for (int pos = 180; pos >= 0; pos -= 1) {
    myServo.write(pos);
    delay(15);
  }
}
