"""
V4 of auto-placing the transducers and bridges into a packed arrangement for a
module.

Bridges are now placed by the Pico GPIOs on their IN pins (read from the nets,
so U-numbering doesn't matter), so the IN traces nest on their way to the
upside-down Pico instead of crossing. Each bridge's transducer column moves
with it; the script prints the resulting column -> GPIO table for firmware.
"""

import re
import pcbnew

b = pcbnew.GetBoard()
mm = pcbnew.VECTOR2I_MM

# ---------------------------------------------------------------------------
# Bridge layout as seen from the FRONT, keyed by the lower GPIO on each
# bridge's IN pins (pins 2/3). Slots run left -> right, BR_PITCH apart.
#
#   slots 0-1 -> left column  (Pico pins 21-31), entered from the west.
#                Pins sit level with the bridge rows, so each bridge goes
#                sideways to the pins at its own height.
#   slots 2-3 -> right column, top half (pins 11-20), entered from inside the
#                Pico. Same "sideways at your own height" pattern.
#   slots 4-5 -> right column, bottom half (pins 1-10), below the bridges.
#                Traces drop down the east side and peel west: nearest lower
#                bridge peels first, each upper bridge drops down the OUTER side
#                of its lower twin, so farther bridge = lower pin.
#
#            slot:  0       1       2       3       4      5
UPPER_ROW = ["GP18", "GP16", "GP12", "GP14", "GP4", "GP0"]
LOWER_ROW = ["GP22", "GP20", "GP8", "GP10", "GP6", "GP2"]
# ---------------------------------------------------------------------------

X0, Y0 = 100.0, 50.0  # centre of the top can in column 0
PITCH_X = 5.0  # effective channel pitch
ROW_H = 8.66  # B columns start one half-row lower
CAN_DY = 17.32  # same-channel cans, one pair apart
CAN_ROT = 270  # pins vertical; flip to 90 if pad 1 lands at the bottom

BOARD_CX = X0 + 27.5  # board spans X0-2.5 … X0+57.5 (60 mm)
BR_PITCH = 9.0  # 6 bridges per row
CAN_BOT = Y0 + ROW_H + 4 * CAN_DY + 5.0  # lowest can edge (B columns)
BR_Y = [CAN_BOT + 6.5, CAN_BOT + 17.5]  # [upper row: B cols, lower row: A cols]
BR_ROT = 90  # leads up/down; use 270 if VM/OUT pins face the Pico

# Cap sits above the VM..RS pins (pins 5-7, 1.27 mm pitch), centred over OUT1 (pin 6)
VM_SIDE = -1  # -1 if VM (pin 5) is the leftmost top pin, +1 if rightmost
CAP_DX = VM_SIDE * 0.635  # centre between VM (±1.905) and RS (∓0.635)
CAP_DY = -4.6  # clears the 6 mm lead span + 1206 pad height
CAP_ROT = 0  # horizontal


def to_back(fp):
    if fp.IsFlipped():
        return
    try:
        fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)  # KiCad 9+
    except (AttributeError, TypeError):
        fp.Flip(fp.GetPosition(), True)  # KiCad 8


GP = re.compile(r"GP(\d+)$")


def in_gpios(fp):
    """Sorted GPIO numbers on the bridge's IN pins (pads 2 and 3)."""
    nums = []
    for pad in fp.Pads():
        if str(pad.GetNumber()) in ("2", "3"):
            m = GP.search(str(pad.GetNetname()))
            if m:
                nums.append(int(m.group(1)))
    return sorted(nums)


sheet = lambda fp: fp.GetPath().AsString().rsplit("/", 1)[0]
fps = list(b.GetFootprints())

# key = "GP<lower gpio>" -> (bridge footprint, [gpio_a, gpio_b])
bridges = {}
for fp in fps:
    if fp.GetReference().startswith("U"):
        g = in_gpios(fp)
        if len(g) == 2:
            bridges[f"GP{g[0]}"] = (fp, g)

slot_of = {}
for row, names in ((0, UPPER_ROW), (1, LOWER_ROW)):
    for s, key in enumerate(names):
        slot_of[key] = (s, row)
assert sorted(slot_of) == sorted(bridges), (sorted(slot_of), sorted(bridges))

cols = [None] * 12
for key, (br, g) in bridges.items():
    slot, row = slot_of[key]
    c = 2 * slot + (1 if row == 0 else 0)  # upper row drives the B (odd) columns
    cols[c] = (br.GetReference(), g)

    s = sheet(br)
    grp = [fp for fp in fps if sheet(fp) == s]
    cans = sorted(
        [fp for fp in grp if fp.GetReference().startswith("LS")],
        key=lambda fp: fp.GetPosition().y,
    )
    caps = [fp for fp in grp if fp.GetReference().startswith("C")]
    assert len(cans) == 5, (br.GetReference(), [f.GetReference() for f in cans])

    x = X0 + PITCH_X * c
    y0 = Y0 + ROW_H * (c % 2)
    for k, fp in enumerate(cans):
        to_back(fp)
        fp.SetPosition(mm(x, y0 + CAN_DY * k))
        fp.SetOrientationDegrees(CAN_ROT)

    bx = BOARD_CX + BR_PITCH * (slot - 2.5)
    to_back(br)
    br.SetPosition(mm(bx, BR_Y[row]))
    br.SetOrientationDegrees(BR_ROT)
    for cap in caps:
        to_back(cap)
        cap.SetPosition(mm(bx + CAP_DX, BR_Y[row] + CAP_DY))
        cap.SetOrientationDegrees(CAP_ROT)

pcbnew.Refresh()

print("Transducer column (left -> right, front view) -> bridge -> GPIO pair")
for c, (r, g) in enumerate(cols):
    print(f"  col {c:>2}: {r:<4}  GP{g[0]}/GP{g[1]}")
print("COLS =", [r for r, _ in cols])
print(
    f"Edge.Cuts x: {X0-2.5:.2f} → {X0+57.5:.2f} mm;  bridges end at y ≈ {BR_Y[1]+3.3:.1f} mm"
)
