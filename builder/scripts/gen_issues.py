"""Write ISSUES.md: open engineering items found while building the PC00780 traveler."""
import json, sys, collections, datetime

d = json.load(open(sys.argv[1]))
out = sys.argv[2]
GLOBAL_MARKERS = ('No WI defines RTV', 'No WI or drawing shows where the label', 'Label policy differs',
                  'Not covered by a mod in the catalog', 'Mods for this SKU were inferred')

skus = sorted(d['skus'], key=lambda s: -(s['usage'] or 0))
L = []
L.append('# PC00780 traveler - open issues\n')
L.append(f'Generated {d["built"]} from the Oracle ref des BOMs, the mod catalog and the WI review. '
         'Rebuilding the guide regenerates this file. Shop-floor problems are logged in the app '
         '(**Report issue** on any step, then **Issue log > Export CSV**); add them here when Engineering accepts them.\n')

L.append('## Status legend\n')
L.append('| Status | Meaning |\n|---|---|\n| OPEN | Needs an Engineering decision |\n| WORKAROUND | Guide tells the tech what to do for now |\n| INFO | Known limit, no action needed |\n')

L.append('## Applies to every SKU\n')
L.append('| # | Status | Issue | What the guide does now | Owner / action |')
L.append('|---|---|---|---|---|')
inactive = sorted({l['pn'] for s in skus for st in s['steps'] for l in st['lines'] if 'inactive' in (l.get('desc') or '').lower()})
inferred = [s['sku'] for s in skus if not s['in_matrix']]
G = [
    ('OPEN', 'No WI gives RTV bead size or cure time before handling / ICT.',
     'Secure & seal step lists where RTV goes (from the WIs) and flags cure time.', 'Engineering: set a shop standard and add it to the guide.'),
    ('OPEN', 'No WI or drawing shows where the PN / serial labels go. Base boards already carry LA00016 + LA00294.',
     'Labels step prints and applies the label PNs on the BOM; location flagged.', 'Engineering: cover base label or place beside it? Add to assy drawing.'),
    ('OPEN', 'Label policy differs by SKU: PN + serial, PN only, or no label line (review issue I-40).',
     'Follows each BOM as-is.', 'Engineering: pick one policy, fix BOMs.'),
    ('OPEN', f'Inactive part on conversion BOMs: {", ".join(inactive) or "none"} (Kapton tape, review issue I-18).',
     'Step flags "check stock / alternate".', 'Engineering: replace with active Kapton PN at an inch qty.'),
    ('OPEN', 'Fan mounting and where the fan plugs in are not in any WI (FANS mod).',
     'Step lists fan, housing and crimp pins; flagged.', 'Engineering: add to a mod WI.'),
    ('OPEN', f'{len(inferred)} SKUs are not in the mod matrix; their mods were inferred from the BOM: {", ".join(x.replace("PC00780-", "") for x in inferred)}.',
     'Start step says so; BOM lines no mod explains are listed as "BOM changes".', 'Engineering: review and add to PC00780_Mod_Structure.xlsx.'),
    ('OPEN', f'{len(d["missing"])} PC00780 SKUs have no Oracle ref des BOM in the review folder (see list below).',
     'Listed in the app as not available.', 'Export the Oracle "BOM Reference Designator" report, drop it in Oracle BOM\\, rebuild.'),
    ('INFO', 'PC00780-5000 and PC00780-6000 are full builds from bare PCB PC00781-05, not conversions.',
     'Listed under full builds; tech uses WI00435 / WI00440.', '-'),
    ('INFO', 'Board views use the Altium model of PC00781-05 rev B (every part) and the PC00781 rev D Gerbers / test-point data. ERP base boards use PC00781-05 rev C.',
     'Part positions agree between the rev B model and rev D test-point data (median offset 0 mm over 1,120 parts).', 'Engineering: confirm rev C matches rev B/D placement.'),
    ('INFO', 'Most SMT parts (927 of 1,129) are on the BOTTOM side, including the R120 / R67 / R194 / THD / charger resistors.',
     'Guide shows a Side column, a "flip the board" banner, and switches the 2D/3D view to the bottom automatically.', 'Consider adding side to the WIs.'),
    ('INFO', 'Z10 / Z11 (120/240 V circuit, WI00320) are not in the board model or test-point data.',
     'Listed as "not located"; no highlight.', 'Engineering: add their location to WI00320.'),
    ('OPEN', 'BOM ref des R_C187 / C_R187 (THD 4 on 3020, 3032, 3040) do not exist in the rev B / rev D board data.',
     'View points at C187 / R187; flagged on the step.', 'Engineering: confirm footprint names on the rev C board and fix the BOM.'),
    ('INFO', 'Shunt headers J13 / J14 / J15 / J26 / J28 and QD tabs J41 / J42 have no 3D body in the model.',
     'Drawn as an outline box in 3D and a dark block in 2D.', '-'),
]
for i, (st, iss, now, act) in enumerate(G, 1):
    L.append(f'| G{i:02d} | {st} | {iss} | {now} | {act} |')
L.append('')

L.append('## By SKU\n')
L.append('Only SKU-specific flags are listed; the items above are left out. Review issue IDs (I-xx) refer to the Issues tab in PC00780_Mod_Structure.xlsx.\n')
n = 0
for s in skus:
    rows = []
    for st in s['steps']:
        for f in st.get('flags', []):
            if any(m in f for m in GLOBAL_MARKERS):
                continue
            if 'Inactive in ERP' in f or 'No WI covers fan mounting' in f:
                continue
            rows.append((st['n'], st['title'], f))
    other = sum(len(st['lines']) for st in s['steps'] if st['kind'] == 'other')
    if other:
        rows.append(('-', 'BOM changes', f'{other} BOM line(s) are not explained by a catalog mod. Consider adding a mod.'))
    if not s['steps'] or not any(st['kind'] == 'label' and st['lines'] for st in s['steps']):
        rows.append(('-', 'Labels', 'No label line on this BOM; board leaves with the base PN label.'))
    rev_ids = [f"{x['id']} ({x['sev']})" for x in s.get('issues', [])]
    if not rows and not rev_ids:
        continue
    n += 1
    use = f", {round(s['usage'])}/yr" if s['usage'] else ''
    L.append(f"### {s['sku']} rev {s['rev']} (base {s['base']}{use})\n")
    if rev_ids:
        L.append('Review issues: ' + ', '.join(rev_ids) + '\n')
    if rows:
        L.append('| Step | Where | Issue |\n|---|---|---|')
        seen = set()
        for a, b, c in rows:
            if (b, c) in seen:
                continue
            seen.add((b, c))
            L.append(f'| {a} | {b} | {c} |')
        L.append('')

L.append('## SKUs with no ref des BOM yet (top 40 by yearly use)\n')
L.append('| SKU | Description | Yearly use | WIs on file |\n|---|---|---|---|')
for m in d['missing'][:40]:
    L.append(f"| {m['sku']} | {m['desc']} | {round(m['usage'], 1) if m['usage'] else ''} | {m['wis'] or ''} |")
L.append(f"\n{max(0, len(d['missing']) - 40)} more are listed in the app under \"Boards with no ref des BOM\".\n")
open(out, 'w').write('\n'.join(L) + '\n')
print('ISSUES.md written,', n, 'SKUs with specific issues')
