// Author: Hector Astrom

#include <Arduino.h>
#include <Adafruit_SSD1306.h>
#include <cassert>

#define SCREEN_WIDTH 128 // OLED display width, in pixels
#define SCREEN_HEIGHT 64 // OLED display height, in pixels
// According to docs 0x3D = 128x64 and 0x3C = 128x32
// However, my screen only responds to 0x3C and IS 128x64, so the docs seem wrong
#define SCREEN_ADDRESS 0x3C 
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1, 1700000UL, 1700000UL);

#define ACCELERATION = -9.8; // gravity

void loadPixel(int, int);

void setup() {
    // initialize display
    delay(50); // give it time to boot
    display.begin(SSD1306_SWITCHCAPVCC, SCREEN_ADDRESS);
    display.clearDisplay();
    display.display();
}

void loop() {
    display.clearDisplay();

    display.display(); // must be called after loading
}

void loadPixel(int x, int y) {
    // These asserts don't seem to do anything when I flash...
    assert(0 <= x < 128);
    assert(0 <= y < 64);
    display.drawPixel(x, y, SSD1306_WHITE);
}
