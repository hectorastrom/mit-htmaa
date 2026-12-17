// Sound-laser touchscreen UI on a XIAO ESP32S3 + 2.8" ILI9341/XPT2046 display.
// This file sets up the hardware; SYNC/CMD generation for the modules lives in source.hpp,
// all pages and touch handling in ui.hpp.
#include <LovyanGFX.hpp>

// ---------- hardware: ILI9341 panel + XPT2046 touch on one SPI bus ----------
class LGFX : public lgfx::LGFX_Device {
  lgfx::Panel_ILI9341 panel;
  lgfx::Bus_SPI bus;
  lgfx::Touch_XPT2046 touch;

public:
  LGFX() {
    auto b = bus.config();
    b.spi_host = SPI2_HOST;
    b.freq_write = 40000000;
    b.pin_sclk = D8;            // SCK  (shared with T_CLK)
    b.pin_mosi = D10;           // SDI  (shared with T_DIN)
    b.pin_miso = D9;            // only T_DO is wired here; the LCD's SDO is left unconnected
    b.pin_dc   = D5;
    bus.config(b);
    panel.setBus(&bus);

    auto p = panel.config();
    p.pin_cs  = D6;
    p.pin_rst = -1;             // RESET tied to 3V3 (if you wire it to a GPIO, put that pin here)
    panel.config(p);

    auto t = touch.config();
    t.spi_host = SPI2_HOST;
    t.bus_shared = true;
    t.freq = 1000000;
    t.pin_sclk = D8;
    t.pin_mosi = D10;
    t.pin_miso = D9;
    t.pin_cs   = D4;
    t.pin_int  = D3;
    t.x_min = 300;  t.x_max = 3900;   // touch calibration (raw ADC values at the edges)
    t.y_min = 200;  t.y_max = 3700;
    t.offset_rotation = 5;            // touch axes are rotated vs. the display on this panel
    touch.config(t);
    panel.setTouch(&touch);

    setPanel(&panel);
  }
};

LGFX lcd;
#include "source.hpp" // drives SYNC (D1) + CMD (D0) to the modules, music from sd
#include "ui.hpp"   // uses `lcd` and `want` - this is really the main file

void setup() {
  delay(200);                 // let the display power up before we talk to it
  lcd.init();
  lcd.setRotation(1);         // landscape: 320 x 240
  sourceBegin();
  uiBegin();
}

void loop() {
  sourcePoll();               // tops up the music ring from the sd card
  uiPoll();
  int32_t x = 0, y = 0;
  bool touched = lcd.getTouch(&x, &y);
  uiTouch(touched, x, y);
}
