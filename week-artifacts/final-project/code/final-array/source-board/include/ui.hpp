// ui.hpp: the sound-laser touchscreen UI (firmware port of beam_ui.py).
// Pages: Home menu -> Steering / Audio / Settings; the house button (top right) returns Home.
//
// main.cpp defines the display object `lcd`, includes source.hpp (SYNC/CMD generation) and
// then this file. Call uiBegin() once after lcd.init() and sourceBegin(), then every loop:
// sourcePoll(), uiPoll(), uiTouch() with the latest touch reading.
//
// Every control just edits `want` (source.hpp) and calls sourceChanged(), which rebuilds
// the CMD stream the modules follow.
//
// Note: this panel's MISO isn't wired, so we never read pixels back from the screen. That
// rules out LovyanGFX's anti-aliased "smooth"/"wide" drawing calls; thick lines are drawn
// with triangles instead. The GFX fonts are ascii only, so no degree sign.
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

// ---------------- layout ----------------
struct Box {
  int x, y, w, h;
  bool hit(int px, int py, int pad = 0) const {
    return px >= x - pad && px < x + w + pad && py >= y - pad && py < y + h + pad;
  }
  int cx() const { return x + w / 2; }
  int cy() const { return y + h / 2; }
};

enum Page { HOME, STEERING, AUDIO, SETTINGS };

const int TITLE_Y = 22;
const Box HOME_BTN = {258, 0, 62, 46};                   // big: the whole top-right corner
const Box CANVAS   = {30, 52, 282, 154};                 // steering's clickable box
const Box MENU[3]  = {{10, 46, 92, 180}, {114, 46, 92, 180}, {218, 46, 92, 180}};
const char* const MENU_NAMES[3] = {"Steering", "Audio", "Settings"};
const Page MENU_PAGES[3] = {STEERING, AUDIO, SETTINGS};

// audio sources, in list order: the tones, bach, then every song on the sd card (or one
// greyed-out row saying why there are none; tapping it retries the card).
// tones must fit the pico's gate: 40 kHz / (2 f) has to divide 400 (100, 200, 400, 500,
// 800, 1000, 2000 Hz ...) or the pico ignores it.
const int TONES[] = {200, 1000};
const char* const TONE_NAMES[] = {"200 Hz tone", "1 kHz tone"};
const int N_TONES = 2;
const int FIRST_SONG = N_TONES + 1;      // after the tones and bach
const int VISIBLE = 4;                   // list rows on screen, the rest scroll
Box trackBox(int r) { return {10, 50 + r * 40, 190, 34}; }   // r = row on screen
const Box UP_BTN   = {210, 48, 100, 34};
const Box PLAY_BTN = {210, 88, 100, 70};
const Box DOWN_BTN = {210, 164, 100, 34};
int listTop = 0;                         // first track shown

int trackCount() { return FIRST_SONG + (songCount() ? songCount() : 1); }

const Box SLIDER    = {20, 84, 280, 40};                 // volume slider touch area
const int SLIDER_X0 = 34, SLIDER_X1 = 286, SLIDER_Y = 104;
const Box APOD_ROW  = {10, 140, 300, 48};                // whole row toggles apodization
const Box APOD_SW   = {246, 149, 54, 30};

// ---------------- state ----------------
Page page = HOME;
int targetX = -1, targetY = -1;     // steering target in canvas coords (-1 = none yet)
bool waitForRelease = false;        // after a page change, ignore the finger until it lifts
bool draggingSlider = false;
bool draggingCanvas = false;        // steering: angle goes out live, depth once the finger lifts
int dragDepth = 0;                  // depth index under the finger while dragging
int sliderW = 0;                    // volume shown while dragging, sent on release

LGFX_Sprite canvas(&lcd);           // off-screen image of the steering box (flicker-free redraws)

// canvas point -> steering angle. the array sits at the middle of the bottom edge, so the
// angle is from straight up (+ = toward the right). u, v = pixels from the array centre.
int toAngle(int tx, int ty) {
  float u = tx - CANVAS.w / 2.0f, v = (CANVAS.h - 1) - ty;
  int th = (int)lroundf(atan2f(u, v) * 180.0f / (float)M_PI);
  return th < -90 ? -90 : th > 90 ? 90 : th;
}

// canvas point -> depth index (source.hpp). the canvas is CANVAS_M tall; points past the
// DEPTH_MAX ring (the top corners) are far field (index 0)
const float CANVAS_M = DEPTH_MAX * DEPTH_STEP_M;     // 2 m
const float PX_PER_M = (CANVAS.h - 5) / CANVAS_M;    // array sits 5 px above the bottom edge
int toDepth(int tx, int ty) {
  float u = tx - CANVAS.w / 2.0f, v = (CANVAS.h - 5) - ty;
  int i = (int)lroundf(sqrtf(u * u + v * v) / PX_PER_M / DEPTH_STEP_M);
  return i > DEPTH_MAX ? 0 : i < 1 ? 1 : i;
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

void drawHouse(int cx, int cy, uint16_t col) {             // ~32 x 28 house icon
  thickLine(lcd, cx - 16, cy, cx, cy - 14, 3, col);          // roof
  thickLine(lcd, cx, cy - 14, cx + 16, cy, 3, col);
  for (int k = 0; k < 3; k++) lcd.drawRect(cx - 10 + k, cy - 3 + k, 20 - 2 * k, 17 - 2 * k, col);
  lcd.fillRect(cx - 3, cy + 6, 6, 8, col);                   // door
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
  drawText(title, lcd.width() / 2, TITLE_Y, FONT_TITLE, ACCENT);
  if (showHome) {
    lcd.drawRoundRect(HOME_BTN.x + 4, HOME_BTN.y + 3, HOME_BTN.w - 7, HOME_BTN.h - 6, 8, DIM);
    drawHouse(HOME_BTN.cx() + 1, HOME_BTN.cy(), ACCENT);
  }
}

// ---------------- pages ----------------
void drawHome() {
  titleBar("Home", false);
  for (int i = 0; i < 3; i++) {
    const Box& b = MENU[i];
    outlineBox(b, 8, ACCENT);
    int iy = b.y + 74;
    if (i == 0) drawWheel(b.cx(), iy, 28, ACCENT);
    if (i == 1) drawSpeaker(b.cx(), iy, 28, ACCENT);
    if (i == 2) drawCog(b.cx(), iy, 28, ACCENT);
    drawText(MENU_NAMES[i], b.cx(), b.y + b.h - 28, FONT_BTN, TEXT);
  }
}

void drawSteeringCanvas() {
  const int W = CANVAS.w, H = CANVAS.h, ax = W / 2;
  canvas.fillScreen(BG);
  canvas.drawRect(0, 0, W, H, DIM);
  // range rings every 0.5 m; beyond the last one (top corners) = far field
  canvas.setTextColor(DIM);
  for (int k = 1; k <= 4; k++) {
    int R = (int)lroundf(k * 0.5f * PX_PER_M);
    canvas.fillArc(ax, H - 5, R, R - 1, 180, 360, DIM);
    if (k < 4) {
      char m[8];
      snprintf(m, sizeof(m), k % 2 ? "%.1f" : "%.0f m", k * 0.5f);
      canvas.drawString(m, ax + R - 4 - canvas.textWidth(m), H - 22);
    }
  }
  canvas.drawString("far", 4, 3);
  canvas.drawString("far", W - 4 - canvas.textWidth("far"), 3);
  canvas.setTextColor(TEXT);
  canvas.fillRect(ax - 24, H - 5, 48, 4, ACCENT);                     // the array
  if (targetX >= 0) {
    int tx = targetX, ty = targetY;
    thickLine(canvas, ax, H - 5, tx, ty, 2, DIM);                     // beam direction
    canvas.fillTriangle(tx, ty - 5, tx + 5, ty, tx, ty + 5, MARKER);   // diamond = 2 triangles
    canvas.fillTriangle(tx, ty - 5, tx - 5, ty, tx, ty + 5, MARKER);

    char label[32];   // music only has 4 angles: show the one it snaps to
    int d = draggingCanvas ? dragDepth : want.depth;
    char dep[12];
    if (d) snprintf(dep, sizeof(dep), "%.1f m", d * DEPTH_STEP_M);
    else   snprintf(dep, sizeof(dep), "far");
    if (musicMode()) snprintf(label, sizeof(label), "%+d deg (music)", MUSIC_ANGLES[musicSlot(want.theta)]);
    else            snprintf(label, sizeof(label), "%+d deg, %s", want.theta, dep);
    int w = canvas.textWidth(label), h = canvas.fontHeight();
    int lx = tx + 9, ly = ty + 14 - h / 2;          // default: right of and just below
    if (lx + w > W - 2) lx = tx - 9 - w;            // near the right edge -> left side
    if (ly + h > H - 8) ly = ty - 8 - h;            // near the bottom -> above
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

// text under the play button: Loading / Playing / song time / Stopped. redrawn only when
// it changes (uiPoll calls this every loop on the audio page)
void drawAudioStatus(bool force) {
  static char shown[24] = "";
  char s[24];
  if (musicSwitching()) snprintf(s, sizeof(s), musicMode() ? "Loading..." : "Switching...");
  else if (want.kind == SRC_SONG) {
    int t = songSeconds(), n = songTotalSeconds();
    snprintf(s, sizeof(s), "%d:%02d / %d:%02d", t / 60, t % 60, n / 60, n % 60);
  } else snprintf(s, sizeof(s), want.on ? "Playing" : "Stopped");
  if (!force && strcmp(s, shown) == 0) return;
  strcpy(shown, s);
  lcd.fillRect(PLAY_BTN.x - 6, 204, PLAY_BTN.w + 12, 30, BG);
  drawText(s, PLAY_BTN.cx(), 221, FONT_SMALL, TEXT);
}

void drawArrow(const Box& b, bool up, bool enabled) {
  lcd.fillRoundRect(b.x, b.y, b.w, b.h, 6, BG);
  lcd.drawRoundRect(b.x, b.y, b.w, b.h, 6, enabled ? ACCENT : DIM);
  int cx = b.cx(), cy = b.cy(), d = up ? -1 : 1;
  lcd.fillTriangle(cx - 12, cy - 6 * d, cx + 12, cy - 6 * d, cx, cy + 7 * d, enabled ? ACCENT : DIM);
}

void drawTrackList() {
  int n = trackCount();
  for (int r = 0; r < VISIBLE; r++) {
    Box b = trackBox(r);
    int i = listTop + r;
    lcd.fillRect(b.x, b.y, b.w, b.h, BG);
    if (i >= n) continue;
    const char* name;
    bool avail = true, sel;
    if (i < N_TONES) {
      name = TONE_NAMES[i];
      sel = want.kind == SRC_TONE && want.toneHz == TONES[i];
    } else if (i == N_TONES) {
      name = "Bach Invention 8";
      sel = want.kind == SRC_BACH;
    } else if (songCount()) {
      name = songName(i - FIRST_SONG);
      sel = want.kind == SRC_SONG && want.song == i - FIRST_SONG;
    } else {
      name = sdStatus();
      avail = sel = false;
    }
    lcd.fillRoundRect(b.x, b.y, b.w, b.h, 4, sel ? ACCENT : BG);
    if (!sel) lcd.drawRoundRect(b.x, b.y, b.w, b.h, 4, DIM);
    char buf[40];                          // cut long names to fit the row
    snprintf(buf, sizeof(buf), "%s", name);
    lcd.setFont(FONT_BTN);
    for (size_t k = strlen(buf); k > 3 && lcd.textWidth(buf) > b.w - 16; k--) strcpy(buf + k - 3, "..");
    drawText(buf, b.x + 8, b.cy(), FONT_BTN, sel ? BG : avail ? TEXT : DIM, textdatum_t::middle_left);
  }
  drawArrow(UP_BTN, true, listTop > 0);
  drawArrow(DOWN_BTN, false, listTop + VISIBLE < n);
}

void drawAudioControls() {      // the parts that change: track list + play/stop button
  drawTrackList();
  const Box& p = PLAY_BTN;
  lcd.fillRoundRect(p.x, p.y, p.w, p.h, 8, BG);
  outlineBox(p, 8, ACCENT);
  int cx = p.cx(), cy = p.cy();
  if (want.on) lcd.fillRect(cx - 12, cy - 12, 24, 24, ACCENT);                         // stop
  else         lcd.fillTriangle(cx - 10, cy - 14, cx - 10, cy + 14, cx + 14, cy, ACCENT); // play
  drawAudioStatus(true);
}

// tap on list row r: select that track
void selectTrack(int r) {
  int i = listTop + r;
  if (i >= trackCount()) return;
  if (i < N_TONES) {
    if (want.kind == SRC_TONE && want.toneHz == TONES[i]) return;
    want.kind = SRC_TONE;
    want.toneHz = TONES[i];
  } else if (i == N_TONES) {
    if (want.kind == SRC_BACH) return;
    want.kind = SRC_BACH;                  // the source switches the modules to music tables
  } else if (songCount()) {
    if (want.kind == SRC_SONG && want.song == i - FIRST_SONG) return;
    want.kind = SRC_SONG;
    want.song = i - FIRST_SONG;
  } else {                                 // the greyed-out sd row: retry the card
    Box b = trackBox(r);
    lcd.fillRect(b.x + 2, b.y + 2, b.w - 4, b.h - 4, BG);
    drawText("Checking SD...", b.x + 8, b.cy(), FONT_BTN, DIM, textdatum_t::middle_left);
    sdMount();
  }
  sourceChanged();
  drawAudioControls();
}

void drawAudio() {
  titleBar("Audio");
  drawAudioControls();
}

void drawSlider(int w) {
  lcd.fillRect(SLIDER.x, SLIDER.y - 26, SLIDER.w, SLIDER.h + 26, BG);
  char pct[8];
  snprintf(pct, sizeof(pct), "%d%%", widthToPct(w));
  drawText("Volume", 20, SLIDER.y - 14, FONT_BTN, TEXT, textdatum_t::middle_left);
  drawText(pct, 300, SLIDER.y - 14, FONT_BTN, TEXT, textdatum_t::middle_right);
  int kx = SLIDER_X0 + (w - 1) * (SLIDER_X1 - SLIDER_X0) / 15;
  lcd.fillRoundRect(SLIDER_X0, SLIDER_Y - 3, SLIDER_X1 - SLIDER_X0, 6, 3, DIM);
  if (kx > SLIDER_X0) lcd.fillRoundRect(SLIDER_X0, SLIDER_Y - 3, kx - SLIDER_X0, 6, 3, ACCENT);
  lcd.fillCircle(kx, SLIDER_Y, 12, ACCENT);
  lcd.fillCircle(kx, SLIDER_Y, 5, BG);
}

int sliderToWidth(int x) {      // touch x -> pulse width 1..16
  int w = 1 + (int)lroundf((x - SLIDER_X0) * 15.0f / (SLIDER_X1 - SLIDER_X0));
  return w < 1 ? 1 : w > 16 ? 16 : w;
}

void drawApod() {
  const Box& r = APOD_ROW;
  lcd.fillRect(r.x, r.y, r.w, r.h, BG);
  drawText("Apodization", 20, r.cy() - 8, FONT_BTN, TEXT, textdatum_t::middle_left);
  drawText(want.apod ? "Hann taper" : "Flat array", 20, r.cy() + 11, FONT_SMALL, DIM,
           textdatum_t::middle_left);
  const Box& s = APOD_SW;
  lcd.fillRoundRect(s.x, s.y, s.w, s.h, s.h / 2, want.apod ? ACCENT : DIM);
  int kx = want.apod ? s.x + s.w - s.h / 2 : s.x + s.h / 2;
  lcd.fillCircle(kx, s.cy(), s.h / 2 - 4, TEXT);
}

void drawHint() {    // the modules rebuild their tables on these changes (a few seconds)
  drawText("Volume / apod / depth take a few s", lcd.width() / 2, 208, FONT_SMALL, DIM);
  drawText("to apply. Apodization: tones only", lcd.width() / 2, 226, FONT_SMALL, DIM);
}

void drawSettings() {
  titleBar("Settings");
  drawSlider(want.w);
  drawApod();
  drawHint();
}

void showPage(Page p) {
  page = p;
  waitForRelease = true;
  draggingSlider = false;
  if (draggingCanvas) {                       // left mid-drag: still apply the depth
    draggingCanvas = false;
    if (dragDepth != want.depth) { want.depth = dragDepth; sourceChanged(); }
  }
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
  canvas.createSprite(CANVAS.w, CANVAS.h);    // ~90 KB of RAM
  canvas.setFont(FONT_SMALL);
  canvas.setTextColor(TEXT);
  canvas.setTextDatum(textdatum_t::top_left);
  showPage(HOME);
  waitForRelease = false;
}

// call every loop: keeps the audio page's status line (loading / song time) current
void uiPoll() {
  if (page == AUDIO) drawAudioStatus(false);
}

// touched/x/y: the latest reading from lcd.getTouch(). Buttons act on the moment of touch-down;
// the steering box and the volume slider follow your finger while you drag.
void uiTouch(bool touched, int x, int y) {
  static bool wasTouched = false;
  bool pressed = touched && !wasTouched;      // true only on the first frame of a touch
  wasTouched = touched;
  if (!touched) {
    waitForRelease = false;
    if (draggingCanvas) {                     // depth needs a table rebuild on the picos,
      draggingCanvas = false;                 // so only send it once the finger lifts
      if (dragDepth != want.depth) { want.depth = dragDepth; sourceChanged(); }
      drawSteeringCanvas();
    }
    if (draggingSlider) {                     // volume needs a table rebuild on the picos,
      draggingSlider = false;                 // so only send it once the finger lifts
      if (sliderW != want.w) { want.w = sliderW; sourceChanged(); }
    }
    return;
  }
  if (waitForRelease) return;

  if (pressed && page != HOME && HOME_BTN.hit(x, y, 6)) {
    showPage(HOME);
    return;
  }

  if (page == STEERING && CANVAS.hit(x, y)) {
    int tx = x - CANVAS.x, ty = y - CANVAS.y;
    if (tx != targetX || ty != targetY) {
      targetX = tx;
      targetY = ty;
      int th = toAngle(tx, ty);
      draggingCanvas = true;
      dragDepth = toDepth(tx, ty);
      if (th != want.theta) { want.theta = th; sourceChanged(); }
      drawSteeringCanvas();
    }
    return;
  }

  if (page == SETTINGS && (draggingSlider || (pressed && SLIDER.hit(x, y, 6)))) {
    if (!draggingSlider) { draggingSlider = true; sliderW = want.w; }
    int w = sliderToWidth(x);
    if (w != sliderW) { sliderW = w; drawSlider(w); }
    return;
  }
  if (!pressed) return;

  if (page == HOME) {
    for (int i = 0; i < 3; i++)
      if (MENU[i].hit(x, y)) showPage(MENU_PAGES[i]);
  } else if (page == AUDIO) {
    for (int r = 0; r < VISIBLE; r++)
      if (trackBox(r).hit(x, y, 2)) selectTrack(r);
    int maxTop = trackCount() > VISIBLE ? trackCount() - VISIBLE : 0;
    if (UP_BTN.hit(x, y, 4) && listTop > 0) { listTop = listTop > VISIBLE ? listTop - VISIBLE : 0; drawTrackList(); }
    if (DOWN_BTN.hit(x, y, 4) && listTop < maxTop) { listTop = listTop + VISIBLE < maxTop ? listTop + VISIBLE : maxTop; drawTrackList(); }
    if (PLAY_BTN.hit(x, y, 6)) { want.on = !want.on; sourceChanged(); drawAudioControls(); }
  } else if (page == SETTINGS) {
    if (APOD_ROW.hit(x, y)) { want.apod = !want.apod; sourceChanged(); drawApod(); }
  }
}
