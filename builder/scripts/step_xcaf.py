import sys, numpy as np, time, re, json
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool, XCAFDoc_ColorType
from OCP.OCP.collections import Sequence_TDF_Label as Seq
from OCP.TDataStd import TDataStd_Name
from OCP.Quantity import Quantity_Color
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.BRep import BRep_Tool
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS
t=time.time()
doc=TDocStd_Document(TCollection_ExtendedString("d"))
r=STEPCAFControl_Reader(); r.SetColorMode(True); r.SetNameMode(True)
r.ReadFile(sys.argv[1]); r.Transfer(doc)
st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); ct=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
print('read',round(time.time()-t,1))
def name(l):
    a=TDataStd_Name()
    if l.FindAttribute(TDataStd_Name.GetID_s(),a): return a.Get().ToExtString()
    return ''
roots=Seq(); st.GetFreeShapes(roots)
root=roots.Value(1); print('root',name(root), st.IsAssembly_s(root))
comps=Seq(); st.GetComponents_s(root,comps,False)
print('top comps',comps.Length())
c=Quantity_Color()
def col_of(lbl, shape):
    for typ in (XCAFDoc_ColorType.XCAFDoc_ColorSurf, XCAFDoc_ColorType.XCAFDoc_ColorGen):
        if ct.GetColor(shape,typ,c): return (c.Red(),c.Green(),c.Blue())
    return None
V=[];F=[];C=[];P=[];off=0; names=[]
for i in range(1,comps.Length()+1):
    cl=comps.Value(i)
    ref=TDocStd_Document  # placeholder
    from OCP.TDF import TDF_Label
    rl=TDF_Label(); st.GetReferredShape_s(cl,rl)
    nm=name(rl) or name(cl)
    shape=st.GetShape_s(cl)   # located
    BRepMesh_IncrementalMesh(shape, 0.12, False, 0.5, True)
    pcol=col_of(rl, st.GetShape_s(rl)) or col_of(cl, shape)
    if pcol is None:
        from OCP.TopAbs import TopAbs_SOLID
        se=TopExp_Explorer(st.GetShape_s(rl),TopAbs_SOLID)
        while se.More() and pcol is None:
            pcol=col_of(None, se.Current()); se.Next()
    fe=TopExp_Explorer(shape,TopAbs_FACE); n0=len(F)
    while fe.More():
        f=TopoDS.Face_s(fe.Current()) if hasattr(TopoDS,'Face_s') else TopoDS.Face(fe.Current())
        loc=TopLoc_Location(); tri=BRep_Tool.Triangulation_s(f,loc)
        if tri is not None:
            fc=None
            for typ in (XCAFDoc_ColorType.XCAFDoc_ColorSurf, XCAFDoc_ColorType.XCAFDoc_ColorGen):
                if ct.GetColor(f,typ,c): fc=(c.Red(),c.Green(),c.Blue()); break
            col=fc or pcol or (-1,-1,-1)
            tr=loc.Transformation(); n=tri.NbNodes()
            pts=np.array([[p.X(),p.Y(),p.Z()] for p in (tri.Node(k).Transformed(tr) for k in range(1,n+1))])
            tris=np.array([[tri.Triangle(k).Value(1),tri.Triangle(k).Value(2),tri.Triangle(k).Value(3)] for k in range(1,tri.NbTriangles()+1)])-1
            if f.Orientation()==1: tris=tris[:,[0,2,1]]
            V.append(pts);F.append(tris+off);C.append(np.tile(col,(len(tris),1)));P.append(np.full(len(tris),i-1));off+=n
        fe.Next()
    names.append(nm)
V=np.vstack(V);F=np.vstack(F);C=np.vstack(C);P=np.concatenate(P)
print('tris',len(F),'verts',len(V),'time',round(time.time()-t,1))
print('bbox',V.min(0).round(2),V.max(0).round(2))
np.savez_compressed(sys.argv[2],V=V,F=F,C=C,P=P)
json.dump(names,open(sys.argv[3],'w'))
print(names[:12], names[-5:])
