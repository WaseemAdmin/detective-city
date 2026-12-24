"""An engraved hunter lid and two places at Andrew's repair bench."""
from math import sin, cos, tau
from random import Random
from craft import OAK, RED, EDGE, GOLD, DARK, BRIGHT, IVORY, GREEN, GLASS, lamp, chest


def lid(q):
    x,y,z=185,80,94.22
    q.disc(GOLD,x,y,z-.32,2.77,.35,96)
    q.disc(BRIGHT,x,y,z+.03,2.53,.036,80)
    q.disc(GOLD,x,y,z+.066,2.34,.04,80)
    # Parallel bites interrupt the raised lip on the right.
    for i in range(120):
        if i in (27,28,31,32):
            continue
        def rim(j):
            a=tau*j/120
            return (x+2.72*sin(a),y-2.72*cos(a),z+.083)
        q.pin(BRIGHT,rim(i),rim(i+1),.093,n=8)
    for i in (27.8,31.8):
        a=tau*i/120
        q.pin(DARK,(x+2.48*sin(a),y-2.48*cos(a),z+.086),
              (x+2.75*sin(a),y-2.75*cos(a),z+.06),.076,.105)
    for i in range(56):
        a=tau*i/56
        q.disc(BRIGHT,x+2.15*sin(a),y-2.15*cos(a),z+.105,.038,.023,6)
    letters=[[(0,0),(0,1),(.4,.42),(.8,1),(.8,0)],
             [(0,1),(0,.2),(.15,0),(.55,0),(.7,.2),(.7,1)],
             [(.3,0),(.3,1)],[(0,0),(0,1),(.58,1),(.72,.84),(.72,.63),(.54,.5),(0,.5),(.32,.5),(.76,0)]]
    for i,strokes in enumerate(letters):
        def p(a,b):
            return x+(i-1.91+a)*.81,y+.44-b*.88,z+.115
        for a,b in zip(strokes,strokes[1:]):
            q.pin(DARK,p(*a),p(*b),.043,n=6)
    for d in (-1,1):
        q.pin(BRIGHT,(x-.7,y+d*1.03,z+.11),(x+.7,y+d*1.03,z+.11),.024,n=6)


def tools(q):
    rng=Random(1890)
    for i in range(6):
        x=105+6*i
        q.pin(OAK,(x,47,94),(x+1,60,94),1.6,1.1)
        q.pin(BRIGHT,(x+1,60,94),(x+1,62,94),1.12)
        q.pin(DARK,(x+1,62,94),(x+1.4,73,93),.34,.14)
    for x,y,r in ((173,78,2.6),(170,83,1.4),(202,72,2),(177,73,1.8)):
        for i in range(24):
            def tip(j,k):
                return x+r*k*cos(j*tau/24),y+r*k*sin(j*tau/24),92.88
            q.pin(GOLD,tip(i,.89),tip(i+1,.89),.18)
            q.pin(BRIGHT,tip(i,.89),tip(i,1.06),.116,n=6)
            if i%4==0:
                q.pin(GOLD,tip(i,.03),tip(i,.85),.095)
        q.disc(GOLD,x,y,92.72,.38,.42)
    for i in range(4):
        q.box(IVORY,229+i*.5,66+i,92.53+i*.085,25,32,.08,0)
    for i in range(11):
        q.box(DARK,229,57+1.85*i,92.835,rng.uniform(8,19),.08,.018,0)
    for j in range(5):
        x=248+10*j
        q.disc(DARK,x,27,92.4,3.8,9)
        q.pin(GOLD,(x,27,101.4),(x,27,104),3.7,1.9)
        q.disc(OAK,x,27,104,1.93,2.7)
    for i in range(24):
        x,y=rng.uniform(134,159),rng.uniform(52,68)
        q.disc(GOLD,x,y,92.4,.42,.3,8)
        q.disc(DARK,x,y,92.69,.2,.11,6)
    for i in range(2):
        q.pin(BRIGHT,(157,80+i*1.8,92.8),(168,80.8,92.9),.24,.088)


def work(q):
    for x in (68,302):
        for y in (17,91):
            q.box(OAK,x,y,44,11,11,88,.8)
            q.box(RED,x,y,7,13,13,14,.6)
        q.box(EDGE,x,54,24,7,75,8)
    q.box(RED,185,18,24,238,8,7)
    for i in range(5):
        q.box(OAK,185,19+18*i,89.4,250,17.92,6,.47)
    q.box(EDGE,185,99.9,90.4,250,1.5,3,.27)
    q.box(GREEN,185,75,92.55,49,35,.30,.06)
    q.box(RED,185,85,80,242,22,12)
    for i in range(6):
        x=85+40*i
        q.box(OAK,x,97,80,39.5,3,11)
        q.pin(GOLD,(x,98,80),(x,102,80),1,1.9)
    chest(q,94,29,92.4,4,58)
    lamp(q,163,37,92.4)
    tools(q)
    lid(q)
