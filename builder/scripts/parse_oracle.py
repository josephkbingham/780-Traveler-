"""Parse Oracle 'AMETEK_BOM_Reference_Designato' HTML .xls exports into the same shape as oracle_refdes_boms.json,
and merge with the existing JSON (existing JSON wins for SKUs it already has)."""
import sys, glob, json, re, os
import pandas as pd

existing = json.load(open(sys.argv[1]))
out = dict(existing)
added = []
for f in sorted(glob.glob(os.path.join(sys.argv[2], '*.xls'))):
    try:
        tabs = pd.read_html(f)
    except Exception as e:
        print('skip', f, e); continue
    head = tabs[0]
    meta = {str(r[1]).strip(): str(r[2]).strip() for _, r in head.iterrows()}
    sku = meta.get('Assembly')
    rev = re.sub(r'[^\w]', '', meta.get('Revision', ''))
    t = tabs[1]
    t.columns = [str(c) for c in t.iloc[0]]
    t = t[1:]
    lines = []
    for _, r in t.iterrows():
        def g(k):
            v = r.get(k)
            return '' if pd.isna(v) else str(v).strip()
        rd = g('Ref Designator')
        rd = re.sub(r'(^|\s)\d{2}\s', ' ', ' ' + rd).strip().strip(',').strip()
        rd = re.sub(r'\s+', ' ', rd)
        refs = [x.strip() for x in rd.split(',') if re.match(r'^[A-Z]{1,3}_?[A-Z]*\d+[A-Z]?$', x.strip())]
        try:
            lvl = int(float(g('Level')))
        except Exception:
            continue
        lines.append(dict(level=lvl, pn=g('Component'), desc=g('Description'), uom=g('UOM'), qty=g('Qty'), item=g('Item Num'),
                          rev=re.sub(r'[^\w]', '', g('Rev')), eff=g('Effectivity Date'), dis=g('Disable Date'), refdes=rd,
                          mfr=g('Manufacturer'), mpn=g('Mfg Part Num'), refs=refs, refmismatch=False))
    if sku and sku not in out:
        out[sku] = dict(file='New folder/' + os.path.basename(f), desc=meta.get('Description', ''), rev=rev, lines=lines)
        added.append(sku)
json.dump(out, open(sys.argv[3], 'w'))
print('added', len(added), sorted(added))
print('total', len(out))
