#include <LovyanGFX.hpp>

// Tell LovyanGFX what hardware we have: an ILI9341 panel on an SPI bus.
class LGFX : public lgfx::LGFX_Device {
  lgfx::Panel_ILI9341 panel;
  lgfx::Bus_SPI bus;

public:
  LGFX() {
    auto b = bus.config();
    b.spi_host = SPI2_HOST;     // the ESP32-S3's general-purpose SPI peripheral
    b.freq_write = 40000000;    // 40 MHz
    b.pin_sclk = D8;            // LCD SCK
    b.pin_mosi = D10;           // LCD SDI (MOSI)
    b.pin_miso = D9;            // LCD SDO (MISO)
    b.pin_dc   = D1;            // LCD DC/RS
    bus.config(b);
    panel.setBus(&bus);

    auto p = panel.config();
    p.pin_cs  = D0;             // LCD CS
    p.pin_rst = D2;             // LCD RESET
    panel.config(p);

    setPanel(&panel);
  }
};

LGFX lcd;

void setup() {
  lcd.init();
  lcd.setRotation(1);                          // landscape: 320 wide x 240 tall
  lcd.fillScreen(TFT_BLACK);
  lcd.setTextColor(TFT_WHITE);
  lcd.setTextSize(3);
  lcd.setTextDatum(textdatum_t::middle_center); // (x, y) below = center of the text
  lcd.drawString("Hello World", lcd.width() / 2, lcd.height() / 2);
}

void loop() {}
