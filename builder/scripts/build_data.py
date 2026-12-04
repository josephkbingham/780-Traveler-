"""Build per-SKU technician steps: base PCBA -> final PC00780-XXXX SKU.

Sources (all from the user's PCBA_Review folder):
  oracle_refdes_boms.json      Oracle BOMs with ref des (record of truth for PN / qty / refdes)
  pc00780_mod_catalog.json     function-based mod catalog (actions, how the change is made)
  PC00780_Mod_Structure.xlsx   Variant x Mod matrix, Issues, Summary
  wi_part_changes.json         WI summaries (for how-to text)
  wi_docs_by_bom.xlsx          full PC00780 list (to show SKUs with no BOM yet)
"""
import json, re, sys, collections, openpyxl

SRC = sys.argv[1]
OUT = sys.argv[2]

oracle = json.load(open(sys.argv[4]))
cat = json.load(open(f'{SRC}/pc00780_mod_catalog.json'))
wis = json.load(open(f'{SRC}/wi_part_changes.json'))
wb = openpyxl.load_workbook(f'{SRC}/PC00780_Mod_Structure.xlsx', data_only=True)
wbu = openpyxl.load_workbook(f'{SRC}/wi_docs_by_bom.xlsx', data_only=True)
ipc = json.load(open(sys.argv[3]))
IPC_REFS = set(ipc)
if len(sys.argv) > 5:   # ref des present in the per-part 3D model count as locatable too
    IPC_REFS |= set(json.load(open(sys.argv[5]))['parts'])

def norm(pn):
    return re.sub(r'[^0-9A-Z]', '', str(pn or '').upper()).lstrip('0')

# ---------------- matrix / summary / issues ----------------
ws = wb['Variant x Mod Matrix']
rows = list(ws.iter_rows(values_only=True))
hdr = rows[0]
matrix = {}
for r in rows[1:]:
    if not r[0] or not str(r[0]).startswith('PC00780'):
        continue
    d = dict(zip(hdr, r))
    matrix[r[0]] = d
MOD_COLS = [h for h in hdr if h not in ('Variant', 'Base', 'Current WIs', 'Verification')]

summary = {}
for r in wb['Summary'].iter_rows(min_row=2, values_only=True):
    if r[0] and str(r[0]).startswith('PC00780'):
        summary[r[0]] = dict(set=r[1], usage=r[11], result=r[10])

issues = []
for r in wb['Issues'].iter_rows(min_row=2, values_only=True):
    if r[0] and r[5 - 1]:
        issues.append(dict(id=r[0], sev=r[1], cat=r[2], variants=str(r[3] or ''), finding=r[4], rec=r[6], source=r[7]))

catmods = {m['mod_id']: m for m in cat['mods']}

# ---------------- how-to text (from WIs / Mods tab) ----------------
HOWTO = {
    ('SHUNTS', 'STD'): ["Push a shunt jumper (J-82811) onto each header: J13 (PWM), J15 (housekeeping), J26 (input sense)."],
    ('BATT-TYPE', 'PB'): ["Install the NTC thermistor (5400020) at J32.", "Push a shunt jumper onto J44 (lead-acid select)."],
    ('BATT-TYPE', 'PB-EXT'): ["External battery pack: shunt jumper on J44 only. No thermistor at J32."],
    ('NO-BYPASS', 'YES'): ["Desolder and remove relay K1.",
                           "Solder a 1-1/8 in piece of 12 AWG solid wire (7800132) between K1 pads 3 and 5.",
                           "Install a test pin (850511) in K1 pad 1."],
    ('DC-DC', 'YES'): ["Desolder and remove relay K5.",
                       "Solder the QD tabs (862409) into J41 and J42.",
                       "Cut the trace at JP_SAT1.",
                       "Solder a 0 ohm jumper (480000) at JP_SAT2."],
    ('MASTER-SLAVE', 'MASTER'): ["Change R194 to 75.0K now.", "R312 comes off AFTER the board returns from ICT (see the ICT step)."],
    ('MASTER-SLAVE', 'SLAVE'): ["Change R194 to 75.0K now.",
                                "After the board returns from ICT: remove R312, R314, R316, R318 and push a shunt onto J14 (see the after-ICT step)."],
    ('R1R2', 'STD'): ["Build two 10 ohm 12.5 W resistors (4400032): bend both leads 90 deg, solder 20 AWG wire (7800013) to each lead, heat-shrink every joint (79-00002).",
                      "Resistor 1 sits on top of relay K3 - solder its wires into the R1 pads.",
                      "Resistor 2 sits on top of relay K5 - solder its wires into the R2 pads.",
                      "Glue-down and RTV over the joints is done in the 'Secure & seal' step."],
    ('R1R2', 'K1-MOUNT'): ["Build two 10 ohm 12.5 W resistors (4400032) with 20 AWG leads (7800013), heat-shrink every joint.",
                           "Resistor 1 sits on top of relay K1 - solder its wires into R1.",
                           "Resistor 2 sits on top of relay K5 - solder its wires into R2.",
                           "Glue-down with RTV is done in the 'Secure & seal' step."],
    ('R1R2', 'R2-ON-K3'): ["Desolder and remove relay K3.",
                           "Build ONE 10 ohm 12.5 W resistor (4400032) with a 4.5 in and a 3.5 in 20 AWG lead, heat-shrink both joints.",
                           "Place it in the K3 location and solder the leads into R2. No R1 on this board.",
                           "Kapton tape and RTV are applied in the 'Secure & seal' step."],
    ('R1R2', 'R2-ON-K5'): ["K3 STAYS on this board.",
                           "Build ONE 10 ohm 12.5 W resistor (4400032) with two 2 in 20 AWG leads, heat-shrink both joints.",
                           "Place it on top of relay K5 and solder the leads into R2. No R1 on this board.",
                           "RTV is applied in the 'Secure & seal' step."],
    ('R1R2', 'R1-ONLY'): ["Build ONE 10 ohm 12.5 W resistor (4400032) with two 2 in 20 AWG leads, heat-shrink both joints.",
                          "Place it on top of the part at K3 and solder the leads into R1. No R2 on this board.",
                          "RTV is applied in the 'Secure & seal' step."],
    ('R1R2', 'RH-R195'): ["Give the 10 ohm 3 W resistor (4400022) a 1.5 in and a 2 in 22 AWG lead with heat shrink.",
                          "Solder it into the R195 location.", "RTV is applied in the 'Secure & seal' step."],
    ('L2-REMOVED', 'JUMPER'): ["L2 is not fitted on this base. Solder a 2 in 22 AWG wire (7800018) from L2 pad 1 to L7 pad 1."],
    ('L2-REMOVED', 'REMOVE'): ["Remove L2, C52, C53 and R195.",
                               "The Q5/Q7/R70/R74 removal and the L2-1 to L7-1 wire are done AFTER ICT (see the after-ICT step)."],
    ('L4-FIT', 'YES'): ["This base leaves L4 empty. Install the 525 uH inductor (I-77010) at L4."],
    ('L4-REMOTE', 'YES'): ["If an L4 is fitted, remove it.",
                           "Solder 22 in of 18 AWG wire (7800230) to each lead of the potted 525 uH inductor (I-77094) and heat-shrink the joints (79-00014).",
                           "Solder the leads into the L4 pads. Cable ties and the tie mount are done in the 'Secure & seal' step."],
    ('U34-REMOTE', 'YES'): ["Remove U34 with its heatsink.",
                            "Add 2.25 in 22 AWG leads (7800018) to each U34 pin with 0.5 in 1/16 heat shrink (79-00007).",
                            "Solder the leads back into the U34 pads. The part is fixed down in the 'Secure & seal' step."],
    ('WRPFC-SYNC', '2'): ["Run a 30 AWG wire (780319) from J48 pin 10 to J18 pin B11.",
                          "Tack the wire down with Loctite 382 + 7452 accelerator (in the 'Secure & seal' step)."],
    ('OUTPUT', '120-CA'): ["Plug a CA00342 cable from J1 to J29 and a second from J30 to J40."],
    ('OUTPUT', '240'): ["Plug one CA00342 cable from J1 to J30."],
    ('OUTPUT', '120-1U'): ["Plug a CA00105 cable from J1 to J29 and a second from J30 to J40."],
    ('OUTPUT', '120-WIRE'): ["Crimp QD lugs (1900010) on two 12 AWG wires (7800051).",
                             "Run one wire J29 to J1 and the other J40 to J30 (WI uses 6 in + 4 in)."],
    ('OUTPUT', '120-RH'): ["Plug a CA00342 cable from J1 to J29.",
                           "Run a 12 AWG wire with a QD lug from J40 to J30 (WI00452 step 13)."],
    ('OUTPUT', 'SEL-240'): ["Cut the Z10 and Z11 traces.", "Install U14 (CD4066B) and U21 (TS321); 4.02K at Z11.",
                            "Change R334, R21 and R262.",
                            "Wire a 0.022 uF cap from U25 pin 12 to a ground via on 30 AWG wire. Do NOT solder to the IC body; tack it with Loctite 382 + accelerator.",
                            "Strap for 240 V: plug one CA00342 cable from J1 to J30."],
    ('FANS', 'HS1'): ["Fit the 40 mm fan (6100003) on heatsink H1. Crimp the 2 pins (1900034) on the fan leads and insert them in the housing (1900033)."],
    ('FANS', 'HS1+HS2'): ["Fit a 40 mm fan (6100003) on heatsink H1 and one on H2. Crimp the pins (1900034) on the fan leads and insert them in the housings (1900033)."],
    ('CYCLON', 'YES'): ["Change R116, R117, R118, R121 and R128 to the Cyclon charge values listed."],
}
TBD = {
    ('FANS',): "No WI covers fan mounting or where the fan plugs in. Engineering to confirm.",
}

# Where RTV / Kapton / Loctite / ties go, per mod value (from WIs)
SEAL = {
    ('R1R2', 'STD'): "RTV the R1 resistor body to the top of K3 and the R2 body to the top of K5. Cover the R1/R2 solder joints with RTV. (WI00062)",
    ('R1R2', 'K1-MOUNT'): "RTV the R1 resistor body to the top of K1 and the R2 body to the top of K5. Cover the R1/R2 solder joints with RTV. (WI00262 / WI00496 / WI00413)",
    ('R1R2', 'R2-ON-K3'): "Kapton tape under the R2 resistor in the K3 location, then RTV it down. (WI00222 / WI00258)",
    ('R1R2', 'R2-ON-K5'): "RTV the R2 resistor to the top of K5. (WI00261 / WI00424)",
    ('R1R2', 'R1-ONLY'): "RTV the R1 resistor to the top of the part at K3. (WI00383)",
    ('R1R2', 'RH-R195'): "RTV the 3 W resistor at R195. (WI00452)",
    ('L4-REMOTE', 'YES'): "Dress the L4 leads with the cable ties and stick on the cable-tie mount. (WI00262 / WI00413 / WI00496)",
    ('U34-REMOTE', 'YES'): "Fix U34 / its heatsink with the Loctite + accelerator and RTV it to the PCB. (WI00270)",
    ('WRPFC-SYNC', '2'): "Tack the J48-J18 30 AWG wire along its run with Loctite 382; spray 7452 accelerator. (WI00462)",
    ('OUTPUT', 'SEL-240'): "Tack the U25-12 capacitor and 30 AWG wire with Loctite 382 + 7452 accelerator. No solder on the IC body. (WI00320)",
}
CONSUMABLE = {norm(p) for p in ['76-00022', '7600024', '76-00075', '76-00005', '7600003', '76-00054',
                                '9200014', '9200015', '9200021', '928056', '940410', 'C03-1000']}
LABEL_PNS = {norm('LA00016'), norm('LA00294')}

MOD_TITLES = {
    'SHUNTS': 'Shunt jumpers', 'BATT-TYPE': 'Battery type', 'BATT-V': 'Battery voltage (R120)',
    'POWER': 'Power level (R67)', 'THD': 'Input THD tuning', 'NO-BYPASS': 'No bypass (K1)',
    'MASTER-SLAVE': 'Parallel master / slave', 'OUTPUT': 'Output voltage connections',
    'R1R2': 'Bus resistors R1 / R2', 'WRPFC-SYNC': 'WRPFC sync wire', 'DC-DC': 'DC/DC input',
    'CHARGER': 'Charger current (R134)', 'FANS': 'Heatsink fans', 'L2-REMOVED': 'L2 removed',
    'L4-FIT': 'Fit L4', 'L4-REMOTE': 'L4 on flying leads', 'U34-REMOTE': 'U34 on flying leads',
    'LABEL': 'Labels', 'BUS-V': 'Bus voltage', 'CYCLON': 'Cyclon battery charge',
    'VICOR': 'Vicor interface', 'REDUCED-HS': 'Reduced-height heatsink parts', 'NO-BATTERY': 'No battery',
}
VALUE_TEXT = {
    ('BATT-TYPE', 'PB'): 'lead-acid', ('BATT-TYPE', 'PB-EXT'): 'lead-acid, external pack', ('BATT-TYPE', 'LI'): 'lithium',
    ('MASTER-SLAVE', 'MASTER'): 'Master', ('MASTER-SLAVE', 'SLAVE'): 'Slave',
    ('THD', 'THD1'): 'THD 1', ('THD', 'THD2'): 'THD 2', ('THD', 'THD3'): 'THD 3', ('THD', 'THD4'): 'THD 4', ('THD', 'THD5'): 'THD 5',
    ('POWER', '4K2'): '4.2 kVA', ('POWER', '8KWPK'): '8 kW peak', ('POWER', '1K05'): '1.05 kW', ('POWER', '600W'): '600 W',
    ('OUTPUT', '120-CA'): '120 V cables', ('OUTPUT', '120-WIRE'): '120 V wires', ('OUTPUT', '240'): '240 V',
    ('OUTPUT', 'SEL-240'): '120/240 V selectable', ('OUTPUT', '120-1U'): '120 V (1U cables)', ('OUTPUT', '120-RH'): '120 V (RH)',
    ('R1R2', 'STD'): 'on K3 and K5', ('R1R2', 'K1-MOUNT'): 'on K1 and K5', ('R1R2', 'R2-ON-K3'): 'R2 only, K3 removed',
    ('R1R2', 'R2-ON-K5'): 'R2 only, on K5', ('R1R2', 'R1-ONLY'): 'R1 only, on K3', ('R1R2', 'RH-R195'): '10 ohm at R195',
    ('L2-REMOVED', 'JUMPER'): 'wire L2 to L7', ('L2-REMOVED', 'REMOVE'): 'remove L2 and parts',
    ('FANS', 'HS1'): '1 fan', ('FANS', 'HS1+HS2'): '2 fans', ('WRPFC-SYNC', '2'): '2 WRPFC', ('WRPFC-SYNC', '3'): '3 WRPFC',
    ('CHARGER', '4A'): '4 A', ('CHARGER', '0.7A'): '0.7 A', ('CHARGER', '12A'): '12 A',
}
for _v in ['2', '3', '4', '5', '6', '7', '8', '12']:
    VALUE_TEXT[('BATT-V', _v)] = f"{_v} x 12 V ({int(_v)*12} V)"
VALUE_TEXT[('BATT-V', '9-PB')] = '9 x 12 V (108 V) lead'
VALUE_TEXT[('BATT-V', '9-LI')] = '108 V lithium'
VALUE_TEXT[('BATT-V', '10-LI')] = '120 V lithium'
VALUE_TEXT[('BATT-V', '12-LI')] = '144 V lithium'
ORDER_PRE = ['L2-REMOVED', 'NO-BYPASS', 'DC-DC', 'THD', 'POWER', 'BATT-V', 'CHARGER', 'BUS-V', 'CYCLON',
             'VICOR', 'MASTER-SLAVE', 'BATT-TYPE', 'L4-FIT', 'L4-REMOTE', 'U34-REMOTE', 'R1R2', 'FANS', 'WRPFC-SYNC']

TOK = re.compile(r'\b([A-Z]{1,3}_?[A-Z]*\d+[A-Z]?)\b')

def refs_of(text):
    """Ref des tokens in a free-text ref des field, mapped to the 3D/IPC names."""
    out = []
    for t in TOK.findall(str(text or '').upper()):
        t = {'HS1': 'H1', 'HS2': 'H2', 'K32': 'J32', 'R_C187': 'C187', 'C_R187': 'R187'}.get(t, t)
        if re.match(r'^(WI|PC|CA|LA|IP|FS)\d', t):
            continue
        if t not in out:
            out.append(t)
    return out

def parse_bom(sku):
    b = oracle[sku]
    base = None; delta = []; base_parts = {}
    parent = None
    for l in b['lines']:
        if l['level'] == 1:
            parent = l
            if l['pn'].startswith('PC00780'):
                base = l
            elif l['pn'].startswith('WI'):
                continue
            else:
                delta.append(dict(l))
        elif parent is not None and parent is base and l['level'] == 2:
            d0 = l['desc'].upper()
            minor = d0.startswith(('INSULATOR', 'SCREW', 'WASHER', 'NUT', 'TIE', 'WIRE', 'TUBING', 'RTV', 'ADHESIVE', 'CHEMICAL', 'INACTIVE'))
            for r in l.get('refs') or []:
                if r.upper() not in base_parts or not minor:
                    if r.upper() in base_parts and minor:
                        continue
                    base_parts.setdefault(r.upper(), (l['pn'], l['desc'])) if minor else base_parts.__setitem__(r.upper(), (l['pn'], l['desc']))
    return b, base, delta, base_parts

def fmt_qty(q):
    try:
        f = float(q)
        return str(int(f)) if f == int(f) else str(f)
    except Exception:
        return str(q)

def is_seewi(rd):
    return not rd or rd.strip().upper().startswith(('SEE', 'FOR '))

def verb(action, pn):
    n = norm(pn)
    if n == norm('J-82811'): return 'Install shunt'
    if n in (norm('CA00342'), norm('CA00105')): return 'Connect cable'
    return {'replace': 'Replace', 'install': 'Install', 'remove': 'Remove', 'jumper': 'Add wire', 'cut': 'Cut trace'}.get(action, action.title())


# ======================= core: mods -> steps =======================
WI_R1R2 = {'WI00062': 'STD', 'WI00262': 'K1-MOUNT', 'WI00496': 'K1-MOUNT', 'WI00413': 'K1-MOUNT',
           'WI00222': 'R2-ON-K3', 'WI00258': 'R2-ON-K3', 'WI00261': 'R2-ON-K5', 'WI00424': 'R2-ON-K5',
           'WI00383': 'R1-ONLY', 'WI00452': 'RH-R195'}
CONNECT_PNS = {norm(p) for p in ['CA00342', 'CA00105', '7800051', '7800132', '7800018', '780319', '7800230']}
SKIP_INFER = {'LABEL', 'NO-BATTERY', 'R1R2'}


def cat_pnlines(mv):
    return [l for l in mv.get('lines', []) if l.get('pn') and norm(l['pn']) not in CONSUMABLE]


def infer_mods(delta, base_pn, wis):
    """Pick mod values whose every (non-consumable) PN is on the BOM at an overlapping ref des."""
    found = {}
    for m in cat['mods']:
        mid = m['mod_id']
        if mid in SKIP_INFER:
            continue
        cands = []
        for v in m['values']:
            pls = cat_pnlines(v)
            if not pls:
                continue
            ok = True; ov = 0
            for cl in pls:
                cr = set(refs_of(cl.get('refdes')))
                hit = None
                for d in delta:
                    if norm(d['pn']) != norm(cl['pn']):
                        continue
                    br = set(refs_of(d['refdes'])) if not is_seewi(d['refdes']) else set()
                    if not cr or not br or (cr & br):
                        hit = d; ov += len(cr & br); break
                if hit is None:
                    ok = False; break
            has_refs = any(refs_of(cl.get('refdes')) for cl in pls)
            if ok and (ov > 0 or not has_refs):
                cands.append((len(pls), ov, v['value']))
        if not cands:
            continue
        cands.sort(reverse=True)
        top = [c for c in cands if c[:2] == cands[0][:2]]
        if len(top) == 1:
            found[mid] = top[0][2]
        else:
            vals = [c[2] for c in top]
            if mid == 'FANS':
                q = sum(float(d['qty'] or 0) for d in delta if norm(d['pn']) == norm('6100003'))
                found[mid] = 'HS1+HS2' if q >= 2 else 'HS1'
            elif mid == 'WRPFC-SYNC':
                found[mid] = '2'
            else:
                found[mid + '?'] = '/'.join(vals)
    # R1R2 only from the WI that builds it
    if any(norm(d['pn']) in (norm('4400032'), norm('4400022')) and (is_seewi(d['refdes']) or set(refs_of(d['refdes'])) & {'R1', 'R2', 'R195'}) for d in delta):
        hint = [WI_R1R2[w.split()[0]] for w in wis if w.split()[0] in WI_R1R2]
        conv = [w for w in wis if w.split()[0] in WI_R1R2 and w.split()[0] != 'WI00062']
        if conv:
            found['R1R2'] = WI_R1R2[conv[0].split()[0]]
        elif hint:
            found['R1R2'] = hint[0]
    if 'SHUNTS' not in found and any(norm(d['pn']) == norm('J-82811') for d in delta):
        found['SHUNTS'] = 'STD'
    return found


def category(desc):
    d = desc.upper()
    if d.startswith('RES'): return 'Resistors'
    if d.startswith('CAP'): return 'Capacitors'
    if d.startswith(('IC', 'DIODE', 'MOSFET', 'TRANSISTOR', 'IGBT', 'THERMISTOR')): return 'Semiconductors & sensors'
    if d.startswith(('INDUCTOR', 'TRANSFORMER')): return 'Magnetics'
    if d.startswith(('HEATSINK', 'INSULATOR', 'SCREW', 'WASHER', 'NUT', 'CHEMICAL', 'FAN')): return 'Heatsinks, fans & hardware'
    if d.startswith(('RELAY', 'FUSE')): return 'Relays & fuses'
    if d.startswith(('WIRE', 'TUBING', 'TERM', 'CONN', 'CABLE')): return 'Wires, tubing & connectors'
    return 'Other'


skus_out = []
full_builds = []
validation = []
for sku in sorted(oracle):
    if sku in ('PC00780-05', 'PC00780-05-2000'):
        continue
    b, base, delta, base_parts = parse_bom(sku)
    if base is None:
        full_builds.append(dict(sku=sku, desc=b['desc'], rev=b['rev'],
                                wis=[l['pn'] for l in b['lines'] if l['level'] == 1 and l['pn'].startswith('WI')]))
        continue
    wi_list = [l['pn'] + (' rev ' + l['rev'] if l.get('rev') else '') for l in b['lines'] if l['level'] == 1 and l['pn'].startswith('WI')]
    for d in delta:
        d['_left_refs'] = refs_of(d['refdes']) if not is_seewi(d['refdes']) else []
        d['_used'] = False

    inferred = infer_mods(delta, base['pn'], wi_list)
    mrow = matrix.get(sku)
    if mrow:
        mods = {c: str(mrow.get(c)).replace(' *', '').strip() for c in MOD_COLS if mrow.get(c)}
        mod_source = 'Mod matrix (PC00780_Mod_Structure.xlsx), checked against Oracle BOM'
        a = {k: v for k, v in inferred.items() if not k.endswith('?')}
        diff = {k: (mods.get(k), a.get(k)) for k in set(mods) | set(a) if k != 'LABEL' and mods.get(k) != a.get(k)}
        validation.append((sku, diff))
    else:
        mods = {k: v for k, v in inferred.items() if not k.endswith('?')}
        mod_source = 'Inferred from the Oracle BOM (this SKU is not in the mod matrix yet)'
    unsure = {k[:-1]: v for k, v in inferred.items() if k.endswith('?')}

    def find_delta(pn):
        n = norm(pn)
        cand = [d for d in delta if norm(d['pn']) == n]
        for d in cand:
            if not d['_used'] or d['_left_refs']:
                return d
        return cand[0] if cand else None

    def build_lines(mod_id, value, post_ict):
        mv = next((v for v in catmods[mod_id]['values'] if v['value'] == value), None)
        lines = []; flags = []
        if not mv:
            return lines, flags
        for cl in mv.get('lines', []):
            note = cl.get('note') or ''
            is_post = 'after return to ICT' in note or (mod_id == 'MASTER-SLAVE' and value == 'SLAVE' and cl.get('refdes') == 'J14')
            if is_post != post_ict:
                continue
            pn = cl.get('pn')
            if pn and norm(pn) in CONSUMABLE:
                continue
            line = dict(action=cl['action'], refdes=cl.get('refdes') or '', pn=pn, qty=fmt_qty(cl.get('qty')), uom=cl.get('uom') or '',
                        desc='', status='no_part', note='')
            if pn:
                d = find_delta(pn)
                if d is None:
                    line['status'] = 'not_on_bom'
                elif d['_used'] and not d['_left_refs']:
                    continue          # already supplied by an earlier line of this BOM
                else:
                    line['desc'] = d['desc']; line['uom'] = d['uom']; line['status'] = 'bom'; line['bom_refdes'] = d['refdes']
                    want = refs_of(cl.get('refdes'))
                    connect = norm(pn) in CONNECT_PNS or ' TO ' in d['refdes'].upper()
                    if connect or not d['_left_refs']:
                        line['qty'] = fmt_qty(d['qty'])
                        if d['refdes'] and not is_seewi(d['refdes']):
                            line['refdes'] = d['refdes']
                        if want and d['_left_refs'] and not (set(want) & set(d['_left_refs'])):
                            flags.append(f"{pn}: BOM ref des '{d['refdes']}' does not match the WI / catalog location '{cl.get('refdes')}'. Confirm with Engineering.")
                        d['_left_refs'] = []
                    else:
                        take = [r for r in want if r in d['_left_refs']]
                        if not take:
                            take = list(d['_left_refs'])
                            if want:
                                flags.append(f"{pn}: BOM ref des '{d['refdes']}' does not match the WI / catalog location '{cl.get('refdes')}'. Confirm with Engineering.")
                        for r in take:
                            d['_left_refs'].remove(r)
                        line['refdes'] = ', '.join(take)
                        line['qty'] = fmt_qty(len(take)) if d['uom'] == 'EA' else fmt_qty(d['qty'])
                    d['_used'] = True
            rr = refs_of(line['refdes'])
            was = [f"{r}: {base_parts[r][1]} ({base_parts[r][0]})" for r in rr if r in base_parts]
            if line['action'] == 'replace' and rr and not any(r in base_parts for r in rr):
                line['action'] = 'install'
            line['was'] = was
            line['verb'] = verb(line['action'], pn)
            line['hl'] = [r for r in rr if r in IPC_REFS]
            lines.append(line)
        return lines, flags

    built = {}

    def make_mod_step(mod_id, value, post_ict=False, title_suffix=''):
        lines, flags = build_lines(mod_id, value, post_ict)
        if not lines:
            return None
        how = list(HOWTO.get((mod_id, value), []))
        if post_ict:
            how = [h for h in how if 'ICT' in h] or []
        elif mod_id in ('MASTER-SLAVE', 'L2-REMOVED'):
            pass
        if not how and not post_ict:
            verbs = {l['verb'] for l in lines if l['status'] != 'not_on_bom'}
            if 'Replace' in verbs:
                how.append('At each location below, remove the part that is on the board now and solder in the new part.')
            if 'Install' in verbs:
                how.append('Fit the new part at each empty location below.')
            if 'Remove' in verbs:
                how.append('Remove the parts marked Remove. Do not fit anything in their place.')
            how.append("Check the new part number and value against the table before soldering.")
        if any(t in (l.get('bom_refdes') or l['refdes']) for l in lines for t in ('R_C187', 'C_R187')):
            flags.append("BOM ref des R_C187 / C_R187 are not on the rev B / rev D board data. The view points at C187 / R187. Confirm the footprint names with Engineering.")
        for k, t in TBD.items():
            if k[0] == mod_id: flags.append(t)
        mv = next((v for v in catmods[mod_id]['values'] if v['value'] == value), {})
        st = str(mv.get('status') or catmods[mod_id].get('status') or '')
        if st.startswith(('new', 'mods_tab')):
            flags.append(f"Catalog status '{st}': no WI step behind this change yet; built from the BOM / Mods tab.")
        for l in lines:
            if l['status'] == 'not_on_bom':
                flags.append(f"{l['pn']} at {l['refdes']} is in the mod catalog but NOT on this Oracle BOM. Skip unless Engineering confirms.")
        vt = VALUE_TEXT.get((mod_id, value), value)
        title = MOD_TITLES.get(mod_id, mod_id) + (f': {vt}' if vt and vt not in ('YES', 'STD') else '') + title_suffix
        hl = []
        for l in lines:
            if l['status'] != 'not_on_bom':
                for r in l['hl']:
                    if r not in hl: hl.append(r)
        return dict(kind='mod', mod=mod_id, value=value, title=title, why=catmods[mod_id]['function'],
                    how=how, lines=lines, flags=flags, hl=hl, post_ict=post_ict)

    sel240 = mods.get('OUTPUT') == 'SEL-240'
    # consume in a fixed order so shared PNs land in the right step
    for m in ORDER_PRE:
        if m in mods:
            built[m] = make_mod_step(m, mods[m])
    if sel240:
        built['OUTPUT'] = make_mod_step('OUTPUT', 'SEL-240', title_suffix=' (120/240 V circuit)')
    post_steps = []
    for m in ['MASTER-SLAVE', 'L2-REMOVED']:
        if m in mods:
            s_ = make_mod_step(m, mods[m], post_ict=True, title_suffix=' - after ICT')
            if s_: post_steps.append(s_)
    if 'SHUNTS' in mods:
        built['SHUNTS'] = make_mod_step('SHUNTS', mods['SHUNTS'])
    if 'OUTPUT' in mods and not sel240:
        built['OUTPUT'] = make_mod_step('OUTPUT', mods['OUTPUT'])

    steps = []
    steps.append(dict(kind='start', title='Get the base board', why='Every conversion starts from one base PCBA.',
                      how=[f"Pull base board {base['pn']} rev {base['rev']}: {base['desc']}.",
                           "Check the PN label on the board matches. Wear ESD protection.",
                           f"Controlled WIs on this BOM: {', '.join(wi_list) or 'none'}."],
                      lines=[], flags=([f"Mods for this SKU were inferred from its BOM (not yet in the mod matrix). Unclear: {', '.join(f'{k} ({v})' for k, v in unsure.items())}." if unsure else
                                        "Mods for this SKU were inferred from its BOM (not yet in the mod matrix)."] if not mrow else []),
                      hl=[]))
    for m in ORDER_PRE:
        if built.get(m): steps.append(built[m])
    if sel240 and built.get('OUTPUT'): steps.append(built['OUTPUT'])

    # leftovers grouped by category
    groups = collections.OrderedDict()
    for d in delta:
        n = norm(d['pn'])
        if n in CONSUMABLE or n in LABEL_PNS:
            continue
        if d['_used'] and not d['_left_refs']:
            continue
        if d['_used']:
            rd = ', '.join(d['_left_refs']); q = len(d['_left_refs']) if d['uom'] == 'EA' else 'shared'
        else:
            rd = d['refdes']; q = d['qty']
        rr = refs_of(rd) if not is_seewi(rd) else []
        was = [f"{r}: {base_parts[r][1]} ({base_parts[r][0]})" for r in rr if r in base_parts]
        same = was and all(base_parts[r][0] == d['pn'] for r in rr if r in base_parts)
        cat_ = category(d['desc'])
        act = 'replace' if was and not same and cat_ != 'Wires, tubing & connectors' else 'install'
        note = d['refdes'] if is_seewi(d['refdes']) else ''
        if q == 'shared':
            note = 'Same BOM line as an earlier step: ' + d['refdes']
        if norm(d['pn']) in (norm('4400032'), norm('7800013'), norm('79-00002')) and is_seewi(d['refdes']):
            note = (note + ' - R1/R2 build: follow ' + (d['refdes'].split()[-1] if 'WI' in d['refdes'].upper() else 'the WI')).strip(' -')
        cat_ = category(d['desc'])
        groups.setdefault(cat_, []).append(dict(action=act, verb=verb(act, d['pn']), refdes=('' if is_seewi(rd) else rd), pn=d['pn'], qty=fmt_qty(q), uom=d['uom'],
                                                desc=d['desc'], status='bom', note=note, was=was, hl=[r for r in rr if r in IPC_REFS], bom_refdes=d['refdes']))
        d['_used'] = True; d['_left_refs'] = []
    for cat_, lines in groups.items():
        steps.append(dict(kind='other', mod=None, title=f'BOM changes: {cat_.lower()}',
                          why='BOM lines that no catalog mod explains. Fit each one at the listed ref des.',
                          how=['Replace = remove the base part at that location first, then fit the new part.',
                               'Install = location is empty on the base board.',
                               'If a location is unclear, check the WI on this BOM.'],
                          lines=lines, flags=['Not covered by a mod in the catalog. Engineering may want to add a mod for these.'],
                          hl=sorted({r for l in lines for r in l['hl']})))

    # secure & seal
    cons = [d for d in delta if norm(d['pn']) in CONSUMABLE]
    seal_where = [SEAL[(m, v)] for m, v in mods.items() if (m, v) in SEAL]
    if sku == 'PC00780-4057':
        seal_where.append("Re-seat L2 further right with fresh RTV and two new 9200015 cable ties. (WI00475 step 13)")
    for d in cons:
        if not is_seewi(d['refdes']) and d['refdes']:
            seal_where.append(f"{d['desc'].split(',')[0].title()} ({d['pn']}): {d['refdes']} (per BOM).")
    if cons or seal_where:
        hl = []
        for m, v in mods.items():
            if (m, v) in SEAL and built.get(m):
                for r in built[m]['hl']:
                    if r not in hl: hl.append(r)
        extra = {'STD': ['K3', 'K5'], 'K1-MOUNT': ['K1', 'K5'], 'R2-ON-K5': ['K5'], 'R1-ONLY': ['K3'], 'R2-ON-K3': ['K3']}.get(mods.get('R1R2'), [])
        for d in cons:
            if not is_seewi(d['refdes']):
                extra += refs_of(d['refdes'])
        for r in extra:
            if r in IPC_REFS and r not in hl: hl.append(r)
        lines = [dict(action='install', verb='Use', refdes=('' if is_seewi(d['refdes']) else d['refdes']), pn=d['pn'], qty=fmt_qty(d['qty']), uom=d['uom'],
                      desc=d['desc'], status='bom', note=(d['refdes'] if is_seewi(d['refdes']) else ''), was=[], hl=[]) for d in cons]
        for d in cons: d['_used'] = True
        flags = ["No WI defines RTV bead size or cure time. Engineering to set a shop standard (for example: do not handle or send to ICT until tack-free)."]
        inactive = sorted({d['pn'] for d in cons if 'inactive' in d['desc'].lower()})
        if inactive:
            flags.append(f"{', '.join(inactive)} is flagged Inactive in ERP. Check stock / alternate before starting.")
        if not seal_where:
            seal_where = ['Apply as called out in the WI on this BOM.']
        steps.append(dict(kind='seal', mod=None, title='Secure & seal: RTV, Kapton, Loctite, ties',
                          why='The WIs list these materials but do not say clearly where each one goes. This step puts them in one place.',
                          how=seal_where, lines=lines, flags=flags, hl=hl))

    if post_steps:
        steps.append(dict(kind='ict', title='Send to ICT', why='The WIs for this board finish some changes only after in-circuit test.',
                          how=['Send the board to ICT now.', 'Continue only after the board passes and comes back.'],
                          lines=[], flags=[], hl=[]))
        steps.extend(post_steps)
    if built.get('SHUNTS'): steps.append(built['SHUNTS'])
    if built.get('OUTPUT') and not sel240: steps.append(built['OUTPUT'])

    labs = [d for d in delta if norm(d['pn']) in LABEL_PNS]
    if labs:
        names = {norm('LA00016'): 'part-number label', norm('LA00294'): 'serial-number label'}
        how = []
        for d in labs:
            nm = names.get(norm(d['pn']), 'label')
            how.append(f"Print the {nm} ({d['pn']}) for {sku}" + (" with the next serial number and apply it." if 'serial' in nm else " and apply it."))
        lines = [dict(action='install', verb='Apply', refdes='', pn=d['pn'], qty=fmt_qty(d['qty']), uom=d['uom'], desc=d['desc'], status='bom', note='', was=[], hl=[]) for d in labs]
        steps.append(dict(kind='label', mod='LABEL', title='Labels', why='The board must now read as the final SKU, not the base.',
                          how=how, lines=lines,
                          flags=["No WI or drawing shows where the label goes. The base board already carries LA00016 + LA00294. Engineering to confirm: cover the base PN label, or place it next to it.",
                                 "Label policy differs between SKUs (PN only / PN + serial / none). See issue I-40."], hl=[]))
    else:
        steps.append(dict(kind='label', mod='LABEL', title='Labels', why='No label line on this BOM.',
                          how=['This BOM has no label line. Ask Engineering before the board moves on: it still carries the base PN label.'],
                          lines=[], flags=['No LA00016 / LA00294 on this BOM (issue I-40).'], hl=[]))
    changed = []
    for s_ in steps:
        for r in s_['hl']:
            if r not in changed: changed.append(r)
    steps.append(dict(kind='final', title='Final inspection', why='Check every changed location before the board moves on.',
                      how=['Check each highlighted location: right part, right value, no solder bridges, no lifted pads.',
                           'Check flying leads are heat-shrunk and secured, and RTV is where the Secure & seal step says.',
                           'Check shunts and output cables are fully seated.',
                           f'Board is now {sku} rev {b["rev"]}. Send it on per the routing.'],
                      lines=[], flags=[], hl=changed))
    for i, s_ in enumerate(steps):
        s_['n'] = i + 1
        s_.setdefault('mod', None)

    leftover = [d['pn'] for d in delta if not d['_used'] and norm(d['pn']) not in LABEL_PNS]
    short = sku.replace('PC00780-', '')
    my_issues = [dict(id=x['id'], sev=x['sev'], cat=x['cat'], finding=x['finding'], rec=x['rec'])
                 for x in issues if x['source'] == 'curated' and (sku in x['variants'] or re.search(r'\b' + re.escape(short) + r'\b', x['variants']))]
    skus_out.append(dict(sku=sku, desc=b['desc'], rev=b['rev'], base=base['pn'], base_rev=base['rev'], base_desc=base['desc'],
                         wis=wi_list, usage=summary.get(sku, {}).get('usage'), mods=mods, mod_source=mod_source, in_matrix=bool(mrow),
                         steps=steps, issues=my_issues, source=b['file'], leftover=leftover))

print('VALIDATION (matrix vs BOM inference):')
for sku, diff in validation:
    if diff: print('  ', sku, diff)

# --------- usage for every SKU, and SKUs without a BOM in the folder ---------
usage = {}
allrows = []
for r in wbu['PC00780 Usage'].iter_rows(min_row=2, values_only=True):
    if r[0] and str(r[0]).startswith('PC00780'):
        usage[r[0]] = r[4]; allrows.append(r)
for s in skus_out:
    if s['usage'] is None:
        s['usage'] = usage.get(s['sku'])
have = {s['sku'] for s in skus_out} | {f['sku'] for f in full_builds} | {'PC00780-05', 'PC00780-05-2000'}
missing = []
for r in allrows:
    if r[0] not in have:
        missing.append(dict(sku=r[0], desc=r[1], usage=r[4], wis=r[7]))
missing.sort(key=lambda x: -(x['usage'] or 0))
bases = [dict(sku=s, desc=oracle[s]['desc'], rev=oracle[s]['rev']) for s in ['PC00780-05', 'PC00780-05-2000']] + \
        [dict(sku=f['sku'], desc=f['desc'], rev=f['rev'], full=True, wis=f['wis']) for f in full_builds]
json.dump(dict(built='2026-12-02', skus=skus_out, bases=bases, missing=missing), open(OUT, 'w'), indent=1)
print('skus', len(skus_out), 'full builds', [f['sku'] for f in full_builds], 'missing', len(missing))
for s in skus_out:
    nl = sum(len(st['lines']) for st in s['steps'])
    nb = sum(1 for st in s['steps'] for l in st['lines'] if l['status'] == 'not_on_bom')
    oth = sum(len(st['lines']) for st in s['steps'] if st['kind'] == 'other')
    print(s['sku'], s['base'], 'M' if s['in_matrix'] else 'I', 'steps', len(s['steps']), 'lines', nl, 'not_on_bom', nb, 'other', oth, 'left', s['leftover'], '| mods', s['mods'] if not s['in_matrix'] else '')
