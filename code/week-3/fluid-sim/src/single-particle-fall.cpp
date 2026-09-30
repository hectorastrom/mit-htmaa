// Author: Hector Astrom
// Date: 09/29/2026

#include <Arduino.h>
#include <Adafruit_SSD1306.h>
#include <Wire.h> // I2C for display
#include <cassert> // for bounds assertion (doesn't work?)
#include <algorithm> // for min

#define SCREEN_WIDTH 128 // OLED display width, in pixels
#define SCREEN_HEIGHT 64 // OLED display height, in pixels
// According to docs 0x3D = 128x64 and 0x3C = 128x32
// However, my screen only responds to 0x3C and IS 128x64, so the docs seem wrong
#define SCREEN_ADDRESS 0x3C 
// Display overclocked to I2C rate of 1.7MHz (works?)
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1, 1700000UL, 1700000UL);

const float BOUNDS[4] = {0.0f, 127.0f, 0.0f, 63.0f}; // L, R, T, B
const float ACCEL[2] = {0.0f, 9.8f}; // gravity
const float DAMP_COEFF = 0.85f;
const float DT = 0.02f;
// global vars of single particle state
float vel[2] = {0.0f, 0.0f};
float pos[2] = {32.0f, 32.0f};
enum CollisionState {
    No_Collision,
    Colliding_0, // colliding with left or top 
    Colliding_1 // colliding with right or bottom
};
CollisionState states[2] = {No_Collision, No_Collision};

void loadPixel(int, int);

// Simulation helpers
// All refer to the global vars of vel and pos
void update_state();
void update_vel();
void update_pos();

void setup() {
    // initialize display
    delay(50); // 50ms: time for display boot
    display.begin(SSD1306_SWITCHCAPVCC, SCREEN_ADDRESS);
    display.clearDisplay();
    display.display();
}

void loop() {
    display.clearDisplay();
    update_state();
    update_vel();
    update_pos();
    int x = static_cast<int>(pos[0]);
    int y = static_cast<int>(pos[1]);
    loadPixel(x, y);
    display.display(); // must be called after loading
    delay(1); // ms (artifically reduce refresh rate)
}

void loadPixel(int x, int y) {
    // These asserts don't seem to do anything when I flash...
    assert(0 <= x && x < 128);
    assert(0 <= y && y < 64);
    display.drawPixel(x, y, SSD1306_WHITE);
}

// update state with current collision state based on pos
void update_state() {
    if (pos[0] <= BOUNDS[0]) {
       states[0] = Colliding_0; 
    } else if (pos[0] >= BOUNDS[1]) {
        states[0] = Colliding_1;
    } else {
        states[0] = No_Collision;
    }

    if (pos[1] <= BOUNDS[2]) {
        states[1] = Colliding_0;
    } else if (pos[1] >= BOUNDS[3]) {
        states[1] = Colliding_1;
    } else {
        states[1] = No_Collision;
    }
}

void update_vel() {
    if (states[0] == No_Collision) {
        vel[0] += ACCEL[0] * DT;
    } else {
        // Bounce on direction change
        vel[0] = -vel[0] * DAMP_COEFF;
    }
    if (states[1] == No_Collision) {
        vel[1] += ACCEL[1] * DT;
    } else {
        vel[1] = -vel[1] * DAMP_COEFF;
    }
}

void update_pos() {
    // min and max only work with same type
    float new_x = pos[0] + vel[0] * DT;
    float new_y = pos[1] + vel[1] * DT;
    // bound to min(127, max(0, new_vel))
    pos[0] = std::min(BOUNDS[1], std::max(BOUNDS[0], new_x));
    pos[1] = std::min(BOUNDS[3], std::max(BOUNDS[2], new_y));
}