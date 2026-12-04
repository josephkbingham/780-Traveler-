import json, sys
t=open('app/template.html').read()
three=open('vendor/three.min.js').read()
orbit=open('vendor/OrbitControls.js').read()
def js(o): return json.dumps(o,separators=(',',':')).replace('</','<\\/')
for name,src in [('three',three),('orbit',orbit)]:
    assert '</script' not in src.lower(), name
data=json.load(open('work/steps.json')); meta=json.load(open('work/board_meta.json')); masks=json.load(open('work/masks.json'))
t=t.replace('/*THREE*/',three).replace('/*ORBIT*/',orbit).replace('/*DATA*/',js(data)).replace('/*META*/',js(meta)).replace('/*MASKS*/',js(masks)).replace('/*BOARD*/',open('work/board.b64').read()).replace('/*BOARD2D*/',open('work/board2d.b64').read()).replace('/*BOXES2D*/',open('work/boxes2d.json').read()).replace('/*PARTS2D*/',open('work/parts2d.json').read())
open(sys.argv[1],'w').write(t)
import os; print(os.path.getsize(sys.argv[1])/1e6,'MB')
