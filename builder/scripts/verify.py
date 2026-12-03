import json, re, collections
d=json.load(open('work/steps.json')); o=json.load(open('work/oracle_all.json'))
def norm(p): return re.sub(r'[^0-9A-Z]','',str(p or '').upper()).lstrip('0')
bad=0
for s in d['skus']:
    lines=o[s['sku']]['lines']
    delta=[l for l in lines if l['level']==1 and not l['pn'].startswith(('WI','PC00780'))]
    bom=collections.defaultdict(float)
    for l in delta:
        try: bom[(norm(l['pn']),l['uom'])]+=float(l['qty'])
        except: pass
    got=collections.defaultdict(float)
    for st in s['steps']:
        for l in st['lines']:
            if l['status']=='bom' and l.get('pn'):
                try: got[(norm(l['pn']),l['uom'])]+=float(l['qty'])
                except: pass
    diffs={k:(bom.get(k),got.get(k)) for k in set(bom)|set(got) if abs(bom.get(k,0)-got.get(k,0))>1e-6}
    nob=[(st['n'],l['pn'],l['refdes']) for st in s['steps'] for l in st['lines'] if l['status']=='not_on_bom']
    if diffs or nob:
        bad+=1; print(s['sku'],'QTY DIFFS',diffs,'NOT_ON_BOM',nob)
print('SKUs checked',len(d['skus']),'with differences',bad)
# base check: each SKU base exists and equals Oracle level-1 PC00780 line
for s in d['skus']:
    b=[l['pn'] for l in o[s['sku']]['lines'] if l['level']==1 and l['pn'].startswith('PC00780')]
    assert b==[s['base']], (s['sku'],b,s['base'])
print('bases OK')
