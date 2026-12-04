# PC00780 Build Guide

**PC00780_Build_Guide.html** - open in Chrome or Edge. Works offline, no install.
Pick the final SKU (PC00780-XXXX). The guide shows the base board to start from, then one step at a time:
what to do, every part with ref des / PN / qty / what is on the base board now, and the parts highlighted on the 3D board.
Progress is saved per SKU + serial number on that PC. "Print traveler" gives a paper checklist with sign-off lines.

- **3D / 2D toggle** (top-left of the viewer). 2D is a flat top view: copper, pads and silkscreen from the PC00781 rev D
  Gerbers, with the part bodies from PC00780.stp rendered straight down on top. Small SMT parts the STEP leaves out are
  drawn over their pads. The step's parts are boxed in orange and labelled with the new value (e.g. `R120 · 95.3K`,
  `K1 · remove`). **Parts: solid / see-through / off** lets the tech look under heatsinks and big parts.
  Drag to pan, scroll to zoom. The choice is remembered.
- **Report issue** on any step logs a problem (text + name, tied to SKU, S/N and step). **Issue log** lists everything
  logged on that PC and exports a CSV for Engineering. Logged issues also print on the traveler.

**ISSUES.md** - open engineering items found while building the guide (RTV cure time, label location and policy,
BOM vs WI ref des conflicts such as 4017 K5/K1, SKUs inferred from BOMs, missing BOMs). Regenerated on every rebuild.

**pc00780_build_steps.json** - the step data behind the guide (for engineering review).

**PC00780_board_3D.glb** - the 3D board from PC00780.stp (opens in Windows 3D Viewer).

## Where the steps come from
- Oracle ref des BOMs (record of truth for PN, qty, ref des). Every level-1 BOM line lands in a step with the exact BOM qty (checked by `verify.py`).
- `pc00780_mod_catalog.json` + the Variant x Mod Matrix: how each change is made and the order.
- SKUs not in the matrix yet: mods are inferred from their BOM; anything not explained by a mod is listed as "BOM changes".
- RTV, Kapton, Loctite and ties are pulled into one "Secure & seal" step; labels get their own step. Where no WI says
  where they go or how long RTV cures, the step carries an amber "Engineering to confirm" note.

## Adding more boards
Drop new Oracle "BOM Reference Designator" exports into `Oracle BOM\` (or `Oracle BOM\New folder\`), then:

    cd builder
    pip install openpyxl pandas lxml numpy scipy
    python rebuild.py "D:\Downloads\PCBA_Review\PCBA_Review"

This rewrites the HTML, the JSON and ISSUES.md in this folder.
