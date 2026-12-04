"""Flat top / bottom renders of the per-part board model for the 2D view (needs Playwright + Chromium).
Run after pack3d_b.py; writes work/parts2d.json."""
import asyncio, base64, json, sys, os
from PIL import Image
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','work'); VEN=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','vendor')
from playwright.async_api import async_playwright
meta=open(os.path.join(W,'board_b_meta.json')).read(); b64=open(os.path.join(W,'board_b.b64')).read()
three=open(os.path.join(VEN,'three.min.js')).read()
XA,XB,YA,YB,S=-8,377,-8,199,0.1
page=f"""<html><body style='margin:0'><script>{three}</script><script>const M={meta},B="{b64}";
async function go(side){{const bin=Uint8Array.from(atob(B),c=>c.charCodeAt(0));
const buf=await new Response(new Blob([bin]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
const nv=M.nv,nf=M.nf,q=new Uint16Array(buf,0,nv*3),idx=new Uint32Array(buf.slice(nv*6,nv*6+nf*12)),pal=new Uint8Array(buf,nv*6+nf*12,nv);
const pos=new Float32Array(nv*3),col=new Float32Array(nv*3);
for(let i=0;i<nv;i++){{for(let k=0;k<3;k++)pos[3*i+k]=M.lo[k]+q[3*i+k]*M.sc[k];col.set(M.pal[pal[i]],3*i);}}
const keep=[];for(const [r,p] of Object.entries(M.parts)){{if(p[8]!==side)continue;for(let t=p[0];t<p[0]+p[1];t++)keep.push(idx[3*t],idx[3*t+1],idx[3*t+2]);}}
const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setAttribute('color',new THREE.BufferAttribute(col,3));g.setIndex(keep);
const w=Math.round(({XB}-({XA}))/{S}),h=Math.round(({YB}-({YA}))/{S});
const r=new THREE.WebGLRenderer({{antialias:true,alpha:true,preserveDrawingBuffer:true}});r.setSize(w,h);r.setClearColor(0,0);
const sc=new THREE.Scene();const zs=side==='T'?1:-1;
sc.add(new THREE.HemisphereLight(0xffffff,0x707070,0.7));const d=new THREE.DirectionalLight(0xffffff,0.6);d.position.set(-80,120,300*zs);sc.add(d);
sc.add(new THREE.Mesh(g,new THREE.MeshStandardMaterial({{vertexColors:true,roughness:0.65,metalness:0.05,flatShading:true,side:THREE.DoubleSide}})));
let cam;
if(side==='T'){{cam=new THREE.OrthographicCamera({XA},{XB},{YB},{YA},1,1000);cam.position.set(0,0,500);cam.up.set(0,1,0);cam.lookAt(0,0,0);}}
else{{cam=new THREE.OrthographicCamera(-({XB}),-({XA}),{YB},{YA},1,1000);cam.position.set(0,0,-500);cam.up.set(0,1,0);cam.lookAt(0,0,0);}}
r.render(sc,cam);return r.domElement.toDataURL('image/png');}}
</script></body></html>"""
open(os.path.join(W,'render_two.html'),'w').write(page)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
        pg=await b.new_page(); pg.on('pageerror',lambda e:print('ERR',e))
        await pg.goto('file://'+os.path.abspath(os.path.join(W,'render_two.html')))
        for side in 'TB':
            d=await pg.evaluate(f"go('{side}')",)
            open(os.path.join(W,f'side_{side}.png'),'wb').write(base64.b64decode(d.split(',')[1]))
        await b.close()
asyncio.run(main())
out={}
for sd in 'TB':
    Image.open(os.path.join(W,f'side_{sd}.png')).save(os.path.join(W,f'side_{sd}.webp'),'WEBP',quality=82,method=6)
    out[sd]='data:image/webp;base64,'+base64.b64encode(open(os.path.join(W,f'side_{sd}.webp'),'rb').read()).decode()
out.update(XA=XA,XB=XB,YA=YA,YB=YB)
json.dump(out,open(os.path.join(W,'parts2d.json'),'w')); print('parts2d.json written')
