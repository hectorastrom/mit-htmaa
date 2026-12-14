# Array 09 · Two-module enclosure

[Interactive viewer](index.html) · [STLs and laser files](fabrication.zip) · [Assembly guide](ASSEMBLY.md) · [Parts list](BOM.csv)

Two 60 mm boards sit flush in a screw-mounted frame. Four outer screws pass through spacers. Two short clips secure the center seam. The stand locks at 10°, 20°, 30° or 42°.

## Put the viewer on a website

Copy this folder into your site's static files and preserve the filenames. For a page beside the folder, use this HTML. Adjust the relative path for a page at another depth.

```html
<iframe
  src="./array-enclosure/index.html"
  title="Interactive 3D model of the Array 09 enclosure"
  loading="lazy"
  style="display:block;width:100%;height:clamp(440px,65vh,720px);border:0"
></iframe>
```

For just the interactive model, publish **index.html** and the **viewer/** directory together. You can leave the CAD inputs and fabrication download in your repo. The page uses relative paths and local JavaScript. It needs WebGL and gzip support through DecompressionStream. A current browser can open index.html offline. A repository's file preview may show the HTML source instead of running it. Use the published site URL in the iframe.

Drag to rotate, scroll to zoom, or right-drag to pan. Use Parts to hide individual groups. Hide PCB and Cans to inspect the four spacers. Explode separates the assembly. Reset restores the 20° view. Gold highlights the module screws and clips.

## Make a copy

Extract **fabrication.zip** to get the six production STLs, the individual and combined DXFs, and optional test pieces. Read **ASSEMBLY.md** before printing. The filenames specify quantities. Use the combined laser drawing once or the individual drawings. The input models describe the electronics for fit checks. This package reproduces the enclosure and stand.

## Rebuild from the source models

Install [uv](https://docs.astral.sh/uv/). From the directory containing this README, run

```sh
uv run build.py
```

The first run needs network access to fetch Python 3.12 and the pinned CAD dependencies unless they are cached. No CAD app, Node, or separate model download is needed. Both original single-module and controller STEP inputs are compressed in inputs/. The script extracts them temporarily. Keep these two source files even if you remove the generated files.

- **build/mount** and **build/stand** contain printable STLs and editable STEP parts.
- **build/cut** contains DXFs and the individual sheet parts as STEP. **build/test** contains the test pieces.
- **build/cad** contains the 20° assembly STEP, the mated module STEP, the transducer pattern and fit reports. The script checks the solids, printable meshes, screw sockets, seam and four stand positions.
- The command replaces **viewer/model.js** and **fabrication.zip**. It leaves the site code, instructions and BOM alone. Keep the generated build/ directory out of Git. To minimize repository size further, omit fabrication.zip if people will regenerate the parts locally.

Only the viewer mesh uses rounded coordinates (0.01 mm). Print or cut from the fabrication files. Parameters are near the top of build.py and dimensions are in millimeters. If changing geometry, review assembly clearances, the sheet layout and the hardware list before publishing a new version.

## Fit notes

The nominal 0.182 in sheet geometry preserves the original cut patterns. Unmasked stock measured 0.166 in on the prototype. Check the pivots, spacer orientation, connector access and screw engagement on the actual parts. The reference STEP has overlapping cylinder and PCB volumes. The assembly uses only the portions of those cylinders above the PCB face. The screen envelope is estimated. The former rear block is checked separately as clearance space. CAD interference checks do not measure holding force, print tolerances or stability.

Three.js and OrbitControls are bundled locally under the [MIT license](viewer/LICENSE.txt).
