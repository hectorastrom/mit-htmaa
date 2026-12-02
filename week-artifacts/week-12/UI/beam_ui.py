"""
Mock UI for the phased-array "sound laser" on a 2.8" ILI9341 TFT + resistive touch, mounted on
its side: 240 rows x 320 cols. (pygame sizes are (width, height) = (cols, rows) -> (320, 240).
On the real panel that's the native 240x320 portrait panel with setRotation(1) or (3).) Mouse clicks stand in for touch.

    pip install pygame
    python beam_ui.py

Pages: home menu -> Steering / Audio / Settings. The house icon (top right)
returns home.

Author: Claude Opus 5.5 + Hector Astrom
Date: December 1, 2026
"""
import math
import pygame

# ---------------- display config ----------------
W, H = 320, 240          # (width, height) = 320 cols x 240 rows, panel on its side
SCALE = 3                # window upscale so it's usable on a laptop
COLOR = True             # False -> preview a monochrome (white-on-black) panel

if COLOR:
    BG     = (12, 14, 18)
    ACCENT = (40, 120, 215)    # axes, title, icons
    MARKER = (230, 45, 45)     # steering diamond
    DIM    = (55, 65, 80)      # clickable-region box, idle outlines
    TEXT   = (215, 225, 240)
else:
    BG = (0, 0, 0)
    ACCENT = MARKER = DIM = TEXT = (255, 255, 255)

TITLE_H = 24
HOME_BTN = pygame.Rect(W - 26, 2, 22, 20)

# Steering page layout: clickable canvas + room for axes on the left and bottom
CANVAS = pygame.Rect(30, 28, W - 38, H - 62)     # x: 30..312, y: 28..206

pygame.init()
FONT_S = pygame.font.Font(None, 18)
FONT_M = pygame.font.Font(None, 22)
FONT_L = pygame.font.Font(None, 26)


# ---------------- coordinate mapping (placeholder) ----------------
def canvas_to_physical(u, v):
    """u, v = pixels from the canvas's bottom-left corner (x right, z up).
    TODO: once the array is characterised, map to (steer angle, focal depth), e.g.
        angle = (u / CANVAS.w - 0.5) * 120      # deg, -60..60
        depth = 0.2 + v / CANVAS.h * 2.8        # m
    and return the label text plus the linear/quadratic phase terms to send to the array."""
    return f"({u}, {v})"


# ---------------- drawing helpers ----------------
def text(s, msg, font, col, center=None, topleft=None):
    img = font.render(msg, False, col)       # no antialiasing: closer to the real panel
    r = img.get_rect()
    if center: r.center = center
    if topleft: r.topleft = topleft
    s.blit(img, r)
    return r


def arrow(s, start, end, col, w=2, head=6):
    pygame.draw.line(s, col, start, end, w)
    a = math.atan2(end[1] - start[1], end[0] - start[0])
    left = (end[0] - head * math.cos(a - 0.5), end[1] - head * math.sin(a - 0.5))
    right = (end[0] - head * math.cos(a + 0.5), end[1] - head * math.sin(a + 0.5))
    pygame.draw.polygon(s, col, [end, left, right])


def diamond(s, c, r, col):
    x, y = c
    pygame.draw.polygon(s, col, [(x, y - r), (x + r, y), (x, y + r), (x - r, y)])


def draw_house(s, rect, col):
    x, y, w, h = rect
    roof = [(x + 2, y + h * 0.5), (x + w / 2, y + 2), (x + w - 2, y + h * 0.5)]
    pygame.draw.lines(s, col, False, roof, 2)
    pygame.draw.rect(s, col, (x + 5, y + h * 0.45, w - 10, h * 0.5), 2)


def draw_wheel(s, c, r, col):
    """Pirate ship's wheel: 8 spokes with handles poking past the rim."""
    cx, cy = c
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        end = (cx + (r + 8) * math.cos(a), cy + (r + 8) * math.sin(a))
        pygame.draw.line(s, col, c, end, 3)
        pygame.draw.circle(s, col, end, 3)
    pygame.draw.circle(s, col, c, r, 4)
    pygame.draw.circle(s, col, c, int(r * 0.32))
    pygame.draw.circle(s, BG, c, int(r * 0.12))


def draw_speaker(s, c, r, col):
    cx, cy = c
    x0 = cx - r * 0.9
    body = [(x0, cy - r * 0.3), (x0 + r * 0.35, cy - r * 0.3), (x0 + r * 0.85, cy - r * 0.75),
            (x0 + r * 0.85, cy + r * 0.75), (x0 + r * 0.35, cy + r * 0.3), (x0, cy + r * 0.3)]
    pygame.draw.polygon(s, col, body)
    ox = x0 + r * 0.85
    for rr in (0.45, 0.75, 1.05):
        R = rr * r
        arc = [(ox + R * math.cos(a), cy + R * math.sin(a))
               for a in (math.pi / 4 * (t / 6 - 1) * 1.0 for t in range(13))]
        pygame.draw.lines(s, col, False, arc, 3)


def draw_cog(s, c, r, col, teeth=8):
    cx, cy = c
    n = teeth * 4
    pts = []
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        rad = r if i % 4 in (0, 1) else r * 0.72
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    pygame.draw.polygon(s, col, pts)
    pygame.draw.circle(s, BG, c, int(r * 0.32))


def title_bar(s, title, show_home=True):
    text(s, title, FONT_L, ACCENT, center=(W // 2, TITLE_H // 2 + 2))
    if show_home:
        draw_house(s, HOME_BTN, ACCENT)


# ---------------- pages ----------------
MENU = {  # name -> (button rect, icon fn)
    "Steering": (pygame.Rect(10, 36, 92, 186), draw_wheel),
    "Audio":    (pygame.Rect(114, 36, 92, 186), draw_speaker),
    "Settings": (pygame.Rect(218, 36, 92, 186), draw_cog),
}

TRACKS = ["1 kHz tone", "40 kHz carrier", "Sweep", "Music"]
TRACK_RECTS = [pygame.Rect(16, 36 + i * 46, 180, 38) for i in range(len(TRACKS))]
PLAY_BTN = pygame.Rect(212, 86, 92, 70)


def draw_home(s, st):
    title_bar(s, "Home", show_home=False)
    for name, (r, icon) in MENU.items():
        pygame.draw.rect(s, ACCENT, r, 2, border_radius=8)
        icon(s, (r.centerx, r.y + 78), 28, ACCENT)
        text(s, name, FONT_M, TEXT, center=(r.centerx, r.bottom - 30))


def draw_steering(s, st):
    title_bar(s, "Steering")
    pygame.draw.rect(s, DIM, CANVAS, 1)                                    # clickable region
    arrow(s, (18, CANVAS.bottom), (18, CANVAS.top), ACCENT)                # z axis
    text(s, "z", FONT_M, ACCENT, center=(8, CANVAS.centery))
    arrow(s, (CANVAS.left, CANVAS.bottom + 12), (CANVAS.right, CANVAS.bottom + 12), ACCENT)  # x axis
    text(s, "x", FONT_M, ACCENT, center=(CANVAS.centerx, CANVAS.bottom + 25))

    if st["target"]:
        px, py = st["target"]
        diamond(s, (px, py), 5, MARKER)
        label = canvas_to_physical(px - CANVAS.left, CANVAS.bottom - py)
        img = FONT_S.render(label, False, TEXT)
        r = img.get_rect(midleft=(px + 9, py + 14))
        if r.right > CANVAS.right - 2: r.right = px - 9                    # flip left near edge
        if r.bottom > CANVAS.bottom - 2: r.bottom = py - 8                 # flip up near bottom
        s.blit(img, r)


def draw_audio(s, st):
    title_bar(s, "Audio")
    for i, (name, r) in enumerate(zip(TRACKS, TRACK_RECTS)):
        sel = i == st["track"]
        if sel:
            pygame.draw.rect(s, ACCENT, r, border_radius=4)
        else:
            pygame.draw.rect(s, DIM, r, 1, border_radius=4)
        text(s, name, FONT_M, BG if sel else TEXT, topleft=(r.x + 10, r.y + 12))

    pygame.draw.rect(s, ACCENT, PLAY_BTN, 2, border_radius=8)
    cx, cy = PLAY_BTN.center
    if st["playing"]:
        pygame.draw.rect(s, ACCENT, (cx - 11, cy - 14, 22, 22))           # stop square
    else:
        pygame.draw.polygon(s, ACCENT, [(cx - 9, cy - 15), (cx - 9, cy + 9), (cx + 12, cy - 3)])
    text(s, "Playing" if st["playing"] else "Stopped", FONT_S, TEXT, center=(cx, PLAY_BTN.bottom + 14))


def draw_settings(s, st):
    title_bar(s, "Settings")
    draw_cog(s, (W // 2, 105), 30, DIM)
    text(s, "Nothing here yet", FONT_M, TEXT, center=(W // 2, 165))


PAGES = {"home": draw_home, "steering": draw_steering, "audio": draw_audio, "settings": draw_settings}


# ---------------- input ----------------
def handle_touch(st, pos, drag=False):
    """pos is in panel coordinates (0..W, 0..H)."""
    page = st["page"]
    if page == "steering" and CANVAS.collidepoint(pos):
        st["target"] = pos
        return
    if drag:                     # dragging only moves the steering target
        return
    if page != "home" and HOME_BTN.inflate(8, 8).collidepoint(pos):
        st["page"] = "home"
    elif page == "home":
        for name, (r, _) in MENU.items():
            if r.collidepoint(pos):
                st["page"] = name.lower()
    elif page == "audio":
        for i, r in enumerate(TRACK_RECTS):
            if r.collidepoint(pos):
                st["track"] = i
        if PLAY_BTN.collidepoint(pos):
            st["playing"] = not st["playing"]


def new_state():
    return {"page": "home", "target": None, "track": 0, "playing": False}


def render(screen, st):
    screen.fill(BG)
    PAGES[st["page"]](screen, st)


def main():
    window = pygame.display.set_mode((W * SCALE, H * SCALE))
    pygame.display.set_caption("Sound laser UI mock (240 rows x 320 cols)")
    screen = pygame.Surface((W, H))
    clock = pygame.time.Clock()
    st = new_state()

    running = True
    while running:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                handle_touch(st, (e.pos[0] // SCALE, e.pos[1] // SCALE))
            elif e.type == pygame.MOUSEMOTION and e.buttons[0]:
                handle_touch(st, (e.pos[0] // SCALE, e.pos[1] // SCALE), drag=True)

        render(screen, st)
        pygame.transform.scale(screen, window.get_size(), window)   # nearest-neighbour: shows real pixels
        pygame.display.flip()
        clock.tick(30)
    pygame.quit()


if __name__ == "__main__":
    main()
