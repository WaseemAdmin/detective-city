"""Fitted shop shell, front street glimpse, regulator clocks and service passage."""
from random import Random
from craft import OAK, RED, EDGE, GOLD, DARK, BRIGHT, IVORY, GREEN, GLASS, LIGHT, WALL, RAIN, GLOW, clock, lamp, chest


def shop(q):
    for i in range(40):
        y=12.5+i*25
        seam=(i*127)%412-205
        for a,b in ((-410,seam),(seam,410)):
            q.box(OAK,(a+b)/2,y,-2.5,b-a-.1,24.88,5,.24)
            for x in (a+3,b-3):
                q.disc(DARK,x,y,-.05,.34,.07,6)
    for side in (-1,1):
        q.box(WALL,side*410,500,174,20,1040,360)
        for i in range(21):
            q.box(RED,side*398,i*50,51,5,49.5,102)
            q.box(OAK,side*395,i*50,51,3,41,86)
        for z in (8,98,104,300,322):
            q.box(EDGE,side*393,500,z,9,1000,7)
        for i in range(6):
            q.box(OAK,side*388,200*i,172,18,18,344,.65)
    for i in range(6):
        q.box(OAK,0,200*i,331,800,19,28,.8)
    q.box(RED,0,500,355,840,1060,12)
    for x,w in ((-322.5,155),(-37.5,115),(380,40)):
        q.box(WALL,x,-10,175,w,20,350)
        q.trim(x,2,54,w-2,105)
    for x,w in ((-322.5,155),(152.5,495)):
        q.box(WALL,x,1010,175,w,20,350)
    for y in (0,1000):
        q.box(WALL,-170,y,294,150,20,112)
        for x in (-249,-91):
            q.box(OAK,x,y,120,14,34,240)
            q.box(EDGE,x,y,120,9,37,240)
        q.box(RED,-170,y,243,188,32,14)
        q.box(EDGE,-170,y,250,195,39,4)
    for x in (-207,-133):
        q.trim(x,1,118,73.7,236)
        for z in (41,133,203):
            q.trim(x,4,z,60,61)
    q.trim(-322,3,171,108,94)
    q.box(DARK,-183,8,105,9,1,28)
    q.pin(GOLD,(-183,8,111),(-183,14,111),2,3.8)
    q.pin(BRIGHT,(-183,8,99),(-183,17,99),.65)
    for dx,dz in ((2,0),(0,2),(-2,0),(0,-2)):
        q.pin(BRIGHT,(-183+dx,17,99+dz),(-183-dz,17,99+dx),.41)
    window(q)
    rear(q)
    furniture(q)


def window(q):
    q.box(RED,190,-5,46,340,16,92)
    q.box(RED,190,-5,316,340,16,68)
    q.box(OAK,190,3,94,351,26,6)
    q.box(EDGE,190,3,286,351,26,6)
    q.box(RAIN,190,-4,190,340,.55,188,0)
    for i in range(9):
        x=20+i*42.5
        w=7 if i%4==0 else 3.2
        q.box(RED,x,0,190,w,15,190)
        q.box(EDGE,x,8,190,w*.62,2,190)
    for z in (99,157,221,282):
        q.box(OAK,190,2,z,342,11,4)
        q.box(GOLD,190,8,z,342,2,1.1)
    rng=Random(471)
    for _ in range(635):
        x,z=rng.uniform(21,359),rng.uniform(99,282)
        size=rng.uniform(.058,.26)
        q.pin(GLASS,(x,-3.6,z),(x-.05,-3.6,z+size*rng.uniform(1,13)),size,.047,6)
    # Opposite tenement, gas lanterns and masonry across the close.
    q.box(WALL,155,-462,258,1450,40,710)
    q.box(WALL,180,-232,-9,1040,477,14)
    for x in range(-400,800,150):
        for z in (125,334,535):
            q.box(OAK,x,-439,z,93,13,158)
            q.box(GLOW if (x+z)%4==1 else GREEN,x,-431,z,78,3,131)
            q.box(RED,x,-428,z,4,8,136)
            q.box(RED,x,-428,z,80,8,5)
            q.box(WALL,x,-431,z-77,105,32,9)
    for x in (48,323):
        q.disc(DARK,x,-187,0,3.5,203)
        q.disc(GOLD,x,-187,202,15,4)
        q.pin(LIGHT,(x,-187,206),(x,-187,245),10,14,6)
        q.pin(DARK,(x,-187,245),(x,-187,257),20,3,6)


def rear(q):
    q.box(OAK,-170,1080,-3,180,160,6)
    for x in (-255,-85):
        q.box(WALL,x,1130,162,20,260,340)
        q.box(RED,x,1070,50,24,139,100)
    for i in range(8):
        q.box(OAK,-170,1165+i*25,8+16*i,150,25,16)
        q.box(EDGE,-170,1165+i*25,16+16*i,151,27,3)
    q.box(WALL,-170,1360,168,240,24,360)
    q.box(OAK,-170,1160,337,208,410,12)
    q.box(RED,162,985,99,417,17,198)
    for i in range(7):
        q.box(OAK,-40+66*i,966,96,5,42,192)
    for z in range(0,200,40):
        q.box(EDGE,158,966,z+3,408,45,5)
    for i in range(6):
        for j in range(4):
            if (i+j)%3:
                chest(q,-7+66*i,961,6+j*40,2,54)


def furniture(q):
    clock(q,-320,4,169,39,47,11)
    clock(q,-35,1,186,45,47,11)
    for x in (-331,-35):
        q.box(OAK,x,19,61,44,33,122)
        q.trim(x,37,61,43,118)
        q.pin(GOLD,(x,40,110),(x,40,46),.7)
        q.pin(BRIGHT,(x,40,39),(x,44,39),11,n=32)
    for s in (-1,1):
        for i in range(3):
            y=300+i*222
            q.box(OAK,s*370,y,49,60,176,98)
            q.box(EDGE,s*368,y,100,67,182,6)
            for j in range(4):
                for z in (24,72):
                    h=y-66+44*j
                    q.box(RED,s*338,h,z,6,43,46)
                    q.box(OAK,s*334,h,z,3,36,39)
                    q.pin(GOLD,(s*333,h,z),(s*327,h,z),1.6,2.4)
            for z in (151,211,274):
                q.box(OAK,s*380,y,z,40,168,5)
                for j in range(5):
                    h=y-60+30*j
                    r=7+(j+i)%4
                    q.disc(GREEN,s*380,h,z+2.5,r,13+j*3)
                    q.disc(GOLD,s*380,h,z+15.5+j*3,r+1,2)
                    q.box(IVORY,s*370,h,z+10,1,10,7)
    for x in (-355,355):
        lamp(q,x,223,103)
    for x in (35,166,295):
        q.box(OAK,x,918,47,115,41,94)
        q.trim(x,940,46,113,89)
        q.box(EDGE,x,915,97,117,49,6)
    lamp(q,166,914,100)
