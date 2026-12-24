"""Centimetres in preview axes. The front wall is y=0, world y=2500."""
from math import cos, sin, tau
from random import Random
from bench import Bench, OAK, RED, EDGE, GOLD, DARK, BRIGHT, GLASS, LIGHT, PALETTE, COLOURS

WALL, IVORY, GREEN, RAIN, GLOW = "Lime","Porcelain","Baize","WetPane","Amber"
COLOURS.update(Lime=(.32,.29,.24), Porcelain=(.87,.79,.64), Baize=(.022,.114,.071),
               WetPane=(.12,.18,.26), Amber=(1,.46,.12))
PALETTE.update(COLOURS)


def v(x,y,z):
    return ((y-500)/100,x/100,z/100)


class Room(Bench):
    def box(self,m,x,y,z,w,d,h,b=.29):
        self.board(m,*v(x,y,z),d/100,w/100,h/100,min(w/5,d/5,h/5,b)/100)

    def pin(self,m,a,b,r,t=None,n=12):
        self.rod(m,v(*a),v(*b),r/100,(t or r)/100,n)

    def disc(self,m,x,y,z,r,h,n=32):
        self.pin(m,(x,y,z),(x,y,z+h),r,n=n)

    def trim(self,x,y,z,w,h,body=RED):
        self.box(body,x,y,z,w,3,h)
        self.box(OAK,x,y+1.6,z,w-6,1,h-6)
        for side in (-1,1):
            self.box(EDGE,x+side*(w/2-3),y+2.2,z,1.3,1.4,h-4)
            self.box(EDGE,x,y+2.2,z+side*(h/2-3),w-4,1.4,1.3)


def clock(q,x,y,z,r,minute,hour):
    for material,k,start,length in ((OAK,1,0,8),(GOLD,.93,8,2),(DARK,.88,10,1),
                                    (IVORY,.83,11,1),(BRIGHT,.058,12.6,1)):
        q.pin(material,(x,y+start,z),(x,y+start+length,z),r*k,n=48)
    def marker(a,k,offset=0):
        return (x+r*k*sin(a)+offset*cos(a),y+12.08,z+r*k*cos(a)-offset*sin(a))
    for i in range(60):
        a=i*tau/60
        q.pin(DARK,marker(a,.748),marker(a,.81),r*(.012 if i%5==0 else .005),n=5)
        if i%5==0:
            glyph=("XII","I","II","III","IV","V","VI","VII","VIII","IX","X","XI")[i//5]
            for j,c in enumerate(glyph):
                mid=(j-(len(glyph)-1)/2)*r*.085
                for direction in ([0] if c=="I" else [-1,1]):
                    q.pin(DARK,marker(a,.545,mid+(-direction*r*.035 if c=="X" else 0)),
                          marker(a,.70,mid+direction*r*.035),r*.010,n=6)
    for k,i,d in ((.49,(hour+minute/60)/12,.3),(.72,minute/60,.6)):
        a=i*tau
        q.pin(DARK,(x-r*.1*sin(a),y+12+d,z-r*.1*cos(a)),
              (x+r*k*sin(a),y+12+d,z+r*k*cos(a)),r*.036,r*.009)


def lamp(q,x,y,z):
    q.disc(DARK,x,y,z,12,2)
    q.disc(GOLD,x,y,z+2,8,2)
    q.disc(GOLD,x,y,z+4,2,38)
    for h in (8,10,30,35,39):
        q.disc(BRIGHT,x,y,z+h,3,1.2)
    q.pin(GOLD,(x,y,z+42),(x,y,z+49),5,7,24)
    q.pin(LIGHT,(x,y,z+48),(x,y,z+60),5,6,24)
    q.pin(GREEN,(x,y,z+60),(x,y,z+68),18,5,40)
    q.disc(BRIGHT,x,y,z+59.5,18.3,.75,40)
    q.disc(GOLD,x,y,z+68,4,3)


def chest(q,x,y,z,n,w=43):
    q.box(OAK,x,y,z+n*6,w,30,n*12)
    for i in range(n):
        q.box(RED,x,y+16,z+i*12+6,w-2,2,11.3,.5)
        q.box(GOLD,x,y+17.2,z+i*12+6,10,.5,4)
        q.box(IVORY,x,y+17.55,z+i*12+6,8,.25,2.4)
        for a in (-1,1):
            q.pin(GOLD,(x+a*w*.32,y+17,z+i*12+6),(x+a*w*.32,y+20,z+i*12+6),1,2)
    q.box(EDGE,x,y,z+n*12+1,w+3,35,2)
