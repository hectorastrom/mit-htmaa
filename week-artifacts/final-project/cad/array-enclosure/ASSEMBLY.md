# Array 09 · Screw-mounted enclosure

**Extract [fabrication.zip](fabrication.zip) first.** All part paths below refer to its contents. Open [index.html](index.html) in a browser with WebGL. The viewer works offline. Drag to rotate, scroll to zoom, and try the four angle buttons. To see the spacers, turn off PCB and Cans or use the explode slider.



**Keep the acrylic you already cut.** The mounting system uses four outer screws through the PCBs and two short clips at the center seam. Each outer screw passes through a 5 mm spacer into a beam. The clips hold down both inside edges. The four PCB holes next to the seam stay empty. No foam is needed.

## Parts to print

Each STL contains one piece. Use the quantity in the table. If you already printed the Array 08 stand parts, only print the three rows in the mount folder.

| File | Copies | Orientation |
|---|---:|---|
| Screw beam · `mount/screw_beam_x2.stl` | 2 | Broad back flat on the bed |
| Center clip · `mount/center_clip_x2.stl` | 2 | Two little raised pads facing up |
| Spacer · `mount/spacer_x4.stl` | 4 | Flat with the hole vertical, 5 mm high |
| Hinge bracket or clevis · `stand/clevis_x4.stl` | 4 | U open at the top |
| Track · `stand/track_x2.stl` | 2 | Channel facing up |
| Controller tray · `stand/tray_x1.stl` | 1 | Three posts pointing up |

Use PETG at 100% in millimeters. Start with a 0.4 mm nozzle, 0.2 mm layers, five walls, five top and bottom layers and 40% infill. Keep supports out of holes. Check the small spacers for a raised lip along the bottom edge and make sure they sit flat.

## Hardware for one enclosure

| Quantity | Hardware | Where it goes |
|---:|---|---|
| 36 | M3 brass heat-set inserts, 3 mm long, about 5 mm outside diameter | 20 in beams, 8 in brackets, 4 in tracks, 4 in tray |
| 32 | M3 × 8 button heads | 30 through the acrylic, 2 for the short clips |
| 4 | M3 × 12 button heads | Outside PCB corners through spacers |
| 6 | M3 × 20 bolts and 6 nylon locknuts | Stand pivots and track locks |
| 3 | M2 × 6 thread-forming screws for plastic | Controller board |
| 4 | Adhesive rubber feet, about 12 mm across and 5 mm tall | Under base |

See [BOM.csv](BOM.csv) for the full list. Check that the outer screw heads have a clear bearing area on each board, with no exposed traces or components underneath. The model uses 5.6 mm diameter heads at the four PCB corners.

## Sheet thickness and screw fit

The reference CAD and the laser files retain the original 0.182 in design. Your unmasked sheet measured **0.166 in (4.216 mm)**. This leaves about 1.03 mm total side play in the 5.25 mm hinge slots. Center each arm and side tab. Check that all six bolts go through freely. The M3 × 8 screws will enter the printed parts by about 3.78 mm through that sheet. Check that each panel sits flat before the screw runs out of space. The physical fit with the thinner sheet has not been tested.

## Make and check

### 1. Use the fit you tested

**Keep the same laser settings you used for the acrylic strip.** Your M3 bolt turned freely in hole 1, the tightest hole on the strip. The new drawings use that size throughout. The actual opening may be slightly larger than 3.2 mm once the laser cuts it. Leave any existing compensation settings as they were. No extra adjustment is needed.

Use your existing strip. With the little square notch at the bottom left, **hole 1 is the leftmost hole**. Try the short M3 × 8 panel screw in that hole too. It should slide through by hand without turning. Save the strip for the hinge test below.

If you change machines, sheet or laser settings, cut another strip · `test/kerf_strip_x1.dxf` at 100% size. Check the outline is 50 × 15 mm. The holes from left to right are 3.2, 3.3, 3.4, 3.5 and 3.6 mm. Test hole 1 again with both screws before cutting the panels. If either binds, check the film and test from both sides. Don’t force a screw through acrylic.

### 2. Test the printed parts

The new test strip · `test/bore_strip_x1.stl` is optional. It reproduces the updated holes in their actual print directions. The three insert holes are all the same size now. If you have one spare insert, try the first hole.

Lay the strip flat with the notch at bottom left and the raised block at the right.

1. **Leftmost hole.** Rest a 3 mm long M3 insert in the wide opening so it stands straight. Heat it with your insert tool and guide it straight down until the brass is level with the plastic. Stop there and let it cool completely. The wider space below the insert should remain open for the screw tip.
2. **Check the screw path.** Hold a piece of your cut acrylic against the cooled insert with a mounting hole lined up. Turn an M3 × 8 screw through it by hand. It should snug the sheet down before the tip hits anything. Back it out and check that the insert stays put. If it jams, remove the screw and inspect the opening from behind for plastic. Don’t force it through the brass.
3. **Second hole.** Flip the strip over to start this insert from the bottom, as on the bases of the brackets and tracks. The hole in the right end of the raised block lets you try the sideways holes used at the ends of the beams.
4. **Small raised round post.** Put the M2 × 6 screw in the wide opening. Hold the strip still and use a hand screwdriver with gentle downward pressure. For a realistic trial, drive it about 4.5 mm into the post, leaving about 1.5 mm below the head for the thickness of the controller board. Back it out. It should grip without cracking the post. The screw does not need to come out the other side.
5. **Plain hole between the post and end block.** Slide the M3 × 20 pivot bolt through by hand.

**Try the hinge.** Slip the acrylic strip between the two sides of the U. Line up hole 1, nearest the notch, with the holes in the bracket. Slide the bolt through all three layers. The acrylic should swing freely without much side-to-side wobble. If the bolt sticks, try it in the empty bracket to see which part is tight. Clear any loose plastic from the holes. If the acrylic itself won’t fit in the slot, check its thickness. Keep the pivot loose enough for the arm to swing.

### 3. Cut and print the remaining parts

- **Laser cut** the full layout · `cut/ALL_once_530x220.dxf` once, or use the individual DXFs. You need one base, one back, two sides and two narrow arms called links. The base should measure 184 × 200 mm. Cut the holes and cable windows before cutting around the outside of each piece so the pieces stay in place. Remove the film and check for cracks around the holes.
- **Print** two screw beams, two center clips, four spacers, four hinge brackets total, two long tracks and one controller tray. Count the test bracket if it passed. Use the orientation in the files, with the track openings and tray posts facing up. Check that the beams sit flat on the bench.

### 4. Put the brass inserts in the printed parts

Do this before attaching any acrylic or electronics. Use the same method that worked on the strip. The holes in the parts have limited depth, so use your 3 mm long inserts, about 5 mm across the outside. Stop when the top of each insert is level with the plastic.

| Part | Where the inserts go | Total |
|---|---|---:|
| 2 beams | On each beam, 3 on the back, 2 at each end and 3 facing front (two recessed outer seats and one center hole) | 20 |
| 4 hinge brackets | 2 underneath each | 8 |
| 2 tracks | 2 underneath each | 4 |
| 1 controller tray | 4 underneath, leaving the three small posts empty | 4 |

You’ll use **36 inserts** in the enclosure, plus any you used for testing. Leave the sideways holes in the brackets and tracks open for the bolts.

## Assembly order

Open the [3D viewer](index.html) to match the parts to the picture. Keep the power disconnected. The smaller panel holes leave less room for adjustment. Start all the screws for each part loosely, then tighten them just until the part sits flat. If a screw stops turning while the part still rattles, check its length before tightening further.

### 1. Build the base

1. Lay the largest acrylic sheet on the bench with the two close pairs of holes nearest you. This is the front.
2. Put a U-shaped hinge bracket over each front pair. Put the two long tracks over the remaining holes, running toward the back. The narrow arms will sit in these channels.
3. Put **eight M3 × 8 screws** through the underside of the base into the brass inserts, two per part. Stick a rubber foot under each corner, about 10 mm in from both edges, so the screw heads clear the table.

### 2. Attach the screen and rear hinges

1. Hold the back panel upright. The four holes for the screen tray form a rectangle near the top. Look at the panel from behind, as if you were using the screen.
2. Place the tray on the upper half with its three small posts facing you. The corner **without a post goes at the upper right**. Put the two remaining U-shaped brackets below the tray. Their pivot bolts should run left to right.
3. From the other side of the panel, use **eight M3 × 8 screws** to attach the tray and brackets. Start each M2 screw in its empty post for a couple of turns, then remove it. Set the controller board on the three posts with the screen facing you. Check that nothing underneath rests on the tray. Use **three M2 × 6 screws** through the board into the posts.

### 3. Build the frame

1. Turn the panel around so the screen faces away from you. Fit one beam across the top and one across the bottom. The top ledges point down and the bottom ledges point up. You should see three brass inserts facing you on each beam.
2. Put **six M3 × 8 screws** through the back panel into the beams, three per beam.
3. Hold the acrylic sides in place. The cable windows go at the top. The rounded tabs with a hole in them stick down and toward the back. These tabs form the bottom hinges. Check that your cable plug fits through the window now. If needed, feed the cable through before attaching the side.
4. Use **eight M3 × 8 screws**, four per side. Check that both sides sit flat against the ends of the beams.

### 4. Fit the two modules

1. On a flat bench, put both modules side by side with the transducers facing up and the connectors at the same end. Hold the bottom edges against a straightedge and slide the boards together. The metal cylinders should nest between one another and the board edges should touch. **Stop if the cylinders rub or the connectors resist.** There’s only about 0.1 mm between the closest cylinders.
2. Support the frame face up without putting weight on the screen. Look at it with the header end at the top. Place one spacer on each recessed outer seat. Keep the **7 mm edge horizontal**. On both left spacers the hole goes toward the lower left. On both right spacers it goes toward the lower right. Flip the spacer over to change sides. The hole should line up with the brass insert.
3. Lower both boards together onto the spacers and the ledges at the center. Check that the headers clear the upper spacers. The board edges should meet evenly all the way down. If a screw does not line up, check the spacers before moving the boards.
4. Start **four M3 × 12 screws**, one at each outside corner. Each passes through a PCB and a spacer into a beam. Leave the four holes nearest the center seam empty. The screw enters the beam by about 5.4 mm, so check for plastic under each insert if a screw stops early.
5. Place one short clip over each end of the center seam. The two little raised pads face the boards, one touching each PCB. The clip hole lines up with the center insert in the beam. Start **one M3 × 8 screw per clip**. The upper clip points down toward the boards and the lower clip points up.
6. Tighten all six screws a little at a time, alternating sides. Stop as soon as the boards stay flat and still. Never use a screw to pull misaligned holes together. Check that the clips touch both inner edges, no PCB bends, and the transducers still clear each other.
7. Route the cable from the outer connector through the side window to the rear controller. Fasten it to the moving frame so it stays clear of the arms and leaves slack at the plug.

### 5. Join the frame to the stand

Keep the frame supported until **both arms are bolted in at both ends**. Each of the six joints uses one **M3 × 20 bolt and one M3 locknut**. The locknut is the nut with a nylon ring inside.

1. Lower the rounded tabs on the side panels into the two U-shaped brackets on the base. Slide a bolt through each bracket and tab. Fit the locknuts.
2. Put one end of each narrow acrylic arm into a bracket on the back of the frame. Bolt both in place.
3. Lower the free ends into the long tracks. Start with the **second hole from the front on both sides** for a 20° tilt. Slide the last two bolts through the tracks and arms and fit the locknuts.
4. Check that each bolt reaches through the nylon ring. The arms should still turn without the bracket squeezing the acrylic. If the holes don’t line up, support the frame and change its angle slightly until the bolts slide in.

| Count holes from the front of each track | Backward tilt |
|---|---:|
| First, nearest the base hinges | 10° |
| Second | 20° |
| Third | 30° |
| Fourth, farthest from the base hinges | 42° |

**To change the angle**, support the frame, remove the two bolts in the tracks, move both arms to the same numbered hole and reinstall both bolts and nuts before letting go.

Before powering up, try all four positions on a flat bench. Check that all four feet stay down when you touch the screen, the cable stays loose and the arms don’t catch on anything. The physical build still needs testing for stability, wear, heat and sound performance.

