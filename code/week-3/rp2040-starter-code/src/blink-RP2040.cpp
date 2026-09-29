#define PIN_RED 17
#define PIN_GREEN 16
#define PIN_BLUE 25

#include <Arduino.h>

void setup()
{
    // enable all three
    pinMode(PIN_RED, OUTPUT);
    pinMode(PIN_GREEN, OUTPUT);
    pinMode(PIN_BLUE, OUTPUT);
    // HIGH = LED off (they're connected to VCC instead of ground)
    digitalWrite(PIN_RED, HIGH);
    digitalWrite(PIN_GREEN, HIGH);
    digitalWrite(PIN_BLUE, HIGH);
}

void loop()
{
    // blink the green LED only
    digitalWrite(PIN_GREEN, LOW);
    delay(500);
    digitalWrite(PIN_GREEN, HIGH);
    delay(500);
}
