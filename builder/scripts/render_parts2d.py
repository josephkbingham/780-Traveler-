"""One-time asset: flat top view of the part bodies from PC00780.stp, for the 2D view.
Needs Playwright + Chrome. Renders work/board.b64 straight down (ortho, board surface hidden),
rotates it into Gerber orientation and writes work/parts2d.json. Only rerun if the STEP model changes."""
import asyncio, base64, json, os
from PIL import Image
from playwright.async_api import async_playwright
here = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(here, '..', 'work')
meta = open(os.path.join(W, 'board_meta.json')).read(); b64 = open(os.path.join(W, 'board.b64')).read()
three = open(os.path.join(here, '..', 'vendor', 'three.min.js')).read()
XA, XB, YA, YB, S = -8, 202, -8, 378, 0.1
DX, DY = 0.85, -0.8           # STEP -> Gerber: x = 370.205 + DY - Y, y = X - DX
page = f"""<html><body style='margin:0'><script>{three}</script><script>const M={meta},B="{b64}";
(async()=>{{const bin=Uint8Array.from(atob(B),c=>c.charCodeAt(0));
const buf=await new Response(new Blob([bin]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
const nv=M.nv,nf=M.nf,q=new Uint16Array(buf,0,nv*3),idx=new Uint32Array(buf.slice(nv*6,nv*6+nf*12)),pal=new Uint8Array(buf,nv*6+nf*12,nv);
const pos=new Float32Array(nv*3),col=new Float32Array(nv*3);
for(let i=0;i<nv;i++){{for(let k=0;k<3;k++)pos[3*i+k]=M.lo[k]+q[3*i+k]*M.sc[k];const c=M.pal[pal[i]];col.set(c,3*i);}}
const keep=[];for(let t=0;t<nf;t++){{const a=idx[3*t],b=idx[3*t+1],c=idx[3*t+2];if((pos[3*a+2]+pos[3*b+2]+pos[3*c+2])/3>1.72)keep.push(a,b,c);}}
const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setAttribute('color',new THREE.BufferAttribute(col,3));g.setIndex(keep);g.computeVertexNormals();
const w=Math.round(({XB}-({XA}))/{S}),h=Math.round(({YB}-({YA}))/{S});
const r=new THREE.WebGLRenderer({{antialias:true,alpha:true,preserveDrawingBuffer:true}});r.setSize(w,h);r.setClearColor(0,0);
const sc=new THREE.Scene();sc.add(new THREE.HemisphereLight(0xffffff,0x606060,0.62));const d=new THREE.DirectionalLight(0xffffff,0.55);d.position.set(-80,120,300);sc.add(d);
sc.add(new THREE.Mesh(g,new THREE.MeshStandardMaterial({{vertexColors:true,roughness:0.7,metalness:0.05,side:THREE.DoubleSide}})));
const cam=new THREE.OrthographicCamera({XA},{XB},{YB},{YA},1,1000);cam.position.set(0,0,500);cam.lookAt(0,0,0);r.render(sc,cam);
window.PNG=r.domElement.toDataURL('image/png');}})();</script></body></html>"""
tmp = os.path.join(W, 'render_top.html'); open(tmp, 'w').write(page)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = await b.new_page(); await pg.goto('file://' + os.path.abspath(tmp))
        await pg.wait_for_function('window.PNG', timeout=300000)
        open(os.path.join(W, 'parts_top.png'), 'wb').write(base64.b64decode((await pg.evaluate('window.PNG')).split(',')[1]))
        await b.close()
asyncio.run(main())
im = Image.open(os.path.join(W, 'parts_top.png')).rotate(90, expand=True)
im.save(os.path.join(W, 'parts.webp'), 'WEBP', quality=82, method=6)
src = 'data:image/webp;base64,' + base64.b64encode(open(os.path.join(W, 'parts.webp'), 'rb').read()).decode()
json.dump(dict(src=src, x0=370.205 + DY - YB, x1=370.205 + DY - YA, y0=XA - DX, y1=XB - DX), open(os.path.join(W, 'parts2d.json'), 'w'))
print('parts2d.json written')
