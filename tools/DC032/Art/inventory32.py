"""Original workshop inventory in centimetres."""
from craft import Room,COLOURS,PALETTE
from math import sin,cos,tau

COLOURS.update(CherryCase=(.13,.052,.025),BoneDial=(.56,.49,.35),LacquerTin=(.044,.06,.062),
               GlazedStoneware=(.28,.25,.19),Ebony=(.019,.014,.011),BluedSteel=(.062,.081,.093),
               OiledBrass=(.32,.197,.062),BenchOak=(.21,.117,.059))
PALETTE.update(COLOURS)


def turn(q,x,y,z):
    # A compact bench turn. Supports and tool rest sit outside the active lens view.
    q.box("BenchOak",x,y,z+.65,26.7,9.5,1.3,.28)
    for sign in (-1,1):
        a=x+sign*10
        q.box("BluedSteel",a,y,z+1.65,5.4,6.1,1.35,.27)
        q.box("BluedSteel",a,y,z+4.0,2.1,3.3,4.7,.45)
        q.pin("OiledBrass",(a-1.6,y,z+5.9),(a+1.6,y,z+5.9),1.85,n=20)
        q.pin("BluedSteel",(a,y,z+6),(x+sign*3.5,y,z+6),.55,.18,12)
        q.disc("BluedSteel",a+1.7,y+1.85,z+1.6,.64,.31,n=12)
    q.pin("OiledBrass",(x-7.,y,z+6),(x-7.9,y,z+6),2.72,n=28)
    q.box("BluedSteel",x,y+3.1,z+4.9,9.6,1.2,.81,.19)
    q.box("BenchOak",x-3,y+3.1,z+2.5,2.8,1.7,4.1,.15)


def parts_tray(q,x,y,z):
    q.box("CherryCase",x,y,z+.49,19.5,12,1.0,.38)
    for s in (-1,1):
        q.box("CherryCase",x+s*9.25,y,z+1.55,1.0,11.45,1.7,.26)
        q.box("CherryCase",x,y+s*5.45,z+1.55,18.3,1.0,1.7,.23)
    for dx in (-3.2,3.8):
        q.box("CherryCase",x+dx,y,z+1.27,.64,10.2,.8,.14)
    for dx,dy,r in ((-6,-3,1.75),(-6,2.,1.45),(1.2,-1.8,1.1)):
        cx,cy=x+dx,y+dy
        q.disc("OiledBrass",cx,cy,z+1.02,r*.82,.23,n=20)
        for i in range(20):
            a=i*tau/20
            q.pin("OiledBrass",(cx+r*.71*cos(a),cy+r*.71*sin(a),z+1.19),
                  (cx+r*cos(a),cy+r*sin(a),z+1.19),.11,.1,n=6)
    for dy in (-3.9,-1.7,1.2,3.9):
        q.disc("BluedSteel",x+6.6,y+dy,z+1.02,.32,.25,n=8)


def graver(q,x,y,z,sign):
    q.pin("CherryCase",(x,y,z+1.36),(x,y+6.8,z+.87),1.25,.78,n=12)
    q.pin("OiledBrass",(x,y+6.3,z+.86),(x,y+7.3,z+.81),.81,.68,n=12)
    q.pin("BluedSteel",(x,y+7.0,z+.77),(x+sign*.53,y+14.2,z+.42),.43,.16,n=4)


def shelf_case(q,x,y,z,side):
    # A cased shelf clock without an inscription.
    q.box("CherryCase",x,y,z+1.6,15,34,3.2,.76)
    q.box("CherryCase",x,y,z+16.9,13,28,28,.76)
    q.box("Ebony",x-5.8*side,y,z+17.1,2.4,24.5,23,.57)
    for i,r in enumerate((12.6,11.8,10.65)):
        a=x-(6.9+i*.65)*side
        q.pin(("CherryCase","OiledBrass","BoneDial")[i],(a,y,z+21.4),(a-side*.9,y,z+21.4),r,n=48)
    axis=x-9.3*side
    for i in range(12):
        t=i*tau/12
        q.pin("Ebony",(axis,y+8.8*sin(t),z+21.4+8.8*cos(t)),
              (axis,y+9.4*sin(t),z+21.4+9.4*cos(t)),.17,n=5)
    q.pin("BluedSteel",(axis,y,z+21.4),(axis,y-3.1,z+16.6),.19,.095,n=6)
    q.pin("BluedSteel",(axis,y,z+21.4),(axis,y+4.8,z+18.1),.18,.075,n=6)


def tin(q,x,y,z,r,h):
    q.disc("LacquerTin",x,y,z,r,h,n=28)
    q.disc("BluedSteel",x,y,z+h-.3,r+.52,.9,n=28)
    q.disc("OiledBrass",x,y,z+h+.65,.7,.5,n=12)


def fittings():
    q=Room()
    # Bench top in this local frame is 92.4 cm. Left corner holds the
    # fixed drawers and lamp. The F camera looks at local X185, Y80.
    turn(q,267.,90.,92.4)
    graver(q,300.,65.,92.4,-1)
    graver(q,294.,64.,92.4,1)
    for s in (-1,1):
        for i,y in enumerate((300.,522.,744.)):
            x=s*377.
            parts_tray(q,x,y+34.,153.5)
            if i==(0 if s==1 else 2):
                shelf_case(q,s*381.,y-43.,153.5,s)
            else:
                for dy,h,r in ((-51.,15.,7.1),(-28.,9.2,6.4),(-4.,11.4,5.5)):
                    tin(q,x,y+dy,153.5,r,h)
            for dy in (-50.,32.):
                q.box("CherryCase",x,y+dy,216.25,18.8,35,5.4,.51)
                q.box("OiledBrass",x-s*9.56,y+dy,216.0,1,6.5,1.0,.21)
            if i!=1:
                for dy,h,r in ((-43.,15.,7.6),(-17.,11.,6.1)):
                    q.disc("GlazedStoneware",x,y+dy,276.5,r,h,n=28)
                    q.disc("GlazedStoneware",x,y+dy,276.5+h,r*.82,.76,n=28)
    return q
