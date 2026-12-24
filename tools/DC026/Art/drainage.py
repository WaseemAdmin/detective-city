"""Centimetre road edits and metre-scale frontage detail, without changing collision."""
import numpy as np
from architecture import WALL, IRON, ROOF
from courses import protected


def market(name,p,tri):
    # Withdraw the stack beyond the tagged freight, keeping the cart and all people.
    x,y,z=p.T
    mask=(y<-180)&(x>220)&(z<103)&(y>-404)
    return tri[~mask[tri].all(1)]


def paving(name,p,tri):
    if name=="Slot_Joint":
        # The long original mortar plane poked through the flattened shop landing.
        p[p[:,1]>=299.99,2]-=6
    if name=="Slot_Lintel":
        x,y,z=p.T
        z[(y>298)&(y<319)&(z<80)&(abs(x)<400)]-=6
    return tri


def irregular(name,p,tri):
    # Keep K=31 topology per sett and skip the existing water rings.
    size=len(p)-(11*89 if name=="Road_Water" else 0)
    if size%31:
        raise ValueError(f"{name} ring size {size}")
    stones=p[:size].reshape(-1,31,3)
    x,y=stones[:,0,0],stones[:,0,1]
    guard=protected(p[:size]).reshape(-1,31).any(1)
    guard|=(abs(x-50)<41)|(abs(y+47)<38)
    chosen=stones[~guard]
    rng=np.random.default_rng(len(name)+2601)
    lip=chosen[:,1:,:2].reshape(-1,3,10,2)
    centre=chosen[:,:1,None,:2]
    lip[:]=centre+(lip-centre)*rng.uniform(.884,1,(len(lip),1,10,1))
    # Flow across neighbouring courses vanishes at both gutters.
    a,b=chosen[:,:,0].copy(),chosen[:,:,1].copy()
    blend=np.clip((290-np.abs(b))/47,0,1)
    chosen[:,:,0]+=blend*(1.9*np.sin(.043*b)+1.3*np.sin(.066*b+.035*a))
    chosen[:,:,1]+=blend*1.35*np.sin(.079*a+.019*b)
    chosen[:,:,2]+=.04*(chosen[:,:,0]-a)-.015*(abs(chosen[:,:,1])-abs(b))
    stones[~guard]=chosen
    print("DC026 stone",name,len(chosen),"kept",int(guard.sum()))
    return tri


def curb(q):
    for side in (-1,1):
        a=-4.05
        while a<4.2:
            b=a+q.rng.uniform(.405,.79)
            lip=q.rng.uniform(3.001,3.012)
            base=[(side*v,x,.04*x-.045+.25*(v-3)) for x,v in
                  ((a,lip),(b-.043,lip),(b,lip+.038),(b,3.18),(a,3.18))]
            q.solid(q.stone(True),[(v,x,z-.113) for v,x,z in base],base,.0065)
            a=b+.005
        for x in (-2.09,-.42,1.81,3.51):
            y=side*2.88
            z=.04*x-.041
            q.block("Iron_Oxide",y-.086,y+.086,x-.162,x+.162,z-.044,z+.005,.005)
            for i in range(8):
                r=x-.137+i*.038
                q.block(IRON,y-.092,y+.092,r,r+.014,z+.005,z+.018,.003)
            for r in (-.089,.089):
                q.block(IRON,y+r-.012,y+r+.012,x-.166,x+.166,z,z+.016,.004)


def masonry(q):
    for sign in (-1,1):
        for x in (-1.04,1.77,4.35,6.95,9.3,11.86):
            # Quoins are set into projecting reveals above the shop signs.
            for i in range(17):
                z=3.82+i*.322
                y=sign*q.rng.uniform(4.843,4.915)
                size=.23 if i%2 else .149
                q.block(q.stone(i<4),y-.107,y+.107,x-size,x+size,z,z+.317,.014)
            for z in (4.11,6.85,9.34):
                q.block("Coping_Drip",sign*4.86-.142,sign*4.86+.142,x-.31,x+.31,z,z+.111)
        for x in (4,7,10):
            q.block(WALL,sign*5.26-.31,sign*5.26+.31,x-.52,x+.52,9.67,13.07)
            for r in (-.31,0,.31):
                y=sign*5.26
                q.rod("Stone_Ochre",(y,x+r,13.07),(y,x+r,13.82),.12,.09)
    # Skewed, aged coping along the existing bridge.
    for i in range(22):
        a=-4.9+i*.445
        q.block(q.stone(True),a,a+.437,11.605,12.18,6.43,q.rng.uniform(6.51,6.565),.018)
    # Retain clear width through the stair and blacken the wet lower joints.
    for j in range(14):
        z=.12+.335*j
        for k in range(4):
            q.block(q.stone(j<3),-4.064,-4.01,3.99+k*.677,4.66+k*.677,z,z+.327,.012)


def water(q):
    for x,y,a,b in ((-2.25,1.85,.19,.3),(-1.74,2.1,.20,.53),(-1.23,2.47,.15,.37),
                    (-.73,2.6,.165,.31),(-.21,2.74,.22,.21),(.25,2.7,.18,.28),
                    (1.13,2.86,.19,.125),(-1.74,-2.61,.12,.27),(-1.39,-1.7,.19,.26)):
        z=.04*x-.015*abs(y)-.0011
        ring=[]
        for i in range(23):
            t=i*2*np.pi/23
            r=q.rng.uniform(.79,1.11)
            ring.append((y+b*r*np.cos(t),x+a*r*np.sin(t),z))
        q.solid("Puddle",[(u,v,w-.025) for u,v,w in ring],ring)
