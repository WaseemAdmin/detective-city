"""Blender metres, right/uphill/up. Independent arch and fitted facade."""
from math import cos,sin,asin
from random import Random
from quarry import Quarry,PALETTE
from bridge import masonry,cuts

PALETTE.update(Heartwood=(.12,.04,.021),Bole=(.084,.019,.016),Rim=(.187,.087,.031),
               Reveal=(.06,.048,.036),Inside=(.008,.012,.02),Lead=(.081,.089,.092),
               Brass=(.265,.146,.054),Sash=(.067,.096,.11),Moss=(.033,.048,.028))


class Close(Quarry):
    def __init__(self):
        super().__init__()
        self.rng=Random(28041901)

    def stone(self,damp=False):
        names=["Stone_Smoke","Stone_Smoke","Stone_Ochre","Stone_Silver","Stone_Soot"]
        return self.rng.choice(names+["Stone_Damp"]*5 if damp else names)

    def brick(self,l,r,x,z,h,depth=.24,damp=False):
        # Cut one shoulder back to a broken edge. Keep mortar visible between stones.
        nick=min(h*.21,(r-l)*.16,self.rng.uniform(.012,.065))
        face=[(l,z),(r-nick,z),(r,z+nick*.83),(r,z+h),(l+.014,z+h),(l,z+h-.012)]
        self.prism(self.stone(damp),face,x+self.rng.uniform(-.021,.021),x+depth,.007)

    def course(self,l,r,x,z,h,n,damp=False):
        edges=cuts(self,l,r,n)
        for a,b in zip(edges,edges[1:]):
            self.brick(a+.002,b-.002,x,z+.002,h-.004,damp=damp)

    def mesh(self):
        mesh=super().mesh()
        # Align the one-metre timber UVs to the long axis of each planed board.
        layer=mesh.uv_layers.active
        for poly in mesh.polygons:
            key=list(PALETTE)[poly.material_index]
            if key not in ("Heartwood","Bole","Rim","Reveal"):
                continue
            pts=[mesh.vertices[i].co for i in poly.vertices]
            span=[max(v[i] for v in pts)-min(v[i] for v in pts) for i in range(3)]
            u,v,_=sorted(range(3),key=lambda i:-span[i])
            offset=self.shifts[poly.index][0]*.37
            for loop,p in zip(poly.loop_indices,pts):
                layer.uv[loop].vector=(p[u]+offset,p[v]-pts[0][v])
        mesh.update()
        return mesh


def bridge(q):
    # Keep the 6.16 m road opening and the smaller upper stair portal.
    masonry(q)
    r=(3.08**2+1.30**2)/2.60
    origin=5.37-r
    swing=asin(3.08/r)
    cuts_at=cuts(q,-swing,swing,33)
    for i,(l,h) in enumerate(zip(cuts_at,cuts_at[1:])):
        def pt(a,d):
            return ((r+d)*sin(a),origin+(r+d)*cos(a))
        key=i==16
        width=.495 if key else q.rng.uniform(.345,.406)
        face=[pt(l,.002),pt(h,.002),pt(h,width),pt(l,width)]
        q.prism("Stone_Key" if key else q.stone(True),face,11.519 if key else q.rng.uniform(11.57,11.625),11.795,.012)
        for a,b in ((.395,.442),(.447,.508)):
            q.prism("Coping_Drip",[pt(l,a),pt(h,a),pt(h,b),pt(l,b)],11.553,11.82,.006)
    for side in (-1,1):
        centre=side*3.283
        for i in range(11):
            q.brick(centre-.197,centre+.197,11.567,.56+i*.294,.289,.292,i<4)
        for i in range(3):
            q.block("Coping_Drip",centre-.245,centre+.245,11.455+.021*i,11.832,3.795+i*.089,3.882+i*.089,.014)
        for y in (3.62,4.39):
            q.rod("Iron_Forged",(y*side,11.595,6.027),(y*side,11.814,6.027),.033,.039,6)
    q.course(-4.65,4.65,11.685,5.90,.275,19,True)
    edges=cuts(q,-4.66,4.66,16)
    for a,b in zip(edges,edges[1:]):
        q.block(q.stone(True),a+.004,b-.004,q.rng.uniform(11.44,11.51),12.12,6.175,6.285,.013)
        q.block(q.stone(),a+.003,b-.003,11.522,12.12,6.285,q.rng.uniform(6.449,6.505),.024)
        for j in range(q.rng.randrange(1,5)):
            t=q.rng.uniform(a,b-.08)
            q.block("Moss",t,t+q.rng.uniform(.037,.135),11.503,11.629,6.279,q.rng.uniform(6.296,6.345),.005)


def facade(q):
    # Two wythes and a deep sash facing downhill above the stair opening.
    for i in range(12):
        z=.04+i*.318
        q.course(-6.48,-4.553,1.59,z,.318,4 if i%2 else 3,i<3)
        if i>0:
            q.block("Reveal",-6.48,-4.553,1.662,1.94,z-.017,z+.318)
    q.block("Coping_Drip",-6.5,-2.77,1.48,1.87,3.844,3.982,.023)
    for i in range(13):
        z=3.982+.302*i
        if 1<=i<=6:
            q.course(-6.48,-4.175,1.546,z,.302,4+i%2)
            q.brick(-3.157,-2.762,1.546,z,.298)
        else:
            q.course(-6.48,-2.762,1.546,z,.302,6+i%2,i==0)
    q.block("Stone_Key",-4.327,-3.012,1.434,1.788,4.19,4.315,.026)
    q.block("Stone_Key",-4.336,-3.018,1.451,1.799,6.093,6.332,.023)
    q.block("Inside",-4.168,-3.158,1.811,1.848,4.28,6.112)
    for k in range(3):
        for j in range(4):
            a=-4.14+k*.316
            z=4.32+j*.434
            q.block("Sash",a,a+.308,1.778+j*.002,1.801,z,z+.412,.002)
    for y in (-4.164,-3.835,-3.514,-3.19):
        q.block("Heartwood",y-.015,y+.015,1.716,1.8,4.311,6.105,.003)
    for i in range(5):
        h=4.32+i*.434
        q.block("Bole",-4.166,-3.157,1.695,1.787,h,h+(.054 if i==2 else .029),.004)
    # A recessed downpipe, collars and shoe drain onto the flag outside the kerb.
    q.rod("Lead",(-4.637,1.467,.243),(-4.637,1.467,7.89),.061,sides=16)
    for z in (.34,1.13,2.38,3.52,5.28,7.67):
        q.rod("Iron_Forged",(-4.637,1.467,z),(-4.637,1.467,z+.073),.074,.081,16)
        q.block("Iron_Oxide",-4.735,-4.536,1.487,1.691,z+.006,z+.067,.006)
    q.rod("Lead",(-4.637,1.467,.257),(-4.637,1.304,.113),.063,.073,16)
    # Battered jambs and moulded inner arch leave the original flight clear.
    for side in (-1,1):
        y=-3.702+side*.773
        for i in range(10):
            q.brick(y-.148,y+.148,1.578,.039+i*.29,.286,.289,i<4)
    for i in range(19):
        l=i*3.14159265/19
        h=l+3.14159265/19-.004
        def arc(a,d):
            return -3.702+cos(a)*d,2.966+sin(a)*d
        q.prism(q.stone(True),[arc(l,.624),arc(h,.624),arc(h,.907),arc(l,.907)],1.554,1.854,.01)
        q.prism("Coping_Drip",[arc(l,.907),arc(h,.907),arc(h,.952),arc(l,.952)],1.485,1.837,.007)
