#include <LovyanGFX.hpp>

// Tell LovyanGFX what hardware we have: an ILI9341 panel + XPT2046 touch chip on one SPI bus.
class LGFX : public lgfx::LGFX_Device
{
    lgfx::Panel_ILI9341 panel;
    lgfx::Bus_SPI bus;
    lgfx::Touch_XPT2046 touch;

public:
    LGFX()
    {
        auto b = bus.config();
        b.spi_host = SPI2_HOST;  // the ESP32-S3's general-purpose SPI peripheral
        b.freq_write = 40000000; // 40 MHz
        b.pin_sclk = D8;         // LCD SCK  (shared with T_CLK)
        b.pin_mosi = D10;        // LCD SDI  (shared with T_DIN)
        b.pin_miso = D9;         // only the touch chip's T_DO is wired here
        b.pin_dc = D5;           // LCD DC/RS
        bus.config(b);
        panel.setBus(&bus);

        auto p = panel.config();
        p.pin_cs = D6;  // LCD CS
        p.pin_rst = -1; // RESET tied to 3V3 (if you wire it to a GPIO, put that pin here)
        panel.config(p);

        auto t = touch.config();
        t.spi_host = SPI2_HOST; // same SPI bus as the display...
        t.bus_shared = true;    // ...so LovyanGFX takes turns between the two chips
        t.freq = 1000000;       // XPT2046 is slow: 1 MHz
        t.pin_sclk = D8;
        t.pin_mosi = D10;
        t.pin_miso = D9;
        t.pin_cs = D4;  // T_CS
        t.pin_int = D3; // T_IRQ (goes low while touched)
        // Raw ADC readings at the screen edges (calibration). Typical for these panels;
        // if touches land mirrored, swap a min/max pair; if axes are swapped, change offset_rotation.
        t.x_min = 300;
        t.x_max = 3900;
        t.y_min = 200;
        t.y_max = 3700;
        t.offset_rotation = 5;
        touch.config(t);
        panel.setTouch(&touch);

        setPanel(&panel);
    }
};

LGFX lcd;

void drawHello()
{
    lcd.setTextColor(TFT_WHITE);
    lcd.setTextSize(3);
    lcd.setTextDatum(textdatum_t::middle_center);
    lcd.drawString("Hello World", lcd.width() / 2, lcd.height() / 2);
}

void setup()
{
    delay(200); // let the display power up before we talk to it
    lcd.init();
    lcd.setRotation(1); // landscape: 320 wide x 240 tall
    lcd.fillScreen(TFT_BLACK);
    drawHello();
}

void loop()
{
    static int32_t px = -1, py = -1; // previous touch, so we can erase it
    int32_t x, y;

    if (lcd.getTouch(&x, &y) && (x != px || y != py))
    { // x, y already in screen pixels
        if (px >= 0)
            lcd.fillRect(px - 62, py - 8, 124, 38, TFT_BLACK); // erase old circle + label
        drawHello();                                           // in case the erase clipped it

        lcd.fillCircle(x, y, 6, TFT_RED);

        char label[16];
        snprintf(label, sizeof(label), "(%d, %d)", (int)x, (int)y);
        lcd.setTextSize(2);
        lcd.setTextDatum(textdatum_t::top_center); // (x, y) = top middle of the text
        lcd.drawString(label, x, y + 10);

        px = x;
        py = y;
    }
}