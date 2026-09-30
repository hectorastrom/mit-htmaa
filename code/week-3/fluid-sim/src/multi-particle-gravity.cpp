// Author: Hector Astrom

#include <Arduino.h>
#include <Adafruit_SSD1306.h>
#include <Wire.h> // I2C for display
#include <cassert> // for bounds assertion (doesn't work?)
#include <algorithm> // for min
#include <random> // for random start pos

#define SCREEN_WIDTH 128 // OLED display width, in pixels
#define SCREEN_HEIGHT 64 // OLED display height, in pixels
#define SCREEN_ADDRESS 0x3C 
// Display overclocked to I2C rate of 1.7MHz (works?)
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1, 1700000UL, 1700000UL);

struct Particle {
    float x, y;
    float vx, vy;
    bool collide_vert;
    bool collide_horiz;
};

const int MAX_PARTICLES = 1000;
Particle particles[MAX_PARTICLES];
int particle_count = 300;

const float BOUNDS[4] = {0.0f, 127.0f, 0.0f, 63.0f}; // L, R, T, B
const float ACCEL[2] = {0.0f, 9.8f}; // gravity
const float DAMP_COEFF = 0.85f;
const float DT = 0.02f;

void loadPixel(float, float);

// Simulation helpers
// Each operates on a single particle
void update_vel(Particle &p);
void update_pos(Particle &p);
void bounce(float &pos, float &vel, float lo, float hi, bool &collided);

void setup() {
    // initialize rng
    // seed from the RP2040's hardware RNG
    std::mt19937 gen(rp2040.hwrand32());
    std::uniform_int_distribution<> distr(0,32);

    // initialize display
    delay(50); // 50ms: time for display boot
    display.begin(SSD1306_SWITCHCAPVCC, SCREEN_ADDRESS);
    display.clearDisplay();
    // Spawn particles
    for (int i = 0; i < particle_count; i++) {
        Particle &p = particles[i];
        p.x = i % 127; // very expensive?
        p.y = distr(gen);
        loadPixel(p.x, p.y);
    }
    display.display();
}

void loop() {
    display.clearDisplay();
    // TODO: looping through in same order each time is generally a bad idea, 
    // since it biases some particles
    for (int i = 0; i < particle_count; i++) {
        Particle &p = particles[i];
        update_vel(p);
        update_pos(p);
        loadPixel(p.x, p.y);
    }
    display.display(); // must be called after loading
    delay(1); // ms (artifically reduce refresh rate)
}

void loadPixel(float x, float y) {
    int x_int = static_cast<int>(floorf(x));
    int y_int = static_cast<int>(floorf(y));
    display.drawPixel(x_int, y_int, SSD1306_WHITE);
}

// apply acceleration (gravity) to velocity
void update_vel(Particle &p) {
    p.vx += ACCEL[0] * DT;
    p.vy += ACCEL[1] * DT;
}

// integrate position, then resolve any wall collisions
void update_pos(Particle &p) {
    p.x += p.vx * DT;
    p.y += p.vy * DT;
    bounce(p.x, p.vx, BOUNDS[0], BOUNDS[1], p.collide_horiz);
    bounce(p.y, p.vy, BOUNDS[2], BOUNDS[3], p.collide_vert);
}

// if pos left [lo, hi], reflect it back across the wall and reverse + damp vel.
// the overshoot is damped too, since it's distance traveled after the bounce
void bounce(float &pos, float &vel, float lo, float hi, bool &collided) {
    collided = false;
    if (pos < lo) {
        // only apply bounce on the distance it OVERTRAVELLED past the floor
        pos = lo + (lo - pos) * DAMP_COEFF;
        vel = -vel * DAMP_COEFF;
        collided = true;
    } else if (pos > hi) {
        pos = hi - (pos - hi) * DAMP_COEFF;
        vel = -vel * DAMP_COEFF;
        collided = true;
    }
}
