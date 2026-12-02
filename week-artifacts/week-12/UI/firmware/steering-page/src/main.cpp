// Steering page for the sound-laser UI (port of the pygame mock, beam_ui.py).
// Tap or drag inside the box: a red diamond marks the target, with its coordinates beside it.
#include <LovyanGFX.hpp>

// ---------- hardware: ILI9341 panel + XPT2046 touch on one SPI bus ----------
class LGFX : public lgfx::LGFX_Device
{
    lgfx::Panel_ILI9341 panel;
    lgfx::Bus_SPI bus;
    lgfx::Touch_XPT2046 touch;

public:
    LGFX()
    {
        auto b = bus.config();
        b.spi_host = SPI2_HOST;
        b.freq_write = 40000000;
        b.pin_sclk = D8;
        b.pin_mosi = D10;
        b.pin_miso = D9;
        b.pin_dc = D5;
        bus.config(b);
        panel.setBus(&bus);

        auto p = panel.config();
        p.pin_cs = D6;
        p.pin_rst = -1;
        panel.config(p);

        auto t = touch.config();
        t.spi_host = SPI2_HOST;
        t.bus_shared = true;
        t.freq = 1000000;
        t.pin_sclk = D8;
        t.pin_mosi = D10;
        t.pin_miso = D9;
        t.pin_cs = D4;
        t.pin_int = D3;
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
LGFX_Sprite canvas(&lcd); // off-screen image of the clickable box: redraw it, then push it in one go (no flicker)

// ---------- look & layout (same numbers as the pygame mock) ----------
const uint16_t BG = lgfx::color565(12, 14, 18);
const uint16_t ACCENT = lgfx::color565(40, 120, 215); // title, axes, icons
const uint16_t MARKER = lgfx::color565(230, 45, 45);  // target diamond
const uint16_t DIM = lgfx::color565(55, 65, 80);      // clickable-box outline
const uint16_t TEXT = lgfx::color565(215, 225, 240);

const int CX = 30, CY = 28, CW = 282, CH = 178; // clickable box: x 30..311, y 28..205

// TODO: once the array is characterised, turn canvas pixels into (steer angle, focal depth).
// u = pixels right of the box's left edge, v = pixels up from its bottom edge.
void toPhysical(int u, int v, char *out, size_t n)
{
    snprintf(out, n, "(%d, %d)", u, v);
}

// ---------- drawing ----------
void drawStatic()
{ // everything that never changes: title, home icon, axes
    lcd.fillScreen(BG);
    lcd.setTextColor(ACCENT);
    lcd.setTextDatum(textdatum_t::middle_center);

    lcd.setFont(&fonts::FreeSansBold12pt7b);
    lcd.drawString("Steering", lcd.width() / 2, 13);

    // home icon (not wired up yet: there's only one page so far)
    lcd.drawLine(296, 12, 305, 4, ACCENT);
    lcd.drawLine(296, 13, 305, 5, ACCENT);
    lcd.drawLine(305, 4, 314, 12, ACCENT);
    lcd.drawLine(305, 5, 314, 13, ACCENT);
    lcd.drawRect(299, 11, 12, 10, ACCENT);
    lcd.drawRect(300, 12, 10, 8, ACCENT);

    // z axis (up the left side) and x axis (along the bottom), 2 px wide with arrowheads
    lcd.fillRect(17, CY, 2, CH, ACCENT);
    lcd.fillTriangle(18, CY - 2, 14, CY + 6, 22, CY + 6, ACCENT);
    lcd.fillRect(CX, CY + CH + 11, CW, 2, ACCENT);
    lcd.fillTriangle(CX + CW + 2, CY + CH + 12, CX + CW - 6, CY + CH + 8, CX + CW - 6, CY + CH + 16, ACCENT);

    lcd.setFont(&fonts::FreeSans9pt7b);
    lcd.drawString("z", 8, CY + CH / 2);
    lcd.drawString("x", CX + CW / 2, CY + CH + 24);
}

void drawCanvas(int tx, int ty)
{ // tx, ty = target in canvas coords, or -1 for none
    canvas.fillScreen(BG);
    canvas.drawRect(0, 0, CW, CH, DIM);

    if (tx >= 0)
    {
        canvas.fillTriangle(tx, ty - 5, tx + 5, ty, tx, ty + 5, MARKER); // diamond = two triangles
        canvas.fillTriangle(tx, ty - 5, tx - 5, ty, tx, ty + 5, MARKER);

        char label[24];
        toPhysical(tx, CH - ty, label, sizeof(label));
        int w = canvas.textWidth(label), h = canvas.fontHeight();
        int lx = tx + 9, ly = ty + 14 - h / 2; // default: right of and just below the diamond
        if (lx + w > CW - 2)
            lx = tx - 9 - w; // near the right edge -> put it on the left
        if (ly + h > CH - 2)
            ly = ty - 8 - h; // near the bottom -> put it above
        canvas.drawString(label, lx, ly);
    }
    canvas.pushSprite(CX, CY);
}

// ---------- main ----------
void setup()
{
    delay(200);
    lcd.init();
    lcd.setRotation(1); // landscape: 320 x 240

    canvas.setColorDepth(16);
    canvas.createSprite(CW, CH); // ~100 KB of RAM
    canvas.setFont(&fonts::FreeSans9pt7b);
    canvas.setTextColor(TEXT);
    canvas.setTextDatum(textdatum_t::top_left);

    drawStatic();
    drawCanvas(-1, -1);
}

void loop()
{
    static int32_t lastX = -1, lastY = -1;
    int32_t x, y;

    if (lcd.getTouch(&x, &y) && x >= CX && x < CX + CW && y >= CY && y < CY + CH // only inside the box
        && (x != lastX || y != lastY))
    { // only redraw when it moved
        lastX = x;
        lastY = y;
        drawCanvas(x - CX, y - CY);
    }
}