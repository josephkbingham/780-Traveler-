# PC00780 Build Guide

**PC00780_Build_Guide.html** opens in Chrome or Edge. It works offline and needs no install.

A technician picks the final SKU (PC00780-XXXX). The guide shows the one base board to start from, then goes through the build a step at a time:
- **What to do:** plain instructions taken from the WIs.
- **Parts table:** the action, the ref des, the **side (Top / Bottom)**, the part number, the qty, and what is on the base board at that spot now.
- **Board view:** the parts for the step highlighted on the board, labelled with the new value (`R120 · 95.3K`, `K1 · remove`).

| Feature | What it does |
|---|---|
| **3D / 2D** | 3D is the Altium model of PC00781-05 rev B, with every part. Each part highlights exactly. 2D is a flat view: the Gerber copper, pads and silkscreen with the part bodies rendered on top. |
| **Top / Bottom** | 927 of the 1,129 parts are SMT parts on the **bottom**. That includes the battery-voltage, power, THD and charger resistors. The view flips to the bottom on its own when a step's parts are there and shows a "flip the board" banner. The 2D bottom view is mirrored, so it matches the board in your hand. |
| **Parts: solid / see-through / off** | In 2D, lets you see under heatsinks and large parts. |
| **Find ref des** | Type any ref des, such as `R120`, to jump to it. |
| **Progress** | Saved on that PC for each SKU and board S/N. Arrow keys move between steps. The last step shows a "board complete" summary. |
| **Report issue / Issue log** | Log a problem on any step. The log exports to CSV for Engineering, and the issues print on the traveler. |
| **Print traveler** | A paper checklist with each step's completion time, the side for every part, and sign-off lines. |

**ISSUES.md** lists the open engineering items found while building the guide: RTV cure time, label location and policy, BOM vs WI ref des conflicts (for example the K5 / K1 mismatch on 4017), the R_C187 / C_R187 names, the SKUs whose mods were inferred from their BOM, and the boards still missing a BOM. It is regenerated on every rebuild.

**pc00780_build_steps.json** holds the step data behind the guide, for engineering review.
**PC00780_board_3D.glb** is the board model. It opens in Windows 3D Viewer.

## Where the steps come from
- **Oracle ref des BOMs** are the record of truth for part number, qty and ref des. `verify.py` checks that every level-1 BOM line lands in a step with its exact BOM qty. It passes for all 46 SKUs.
- **`pc00780_mod_catalog.json` + the Variant x Mod Matrix** give how each change is made and the order of the steps.
- **SKUs not in the matrix yet** have their mods inferred from their BOM. Any BOM line a mod doesn't explain is listed under "BOM changes".
- **RTV, Kapton, Loctite and ties** are collected in one "Secure & seal" step, and **labels** get their own step. Where no WI says where they go or how long RTV cures, the step carries an amber "Engineering to confirm" note.
- **Board data:** the Altium STEP of PC00781-05 rev B (parts and sides), plus the PC00781 rev D Gerbers and IPC-356 test-point file. Part positions agree between them to within 0 mm (median over 1,120 parts).

## Adding more boards
Drop new Oracle "BOM Reference Designator" exports into `Oracle BOM\` (or `Oracle BOM\New folder\`), then run:

    cd builder
    pip install openpyxl pandas lxml numpy scipy
    python rebuild.py "D:\Downloads\PCBA_Review\PCBA_Review"

This rewrites the HTML, the JSON and ISSUES.md in this folder. The board model only needs rebuilding if the STEP changes; `rebuild.py` lists those commands at the top.
