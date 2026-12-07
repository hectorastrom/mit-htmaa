// ui.hpp: the sound-laser touchscreen UI (firmware port of beam_ui.py).
// Pages: Home menu -> Steering / Audio / Settings; the house icon (top right) returns Home.
//
// main.cpp defines the display object `lcd` and then #includes this file. Call uiBegin()
// once after lcd.init(), then uiTouch() every loop with the latest touch reading.
//
// Note: this panel's MISO isn't wired, so we never read pixels back from the screen. That
// rules out LovyanGFX's anti-aliased "smooth"/"wide" drawing calls; thick lines are drawn
// with triangles instead.
#pragma once
#include <cmath>
#include <cstdio>

// ---------------- look ----------------
const uint16_t BG     = lgfx::color565(12, 14, 18);
const uint16_t ACCENT = lgfx::color565(40, 120, 215);   // title, axes, icons, outlines
const uint16_t MARKER = lgfx::color565(230, 45, 45);    // steering diamond
const uint16_t DIM    = lgfx::color565(55, 65, 80);     // clickable box, idle buttons
const uint16_t TEXT   = lgfx::color565(215, 225, 240);

const lgfx::IFont* FONT_TITLE = &fonts::FreeSansBold12pt7b;
const lgfx::IFont* FONT_BTN   = &fonts::FreeSansBold9pt7b;
const lgfx::IFont* FONT_SMALL = &fonts::FreeSans9pt7b;

// ---------------- layout (same numbers as the pygame mock) ----------------
struct Box {
  int x, y, w, h;
  bool hit(int px, int py, int pad = 0) const {
    return px >= x - pad && px < x + w + pad && py >= y - pad && py < y + h + pad;
  }
  int cx() const { return x + w / 2; }
  int cy() const { return y + h / 2; }
};

enum Page { HOME, STEERING, AUDIO, SETTINGS };

const Box HOME_BTN = {294, 2, 22, 20};
const Box CANVAS   = {30, 28, 282, 178};                 // steering's clickable box
const Box MENU[3]  = {{10, 36, 92, 186}, {114, 36, 92, 186}, {218, 36, 92, 186}};
const char* const MENU_NAMES[3] = {"Steering", "Audio", "Settings"};
const Page MENU_PAGES[3] = {STEERING, AUDIO, SETTINGS};

const char* const TRACKS[] = {"1 kHz tone", "40 kHz carrier", "Sweep", "Music"};
const int N_TRACKS = 4;
Box trackBox(int i) { return {16, 36 + i * 46, 180, 38}; }
const Box PLAY_BTN = {212, 86, 92, 70};

// ---------------- state ----------------
Page page = HOME;
int targetX = -1, targetY = -1;     // steering target in canvas coords (-1 = none yet)
int track = 0;                      // selected audio source
bool playing = false;
bool waitForRelease = false;    // after a page change, ignore the finger until it lifts

LGFX_Sprite canvas(&lcd);           // off-screen image of the steering box (flicker-free redraws)

// TODO: once the array is characterised, turn canvas pixels into (steer angle, focal depth)
// and send the matching phase settings to the array.
// u = pixels right of the box's left edge, v = pixels up from its bottom edge.
void toPhysical(int u, int v, char* out, size_t n) {
  snprintf(out, n, "(%d, %d)", u, v);
}

// ---------------- drawing helpers ----------------
template <typename GFX>
void thickLine(GFX& g, float x0, float y0, float x1, float y1, float w, uint16_t col) {
  float dx = x1 - x0, dy = y1 - y0, len = sqrtf(dx * dx + dy * dy);
  if (len < 0.5f) return;
  float nx = -dy / len * w / 2, ny = dx / len * w / 2;   // half-width, perpendicular
  g.fillTriangle(x0 + nx, y0 + ny, x1 + nx, y1 + ny, x1 - nx, y1 - ny, col);
  g.fillTriangle(x0 + nx, y0 + ny, x1 - nx, y1 - ny, x0 - nx, y0 - ny, col);
}

void outlineBox(const Box& b, int radius, uint16_t col) {   // 2 px rounded outline
  lcd.drawRoundRect(b.x, b.y, b.w, b.h, radius, col);
  lcd.drawRoundRect(b.x + 1, b.y + 1, b.w - 2, b.h - 2, radius - 1, col);
}

void drawText(const char* s, int x, int y, const lgfx::IFont* font, uint16_t col,
              textdatum_t datum = textdatum_t::middle_center) {
  lcd.setFont(font);
  lcd.setTextColor(col);
  lcd.setTextDatum(datum);
  lcd.drawString(s, x, y);
}

void drawHouse(const Box& b, uint16_t col) {
  thickLine(lcd, b.x + 2, b.y + b.h / 2, b.cx(), b.y + 2, 2, col);
  thickLine(lcd, b.cx(), b.y + 2, b.x + b.w - 2, b.y + b.h / 2, 2, col);
  lcd.drawRect(b.x + 5, b.y + 9, b.w - 10, b.h - 10, col);
  lcd.drawRect(b.x + 6, b.y + 10, b.w - 12, b.h - 12, col);
}

void drawWheel(int cx, int cy, int r, uint16_t col) {      // pirate ship's wheel
  for (int k = 0; k < 8; k++) {
    float a = k * (float)M_PI / 4 + (float)M_PI / 8;
    float ex = cx + (r + 8) * cosf(a), ey = cy + (r + 8) * sinf(a);
    thickLine(lcd, cx, cy, ex, ey, 3, col);                 // spoke
    lcd.fillCircle(ex, ey, 3, col);                         // handle
  }
  lcd.fillArc(cx, cy, r, r - 3, 0, 360, col);               // rim
  lcd.fillCircle(cx, cy, r * 0.32f, col);                   // hub
  lcd.fillCircle(cx, cy, r * 0.12f, BG);
}

void drawSpeaker(int cx, int cy, int r, uint16_t col) {
  float x0 = cx - r * 0.9f;
  lcd.fillRect(x0, cy - r * 0.3f, r * 0.35f + 1, r * 0.6f + 1, col);           // magnet
  float xa = x0 + r * 0.35f, xb = x0 + r * 0.85f;                               // cone
  lcd.fillTriangle(xa, cy - r * 0.3f, xb, cy - r * 0.75f, xb, cy + r * 0.75f, col);
  lcd.fillTriangle(xa, cy - r * 0.3f, xb, cy + r * 0.75f, xa, cy + r * 0.3f, col);
  for (float k : {0.45f, 0.75f, 1.05f}) {                                       // sound waves
    int R = k * r;
    lcd.fillArc(xb, cy, R, R - 2, -45, 45, col);
  }
}

void drawCog(int cx, int cy, int r, uint16_t col, int teeth = 8) {
  const int n = teeth * 4;
  float px = 0, py = 0;
  for (int i = 0; i <= n; i++) {                            // fill as a fan of triangles
    float a = 2 * (float)M_PI * (i + 0.5f) / n;
    float rad = (i % 4 < 2) ? r : r * 0.72f;
    float x = cx + rad * cosf(a), y = cy + rad * sinf(a);
    if (i > 0) lcd.fillTriangle(cx, cy, px, py, x, y, col);
    px = x; py = y;
  }
  lcd.fillCircle(cx, cy, r * 0.32f, BG);
}

void titleBar(const char* title, bool showHome = true) {
  drawText(title, lcd.width() / 2, 13, FONT_TITLE, ACCENT);
  if (showHome) drawHouse(HOME_BTN, ACCENT);
}

// ---------------- pages ----------------
void drawHome() {
  titleBar("Home", false);
  for (int i = 0; i < 3; i++) {
    const Box& b = MENU[i];
    outlineBox(b, 8, ACCENT);
    int iy = b.y + 78;
    if (i == 0) drawWheel(b.cx(), iy, 28, ACCENT);
    if (i == 1) drawSpeaker(b.cx(), iy, 28, ACCENT);
    if (i == 2) drawCog(b.cx(), iy, 28, ACCENT);
    drawText(MENU_NAMES[i], b.cx(), b.y + b.h - 30, FONT_BTN, TEXT);
  }
}

void drawSteeringCanvas() {
  canvas.fillScreen(BG);
  canvas.drawRect(0, 0, CANVAS.w, CANVAS.h, DIM);
  if (targetX >= 0) {
    int tx = targetX, ty = targetY;
    canvas.fillTriangle(tx, ty - 5, tx + 5, ty, tx, ty + 5, MARKER);   // diamond = 2 triangles
    canvas.fillTriangle(tx, ty - 5, tx - 5, ty, tx, ty + 5, MARKER);

    char label[24];
    toPhysical(tx, CANVAS.h - ty, label, sizeof(label));
    int w = canvas.textWidth(label), h = canvas.fontHeight();
    int lx = tx + 9, ly = ty + 14 - h / 2;          // default: right of and just below
    if (lx + w > CANVAS.w - 2) lx = tx - 9 - w;     // near the right edge -> left side
    if (ly + h > CANVAS.h - 2) ly = ty - 8 - h;     // near the bottom -> above
    canvas.drawString(label, lx, ly);
  }
  canvas.pushSprite(CANVAS.x, CANVAS.y);
}

void drawSteering() {
  titleBar("Steering");
  const Box& c = CANVAS;
  lcd.fillRect(17, c.y, 2, c.h, ACCENT);                                     // z axis
  lcd.fillTriangle(18, c.y - 2, 14, c.y + 6, 22, c.y + 6, ACCENT);
  int ax = c.y + c.h + 11;                                                   // x axis
  lcd.fillRect(c.x, ax, c.w, 2, ACCENT);
  lcd.fillTriangle(c.x + c.w + 2, ax + 1, c.x + c.w - 6, ax - 3, c.x + c.w - 6, ax + 5, ACCENT);
  drawText("z", 8, c.cy(), FONT_SMALL, ACCENT);
  drawText("x", c.cx(), c.y + c.h + 24, FONT_SMALL, ACCENT);
  drawSteeringCanvas();
}

void drawAudioControls() {      // the parts that change: track list + play/stop button
  for (int i = 0; i < N_TRACKS; i++) {
    Box b = trackBox(i);
    bool sel = (i == track);
    lcd.fillRoundRect(b.x, b.y, b.w, b.h, 4, sel ? ACCENT : BG);
    if (!sel) lcd.drawRoundRect(b.x, b.y, b.w, b.h, 4, DIM);
    drawText(TRACKS[i], b.x + 10, b.cy(), FONT_BTN, sel ? BG : TEXT, textdatum_t::middle_left);
  }

  const Box& p = PLAY_BTN;
  lcd.fillRoundRect(p.x, p.y, p.w, p.h, 8, BG);
  outlineBox(p, 8, ACCENT);
  int cx = p.cx(), cy = p.cy();
  if (playing) lcd.fillRect(cx - 11, cy - 11, 22, 22, ACCENT);                        // stop
  else         lcd.fillTriangle(cx - 9, cy - 12, cx - 9, cy + 12, cx + 12, cy, ACCENT); // play
  lcd.fillRect(p.x, p.y + p.h + 4, p.w, 20, BG);
  drawText(playing ? "Playing" : "Stopped", cx, p.y + p.h + 14, FONT_SMALL, TEXT);
}

void drawAudio() {
  titleBar("Audio");
  drawAudioControls();
}

void drawSettings() {
  titleBar("Settings");
  drawCog(lcd.width() / 2, 105, 30, DIM);
  drawText("Nothing here yet", lcd.width() / 2, 165, FONT_BTN, TEXT);
}

void showPage(Page p) {
  page = p;
  waitForRelease = true;
  lcd.fillScreen(BG);
  switch (page) {
    case HOME:     drawHome();     break;
    case STEERING: drawSteering(); break;
    case AUDIO:    drawAudio();    break;
    case SETTINGS: drawSettings(); break;
  }
}

// ---------------- input ----------------
void uiBegin() {
  canvas.setColorDepth(16);
  canvas.createSprite(CANVAS.w, CANVAS.h);    // ~100 KB of RAM
  canvas.setFont(FONT_SMALL);
  canvas.setTextColor(TEXT);
  canvas.setTextDatum(textdatum_t::top_left);
  showPage(HOME);
  waitForRelease = false;
}

// touched/x/y: the latest reading from lcd.getTouch(). Buttons act on the moment of touch-down;
// the steering box follows your finger while you drag.
void uiTouch(bool touched, int x, int y) {
  static bool wasTouched = false;
  bool pressed = touched && !wasTouched;      // true only on the first frame of a touch
  wasTouched = touched;
  if (!touched) { waitForRelease = false; return; }
  if (waitForRelease) return;

  if (page == STEERING && CANVAS.hit(x, y)) {
    int tx = x - CANVAS.x, ty = y - CANVAS.y;
    if (tx != targetX || ty != targetY) {
      targetX = tx;
      targetY = ty;
      drawSteeringCanvas();
    }
    return;
  }
  if (!pressed) return;

  if (page != HOME && HOME_BTN.hit(x, y, 8)) {
    showPage(HOME);
  } else if (page == HOME) {
    for (int i = 0; i < 3; i++)
      if (MENU[i].hit(x, y)) showPage(MENU_PAGES[i]);
  } else if (page == AUDIO) {
    for (int i = 0; i < N_TRACKS; i++)
      if (trackBox(i).hit(x, y)) { track = i; drawAudioControls(); }
    if (PLAY_BTN.hit(x, y)) { playing = !playing; drawAudioControls(); }
  }
}
