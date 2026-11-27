"""
V3 of auto-placing the transducers and bridges into packed arrangment for a
module. 
"""
import pcbnew
b  = pcbnew.GetBoard()
mm = pcbnew.VECTOR2I_MM

COLS = ["U12","U16","U6","U11","U8","U10","U5","U9","U7","U14","U15","U13"]  # left → right
X0, Y0   = 100.0, 50.0      # centre of the top can in column 0
PITCH_X  = 5.0              # effective channel pitch
ROW_H    = 8.66             # B columns start one half-row lower
CAN_DY   = 17.32            # same-channel cans, one pair apart
CAN_ROT  = 270              # pins vertical; flip to 90 if pad 1 lands at the bottom

BOARD_CX = X0 + 27.5                          # board spans X0-2.5 … X0+57.5 (60 mm)
BR_PITCH = 9.0                                # 6 bridges per row
CAN_BOT  = Y0 + ROW_H + 4*CAN_DY + 5.0        # lowest can edge (B columns)
BR_Y     = [CAN_BOT + 6.5, CAN_BOT + 17.5]    # [upper row: B cols, lower row: A cols]
BR_ROT   = 90               # leads up/down; use 270 if VM/OUT pins face the Pico

# Cap sits above the VM..RS pins (pins 5-7, 1.27 mm pitch), centred over OUT1 (pin 6)
VM_SIDE  = -1               # -1 if VM (pin 5) is the leftmost top pin, +1 if rightmost
CAP_DX   = VM_SIDE * 0.635  # centre between VM (±1.905) and RS (∓0.635)
CAP_DY   = -4.6             # clears the 6 mm lead span + 1206 pad height
CAP_ROT  = 0                # horizontal

def to_back(fp):
    if fp.IsFlipped(): return
    try:    fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)  # KiCad 9+
    except (AttributeError, TypeError):
            fp.Flip(fp.GetPosition(), True)                              # KiCad 8

sheet = lambda fp: fp.GetPath().AsString().rsplit('/', 1)[0]
fps = list(b.GetFootprints())
ref = {fp.GetReference(): fp for fp in fps}

for c, u in enumerate(COLS):
    br = ref[u]; s = sheet(br)
    grp  = [fp for fp in fps if sheet(fp) == s]
    cans = sorted([fp for fp in grp if fp.GetReference().startswith("LS")],
                  key=lambda fp: fp.GetPosition().y)
    caps = [fp for fp in grp if fp.GetReference().startswith("C")]
    assert len(cans) == 5, (u, [f.GetReference() for f in cans])

    x  = X0 + PITCH_X*c
    y0 = Y0 + ROW_H*(c % 2)
    for k, fp in enumerate(cans):
        to_back(fp)
        fp.SetPosition(mm(x, y0 + CAN_DY*k))
        fp.SetOrientationDegrees(CAN_ROT)

    row  = 0 if c % 2 else 1          # B columns → upper row
    slot = c // 2                     # 0..5, left to right within the row
    bx   = BOARD_CX + BR_PITCH*(slot - 2.5)
    to_back(br)
    br.SetPosition(mm(bx, BR_Y[row]))
    br.SetOrientationDegrees(BR_ROT)
    for cap in caps:
        to_back(cap)
        cap.SetPosition(mm(bx + CAP_DX, BR_Y[row] + CAP_DY))
        cap.SetOrientationDegrees(CAP_ROT)

pcbnew.Refresh()
print(f"Edge.Cuts x: {X0-2.5:.2f} → {X0+57.5:.2f} mm;  bridges end at y ≈ {BR_Y[1]+3.3:.1f} mm")