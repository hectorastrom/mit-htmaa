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
int particle_count = 750;

const float BOUNDS[4] = {0.0f, 127.0f, 0.0f, 63.0f}; // L, R, T, B
const float DAMP_COEFF = 0.85f;
const float DT = 0.02f;
float ACCEL[2] = {0.0f, 9.8f}; // overall acceleration; adjusted by QPAD

// OLED helper
void loadPixel(float, float);

// Simulation helpers
// Each operates on a single particle
void update_vel(Particle &p);
void update_pos(Particle &p);
void bounce(float &pos, float &vel, float lo, float hi, bool &collided);

// QPAD helper
#define N_TOUCH 6
#define THRESHOLD 6
int touch_pins[N_TOUCH] = {3, 4, 2, 27, 1, 26};
enum QPinMap {
    No_Pin = 0,
    Q0 = 1,
    Q1 = 2,
    Q2 = 3,
    Q3 = 4,
    Q4 = 5,
    Q5 = 6
};
QPinMap detectTouch();

// initialize rng
// seed from the RP2040's hardware RNG
std::mt19937 gen(rp2040.hwrand32());
std::uniform_int_distribution<> distr(0, 32);

// ----------------------

void setup() {
    // Serial port for debugging touch
    Serial.begin(0);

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
    // delay(1); // ms (artifically reduce refresh rate)

    // Thought to do this on a separate thread, but does not seem necessary
    // (delay is only 25us to discharge)
    QPinMap touched_pin = detectTouch();
    // char print_buffer[30];
    // sprintf(print_buffer, "%d\n", touched_pin);
    // Serial.println(print_buffer);
    switch (touched_pin) {
        case Q3:
            ACCEL[0] += -0.1f;
            break;
        case Q4:
            ACCEL[0] += 0.1f;
            break;
        case Q2:
            ACCEL[1] += 1.0f; // positive = go down
            break;
        case Q5: 
            ACCEL[1] += -1.0f; // negative = go up
            break;
        case Q0: // the break everything button: randomize positional offsets (-16 to 15)
            for (int i = 0; i < particle_count; i++) {
                Particle &p = particles[i];
                int random_offset = distr(gen);
                p.x += -16 + random_offset;
                p.y += -16 + random_offset;
            }
            break;
        default: break;
    }
}

void loadPixel(float x, float y) {
    int x_int = static_cast<int>(floorf(x));
    int y_int = static_cast<int>(floorf(y));
    display.drawPixel(x_int, y_int, SSD1306_WHITE);
}

// Detects capacitive touch on a SINGLE pad
// Returns the first (iterated through 1-6, mapping sorta unknown) touched pad
// Assumption that one pad is touched at a time is valid
// Run this on a separate core as it has a 25us delay each cycle
QPinMap detectTouch() {
    int t;
    int t_max = 200;
    int p;

    // Loop through all pins
    for (int i = 0; i < N_TOUCH; i++)
    {
        p = touch_pins[i];

        pinMode(p, OUTPUT);       // set pin as an output
        digitalWriteFast(p, LOW); // faster pin write
        delayMicroseconds(25);    // discharge pin to 0V

        pinMode(p, INPUT_PULLUP); // release pin from LOW to start charging through pull up

        // measure time to rise
        t = 0;
        while (!digitalReadFast(p) && t < t_max)
        {
            // Keep accumulating t while pin is low until t_max
            t++;
        }
        // If rise time > empirically chosen THRESHOLD, call that touched!
        if (t > THRESHOLD) {
            return static_cast<QPinMap>(i+1);
        }
    }
    return No_Pin;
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
