"""
RandomTreeTargets - Autodesk Fusion script

Scatters N small spheres (default 0.4 mm) above a selected base body. Heights
are drawn from a chosen probability distribution, so the spheres can act as
"targets" that force PrusaSlicer's organic supports to grow branches up from
the base to each sphere. Optional keep-out bodies reject any sphere that is
inside them or closer than a clearance distance.

All internal Fusion lengths are in cm; the dialog takes mm.
"""

import adsk.core
import adsk.fusion
import traceback
import random
import math
import re

CMD_ID = "RandomTreeTargetsCmd"
CMD_NAME = "Random Tree Targets"
_handlers = []

DIST_UNIFORM = "Uniform"
DIST_LOW = "Denser near bottom (linear)"
DIST_HIGH = "Denser near top (linear)"
DIST_BANDS = "Weighted bands"

FOOT_BBOX = "Anywhere in bounding box"
FOOT_BODY = "Only over the body"

REF_TOP = "Above body top (flat)"
REF_SURF = "Above surface directly below"

_BAND_RE = re.compile(r"^\s*([\d.]+)\s*-\s*([\d.]+)\s*:\s*([\d.]+)\s*$")


def _app():
    return adsk.core.Application.get()


# --------------------------------------------------------------------------
# Entry points
# --------------------------------------------------------------------------
def run(context):
    ui = None
    try:
        ui = _app().userInterface
        cmd_def = ui.commandDefinitions.itemById(CMD_ID)
        if cmd_def:
            cmd_def.deleteMe()
        cmd_def = ui.commandDefinitions.addButtonDefinition(
            CMD_ID, CMD_NAME, "Scatter small spheres above a base body"
        )
        on_created = CommandCreatedHandler()
        cmd_def.commandCreated.add(on_created)
        _handlers.append(on_created)
        cmd_def.execute()
        adsk.autoTerminate(False)  # keep script alive while the dialog is open
    except Exception:
        if ui:
            ui.messageBox("Failed:\n{}".format(traceback.format_exc()))


def stop(context):
    try:
        cmd_def = _app().userInterface.commandDefinitions.itemById(CMD_ID)
        if cmd_def:
            cmd_def.deleteMe()
    except Exception:
        pass


# --------------------------------------------------------------------------
# Dialog
# --------------------------------------------------------------------------
def _dropdown(inputs, id_, name, items, default):
    dd = inputs.addDropDownCommandInput(
        id_, name, adsk.core.DropDownStyles.TextListDropDownStyle
    )
    for it in items:
        dd.listItems.add(it, it == default)
    return dd


class CommandCreatedHandler(adsk.core.CommandCreatedEventHandler):
    def notify(self, args):
        try:
            cmd = args.command
            cmd.okButtonText = "Scatter"
            inputs = cmd.commandInputs
            vi = adsk.core.ValueInput.createByString

            sel = inputs.addSelectionInput(
                "base", "Base body", "Select the body supports should grow from"
            )
            sel.addSelectionFilter("SolidBodies")
            sel.setSelectionLimits(1, 1)

            inputs.addIntegerSpinnerCommandInput(
                "count", "Number of spheres", 1, 100000, 1, 100
            )
            inputs.addValueInput("diam", "Sphere diameter", "mm", vi("0.4 mm"))

            _dropdown(inputs, "up", "Up axis", ["Z", "Y"], "Z")
            _dropdown(inputs, "foot", "XY region", [FOOT_BBOX, FOOT_BODY], FOOT_BODY)
            inputs.addValueInput("inset", "XY inset (neg = grow)", "mm", vi("0 mm"))
            _dropdown(
                inputs, "ref", "Height measured from", [REF_TOP, REF_SURF], REF_TOP
            )

            keep = inputs.addSelectionInput(
                "keepout",
                "Keep-out bodies",
                "Bodies spheres must stay away from (optional)",
            )
            keep.addSelectionFilter("SolidBodies")
            keep.setSelectionLimits(0, 0)  # optional, unlimited
            inputs.addValueInput("clearance", "Keep-out clearance", "mm", vi("3 mm"))

            _dropdown(
                inputs,
                "dist",
                "Height distribution",
                [DIST_UNIFORM, DIST_LOW, DIST_HIGH, DIST_BANDS],
                DIST_UNIFORM,
            )
            inputs.addValueInput("hmin", "Min height", "mm", vi("5 mm"))
            inputs.addValueInput("hmax", "Max height", "mm", vi("30 mm"))
            bands = inputs.addStringValueInput(
                "bands", "Bands lo-hi:weight (mm)", "5-10:0.5, 10-20:0.3, 20-30:0.2"
            )
            bands.isVisible = False

            inputs.addValueInput("spacing", "Min spacing (center)", "mm", vi("2 mm"))
            inputs.addIntegerSpinnerCommandInput(
                "seed", "Seed (0 = random)", 0, 2147483647, 1, 0
            )
            inputs.addBoolValueInput("merge", "Merge into one body", True, "", True)

            for evt, h in (
                (cmd.execute, ExecuteHandler()),
                (cmd.inputChanged, InputChangedHandler()),
                (cmd.destroy, DestroyHandler()),
            ):
                evt.add(h)
                _handlers.append(h)
        except Exception:
            _app().userInterface.messageBox(traceback.format_exc())


class InputChangedHandler(adsk.core.InputChangedEventHandler):
    def notify(self, args):
        if args.input.id != "dist":
            return
        inputs = args.inputs
        bands_mode = args.input.selectedItem.name == DIST_BANDS
        inputs.itemById("bands").isVisible = bands_mode
        inputs.itemById("hmin").isVisible = not bands_mode
        inputs.itemById("hmax").isVisible = not bands_mode


class DestroyHandler(adsk.core.CommandEventHandler):
    def notify(self, args):
        adsk.terminate()


class ExecuteHandler(adsk.core.CommandEventHandler):
    def notify(self, args):
        ui = _app().userInterface
        try:
            p = _read_inputs(args.command.commandInputs)
            ui.messageBox(scatter(p))
        except ValueError as e:
            ui.messageBox(str(e))
            args.executeFailed = True
        except Exception:
            ui.messageBox("Failed:\n{}".format(traceback.format_exc()))
            args.executeFailed = True


def _read_inputs(inputs):
    sel = inputs.itemById("base")
    keep = inputs.itemById("keepout")
    if sel.selectionCount != 1:
        raise ValueError("Select one base body.")
    dd = lambda i: inputs.itemById(i).selectedItem.name
    val = lambda i: inputs.itemById(i).value  # cm
    return {
        "base": adsk.fusion.BRepBody.cast(sel.selection(0).entity),
        "count": inputs.itemById("count").value,
        "diam": val("diam"),
        "up": dd("up"),
        "foot": dd("foot"),
        "inset": val("inset"),
        "ref": dd("ref"),
        "dist": dd("dist"),
        "hmin": val("hmin"),
        "hmax": val("hmax"),
        "bands": inputs.itemById("bands").value,
        "spacing": val("spacing"),
        "seed": inputs.itemById("seed").value,
        "merge": inputs.itemById("merge").value,
        "keepout": [
            adsk.fusion.BRepBody.cast(keep.selection(i).entity)
            for i in range(keep.selectionCount)
        ],
        "clearance": val("clearance"),
    }


# --------------------------------------------------------------------------
# Sampling
# --------------------------------------------------------------------------
def parse_bands(text):
    """'5-10:0.5, 10-20:0.3' (mm) -> [(lo_cm, hi_cm, weight), ...]"""
    bands = []
    for chunk in re.split(r"[,;]", text):
        if not chunk.strip():
            continue
        m = _BAND_RE.match(chunk)
        if not m:
            raise ValueError(
                'Bad band "{}". Use lo-hi:weight, e.g. 5-10:0.5'.format(chunk.strip())
            )
        lo, hi, w = (float(g) for g in m.groups())
        if hi <= lo or w <= 0:
            raise ValueError(
                'Band "{}" needs hi > lo and weight > 0.'.format(chunk.strip())
            )
        bands.append((lo / 10.0, hi / 10.0, w))
    if not bands:
        raise ValueError("No height bands given.")
    return bands


def sample_height(rng, p, bands):
    if bands:
        lo, hi, _ = rng.choices(bands, weights=[b[2] for b in bands])[0]
        return rng.uniform(lo, hi)
    r = rng.random()
    if p["dist"] == DIST_LOW:  # pdf ∝ (1 - t)
        t = 1.0 - math.sqrt(1.0 - r)
    elif p["dist"] == DIST_HIGH:  # pdf ∝ t
        t = math.sqrt(r)
    else:
        t = r
    return p["hmin"] + t * (p["hmax"] - p["hmin"])


def _cell(xyz, s):
    return tuple(int(math.floor(c / s)) for c in xyz)


def _too_close(grid, xyz, s):
    cx, cy, cz = _cell(xyz, s)
    s2 = s * s
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for q in grid.get((cx + dx, cy + dy, cz + dz), ()):
                    if sum((a - b) ** 2 for a, b in zip(xyz, q)) < s2:
                        return True
    return False


def _same_body(a, b):
    try:
        if a == b:
            return True
    except Exception:
        pass
    try:
        return a.entityToken == b.entityToken
    except Exception:
        return False


def surface_level(root, base, xyz, u, top):
    """Up-coordinate of the base body's highest surface directly below xyz, or None."""
    origin = list(xyz)
    origin[u] = top + 1.0  # start the ray 1 cm above the body
    direction = [0.0, 0.0, 0.0]
    direction[u] = -1.0
    hit_pts = adsk.core.ObjectCollection.create()
    faces = root.findBRepUsingRay(
        adsk.core.Point3D.create(*origin),
        adsk.core.Vector3D.create(*direction),
        adsk.fusion.BRepEntityTypes.BRepFaceEntityType,
        -1.0,
        False,
        hit_pts,
    )
    best = None
    for i in range(faces.count):
        face = adsk.fusion.BRepFace.cast(faces.item(i))
        if face and _same_body(face.body, base):
            pt = hit_pts.item(i)
            level = (pt.x, pt.y, pt.z)[u]
            if best is None or level > best:
                best = level
    return best


def _bbox(body):
    bb = body.boundingBox
    return (
        (bb.minPoint.x, bb.minPoint.y, bb.minPoint.z),
        (bb.maxPoint.x, bb.maxPoint.y, bb.maxPoint.z),
    )


def _violates_keepout(keepouts, xyz, need, measure):
    """True if xyz is inside a keep-out body or closer than `need` (cm) to one."""
    pt = None
    for body, lo, hi in keepouts:
        # cheap reject: outside the body's bounding box grown by `need`
        if any(c < l - need or c > h + need for c, l, h in zip(xyz, lo, hi)):
            continue
        if _inside(body, xyz):
            return True
        if need > 0:
            pt = pt or adsk.core.Point3D.create(*xyz)
            if measure.measureMinimumDistance(pt, body).value < need:
                return True
    return False


def _inside(base, xyz):
    pc = base.pointContainment(adsk.core.Point3D.create(*xyz))
    return pc != adsk.fusion.PointContainment.PointOutsidePointContainment


# --------------------------------------------------------------------------
# Main routine
# --------------------------------------------------------------------------
def scatter(p):
    design = adsk.fusion.Design.cast(_app().activeProduct)
    if not design:
        raise ValueError("Open a Fusion design first.")
    root = design.rootComponent
    base = p["base"]

    u = 2 if p["up"] == "Z" else 1
    horiz = [i for i in range(3) if i != u]

    bb = base.boundingBox
    lo_xyz = (bb.minPoint.x, bb.minPoint.y, bb.minPoint.z)
    hi_xyz = (bb.maxPoint.x, bb.maxPoint.y, bb.maxPoint.z)
    h_lo = [lo_xyz[i] + p["inset"] for i in horiz]
    h_hi = [hi_xyz[i] - p["inset"] for i in horiz]
    if any(a >= b for a, b in zip(h_lo, h_hi)):
        raise ValueError("XY inset is larger than the body footprint.")
    top = hi_xyz[u]

    bands = parse_bands(p["bands"]) if p["dist"] == DIST_BANDS else None
    if not bands and p["hmax"] <= p["hmin"]:
        raise ValueError("Max height must be greater than min height.")

    radius = p["diam"] / 2.0
    if radius <= 0:
        raise ValueError("Sphere diameter must be positive.")
    spacing = max(p["spacing"], 0.0)
    need_ray = p["foot"] == FOOT_BODY or p["ref"] == REF_SURF

    keepouts = [(b,) + _bbox(b) for b in p["keepout"]]
    keep_need = radius + max(p["clearance"], 0.0)  # center-to-surface distance
    measure = _app().measureManager
    rejected_keepout = 0

    seed = p["seed"] or random.SystemRandom().randint(1, 2**31 - 1)
    rng = random.Random(seed)

    grid, centers = {}, []
    attempts, max_attempts = 0, p["count"] * 200
    while len(centers) < p["count"] and attempts < max_attempts:
        attempts += 1
        xyz = [0.0, 0.0, 0.0]
        for k, i in enumerate(horiz):
            xyz[i] = rng.uniform(h_lo[k], h_hi[k])

        level = top
        if need_ray:
            surf = surface_level(root, base, xyz, u, top)
            if surf is None:
                continue  # not over the body
            if p["ref"] == REF_SURF:
                level = surf
        xyz[u] = level + sample_height(rng, p, bands)

        # reject spheres touching the base (center or bottom pole inside it)
        bottom = list(xyz)
        bottom[u] -= radius
        if _inside(base, xyz) or _inside(base, bottom):
            continue
        if spacing > 0 and _too_close(grid, xyz, spacing):
            continue
        # most expensive check last
        if keepouts and _violates_keepout(keepouts, xyz, keep_need, measure):
            rejected_keepout += 1
            continue

        if spacing > 0:
            grid.setdefault(_cell(xyz, spacing), []).append(xyz)
        centers.append(xyz)

    if not centers:
        raise ValueError("No spheres could be placed. Check the XY region and heights.")

    # build spheres as temporary B-Rep (fast), optionally unioned into one body
    tmp = adsk.fusion.TemporaryBRepManager.get()
    bodies = []
    for c in centers:
        s = tmp.createSphere(adsk.core.Point3D.create(*c), radius)
        if p["merge"] and bodies:
            tmp.booleanOperation(
                bodies[0], s, adsk.fusion.BooleanTypes.UnionBooleanType
            )
        else:
            bodies.append(s)

    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    comp = occ.component
    comp.name = "Support Targets (seed {})".format(seed)
    if design.designType == adsk.fusion.DesignTypes.ParametricDesignType:
        bf = comp.features.baseFeatures.add()
        bf.startEdit()
        for b in bodies:
            comp.bRepBodies.add(b, bf)
        bf.finishEdit()
    else:
        for b in bodies:
            comp.bRepBodies.add(b)

    msg = "Placed {} / {} spheres (seed {}).".format(len(centers), p["count"], seed)
    if keepouts:
        msg += "\n{} candidates rejected by keep-out bodies.".format(rejected_keepout)
    if len(centers) < p["count"]:
        msg += (
            "\n\nCould not fit the rest. Lower the min spacing, widen the "
            "height range, or enlarge the XY region."
        )
    return msg