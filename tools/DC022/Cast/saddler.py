"""Fit the harness to Mint's Clydesdale in the cart's unbanked local frame."""
import numpy as np


def tube(q,name,path,r):
    for a,b in zip(path,path[1:]):
        q.rod(name,a,b,r,sides=10)


def collar(q,body,side):
    # Measure the actual gap to the breast, then pack the collar into it.
    # The nodes follow the centreline of the original leather roll.
    path = np.array([[-.733,0,.945],[-.714,.151,.980],[-.673,.256,1.060],
                     [-.635,.315,1.188],[-.576,.306,1.328],[-.479,.279,1.480],
                     [-.406,.210,1.600],[-.337,.107,1.667],[-.297,0,1.68]])
    path[:,1] *= side
    lining,rail = [],[]
    for p in path:
        nearest,_,_,gap = body.find_nearest(p)
        if gap>.145:
            raise ValueError(f"Collar off the shoulder by {gap}")
        direction = (np.array(nearest)-p)/gap
        lining.append((p+np.array(nearest))/2)
        rail.append(p-.056*direction)
    tube(q,"Hide",lining,.058)
    tube(q,"Hame",rail,.017)
    for i in (2,4,6):
        q.rod("Stud",path[i],rail[i],.023,.028,12)
        q.rod("Stud",rail[i],rail[i]+[-.011,.012*side,.01],.026,.018,12)
    # Link the inner lining to the original trace pivot under the hame.
    q.rod("Hame",rail[3],(-.668,.352*side,1.163),.013)
    return max(body.find_nearest(v)[3] for v in lining)


def cheek(q,side):
    # Keep the blinkers behind the eye and the rosette on the poll strap.
    edge = .149 if side>0 else .18
    ring = (-1.189,.08,1.576) if side>0 else (-1.18,-.132,1.578)
    brow = (-1.014,.142,1.868) if side>0 else (-1.,-.172,1.87)
    tube(q,"Stud",[ring,(-1.105,side*(edge-.012),1.659),
                   (-1.049,side*edge,1.76),brow],.005)
    q.rod("Stud",brow,(brow[0],side*(edge+.023),brow[2]),.035,.027,16)
    q.rod("Hame",(brow[0],side*(edge+.023),brow[2]),
          (brow[0],side*(edge+.031),brow[2]),.017,.012,12)
    outline = [(-1.019,1.792),(-.98,1.832),(-.9,1.808),(-.897,1.711),
               (-.916,1.68),(-.99,1.703)]
    shape = [(x,side*edge,z) for x,z in outline]
    outer = [(x,side*(edge+.012),z) for x,z in outline]
    q.solid("Hide",shape,outer,.005)
    tube(q,"Hame",outer+[outer[0]],.004)
    q.rod("Hide",(-1.048,side*(edge-.012),1.759),(-.967,side*edge,1.765),.018)


def traces(q,side):
    # Raised leather edge, shaft keepers and buckles at the existing trace ends.
    tube(q,"Welt",[(-.668,side*.37,1.174),(.163,side*.44,.916),(1.582,side*.45,.647)],.0045)
    for x,y,z in ((-.09,.476,.966),(.165,.443,.904),(1.51,.449,.653)):
        loop = [(x+d,side*(y+.017),z+t-.23*d) for d,t in
                ((-.028,-.031),(.028,-.031),(.028,.031),(-.028,.031))]
        tube(q,"Stud",loop+[loop[0]],.006)
        q.rod("Hame",(x,y*side,z),(x,(y+.023)*side,z),.014,.009)
    for x,z in ((1.916,.451),(3.167,.534)):
        q.rod("Stud",(x,side*.826,z),(x,side*.839,z),.049,.043,12)
        q.rod("Hame",(x,side*.839,z),(x,side*.854,z),.034,.022,8)


def saddle(q,body):
    for side in (-1,1):
        gap = collar(q,body,side)
        if gap>.058:
            raise ValueError(f"Unseated collar lining {gap:.4f}")
        print("Collar lining axis to shoulder mm",side,round(1000*gap,2))
        cheek(q,side)
        traces(q,side)
