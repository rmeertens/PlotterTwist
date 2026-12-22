import sys
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.TDF import TDF_LabelSequence, TDF_Label
from OCP.TDataStd import TDataStd_Name
from OCP.TCollection import TCollection_ExtendedString
from OCP.TopLoc import TopLoc_Location
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepTools import BRepTools
import OCP
doc = TDocStd_Document(TCollection_ExtendedString("doc"))
r = STEPCAFControl_Reader(); r.SetNameMode(True)
r.ReadFile(sys.argv[1]); r.Transfer(doc)
st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
def name(l):
    a = TDataStd_Name()
    return a.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(), a) else "?"
def walk(l, loc, depth):
    comps = TDF_LabelSequence()
    if st.IsAssembly_s(l):
        st.GetComponents_s(l, comps)
        for i in range(1, comps.Length()+1):
            c = comps.Value(i)
            ref = TDF_Label(); st.GetReferredShape_s(c, ref)
            nl = loc.Multiplied(st.GetLocation_s(c))
            walk(ref, nl, depth+1) if st.IsAssembly_s(ref) else report(c, ref, nl)
def report(c, ref, loc):
    nm = name(c) + " / " + name(ref)
    s = st.GetShape_s(ref).Moved(loc)
    b = Bnd_Box(); BRepBndLib.Add_s(s, b)
    x0,y0,z0,x1,y1,z1 = b.Get()
    print(nm, [round(v,1) for v in (x0,y0,z0,x1,y1,z1)])
    if any(k in nm for k in ("Tool cartridge", "Brush dock", "Ender 5 carriage")):
        BRepTools.Write_s(s, ("cart" if "Tool" in nm else "dock" if "dock" in nm else "carriage") + ".brep")
roots = TDF_LabelSequence(); st.GetFreeShapes(roots)
for i in range(1, roots.Length()+1):
    walk(roots.Value(i), TopLoc_Location(), 0)
