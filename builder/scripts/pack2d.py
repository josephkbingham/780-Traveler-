import json, gzip, base64, sys
L=json.load(open(sys.argv[1])); ipc=json.load(open(sys.argv[2]))
boxes={}
for k,v in ipc.items():
    xs=[p[1]*0.0254 for p in v['pins']]; ys=[p[2]*0.0254 for p in v['pins']]
    m=1.2 if len(xs)>1 else 1.4
    boxes[k]=[round(min(xs)-m,2),round(min(ys)-m,2),round(max(xs)+m,2),round(max(ys)+m,2)]
raw=json.dumps(L,separators=(',',':')).encode()
gz=gzip.compress(raw,9)
open(sys.argv[3],'w').write(base64.b64encode(gz).decode())
json.dump(boxes,open(sys.argv[4],'w'),separators=(',',':'))
print('2d raw',len(raw)/1e6,'gz',len(gz)/1e6)
