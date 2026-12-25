"""Panel changes to the measured DC023 cut, in centimetres."""
import numpy as np
from math import sin,pi
from front import chest
from tailor import Part,skin,matrices,quantize


def folds(layer,name,p):
    x,y,z=p.T
    if layer=="Shirt" and name.startswith(("Linen","Shirt placket","Shirt stud")):
        # Keep the covered rear edge tucked under the lapel. Break up the rigid bib
        # through two vertical folds and a smaller transverse fold over the vest.
        y-=.27*np.exp(-((abs(x)-2.2)/1.45)**2)*np.sin((z-131.)/42*pi)
        y-=.19*np.sin(.39*(z-131.)+.23*x)*np.exp(-((z-143.)/8.5)**2)
        z+=.31*np.sin(x*.52)*np.clip((z-153)/13,0,1)
    if layer=="Greatcoat" and name.startswith(("Greatcoat sleeve","Sleeve seam")):
        # The first cuff rows share the existing shoulder join. Put the shaping
        # into the elbow and forearm instead of pulling against the cap.
        fold=np.exp(-((z-124.)/8.)**2)*np.clip((abs(x)-19)/10,0,1)
        y+=.38*fold*np.sin(.94*z+.41*x)
    if layer=="Trousers":
        hem=np.clip((46.-z)/29.,0,1)
        z+=2.4*hem
        y+=.54*np.sin(.62*z+abs(x)*.53)*np.exp(-((z-24.)/11.)**2)
    if layer=="Boots":
        rear=np.clip((y+1.)/8.,0,1)
        # Keep the sole perimeter. Reduce the upper toe box and move the shaped
        # waist in towards the arch while leaving the laces above the vamp.
        if name.startswith(("Boot upper","Side seam","Lace")):
            z-=.57*(1.-rear)*np.exp(-((z-5.3)/3.2)**2)
    return p


def neckwear(shop):
    # A matte narrow four-in-hand and dimple tucked under the vest points.
    for side in (-1,1):
        collar=[]
        for z,w in ((162.,2.55),(165.6,3.8),(168.2,5.3)):
            collar.append([(side*x,chest(x,z)-.48-.13*sin(t*pi),z-.55*(1.-t))
                           for t in np.linspace(0,1,12) for x in [1.32+w*t]])
        shop.sheet("Turned linen collar","Linen",collar,1.5)
    knot=[]
    for z,w,b in ((160.8,.89,.82),(162.1,1.43,1.27),(164.3,1.72,.92),(165.4,1.25,.47)):
        knot.append([(t*w,chest(t*w,z)-.58-b*(1.-.39*t*t),z)
                     for t in np.linspace(-1,1,15)])
    shop.sheet("Neckwear knot","Facing",knot,1.9)
    rows=[]
    for z,w in ((143.3,1.6),(147.,2.12),(150.,1.98),(154.,1.66),(158.,1.03),(161.3,.96)):
        rows.append([(t*w,chest(t*w,z)-.72-.41*(1.-t*t),z-.78*(1.-abs(t)) if z<144 else z)
                     for t in np.linspace(-1,1,15)])
    shop.sheet("Four-in-hand","Facing",rows,1.7)


def ball_skin(parts,pose,basis,info):
    # The original boots were rigid to the ankle. Keep the rear half rigid and
    # blend the sole and vamp into the existing ball joint for toe-off.
    inv=np.linalg.inv(basis)
    for part in parts:
        if part.layer!="Boots":
            continue
        side="r" if part.rest[:,0].mean()>0 else "l"
        foot,ball=(f"{n}_{side}" for n in ("foot","ball"))
        f=(inv@np.asarray(info["rest"][foot])[:,3])[:3]
        b=(inv@np.asarray(info["rest"][ball])[:,3])[:3]
        forward=b[:2]-f[:2]
        forward/=np.linalg.norm(forward)
        t=np.clip(((part.rest[:,:2]-b[:2])@forward+3.)/5.5,0,1)
        part.weights=[quantize({foot:1.-w,ball:w}) for w in t]
        part.mats=matrices(part.weights,pose)
        part.idle=skin(part.rest,part.mats)


def cut_panels(ref,pose,shop,draft):
    parts=[Part(ref,pose,layer,obj,folds(layer,obj.name,p)) for layer,obj,p in draft]
    k=len(shop.parts)
    neckwear(shop)
    parts.extend(Part(ref,pose,"Waistcoat",obj,np.array([v.co[:] for v in obj.data.vertices])*100)
                 for obj in shop.parts[k:])
    return parts
