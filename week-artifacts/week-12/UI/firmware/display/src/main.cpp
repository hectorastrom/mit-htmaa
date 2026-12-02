#include <LovyanGFX.hpp>

// Tell LovyanGFX what hardware we have: an ILI9341 panel on an SPI bus.
class LGFX : public lgfx::LGFX_Device
{
    lgfx::Panel_ILI9341 panel;
    lgfx::Bus_SPI bus;

public:
    LGFX()
    {
        auto b = bus.config();
        b.spi_host = SPI2_HOST;  // the ESP32-S3's general-purpose SPI peripheral
        b.freq_write = 10000000; // 10 MHz while debugging (was 40 MHz)
        b.pin_sclk = D8;         // LCD SCK
        b.pin_mosi = D10;        // LCD SDI (MOSI)
        b.pin_miso = D9;         // shared MISO: only the touch chip's T_DO is wired here
        b.pin_dc = D5;           // LCD DC/RS
        bus.config(b);
        panel.setBus(&bus);

        auto p = panel.config();
        p.pin_cs = D6;  // LCD CS
        p.pin_rst = -1; // RESET is tied high with a 10k pull-up, no GPIO
        panel.config(p);

        setPanel(&panel);
    }
};

LGFX lcd;

// DEBUG build: the LED + serial prove the code is running; the screen should cycle colors.
void setup()
{
    Serial.begin(115200);
    pinMode(LED_BUILTIN, OUTPUT); // XIAO's orange user LED (GPIO21, on when LOW)
    delay(1000);                  // give the display (and serial monitor) time to come up
    lcd.init();
    lcd.setRotation(1);
    lcd.setTextColor(TFT_WHITE);
    lcd.setTextSize(3);
    lcd.setTextDatum(textdatum_t::middle_center);
}

void loop()
{
    static int n = 0;
    static const uint16_t colors[] = {TFT_RED, TFT_GREEN, TFT_BLUE};

    lcd.fillScreen(colors[n % 3]);
    lcd.drawNumber(n, lcd.width() / 2, lcd.height() / 2);
    digitalWrite(LED_BUILTIN, n % 2);
    Serial.printf("loop %d: fill sent\n", n);
    n++;
    delay(1000);
}