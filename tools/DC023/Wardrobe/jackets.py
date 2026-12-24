"""Split front and back coat panels with inset sleeves, matching armholes and vent."""
from math import cos, sin, pi

from mathutils import Vector

from pattern import interpolate, radii, span


class Jacket:
    def __init__(self,room,m,layer):
        self.q,self.m,self.name = room,m,layer
        self.coat = layer=="Greatcoat"
        self.vest = layer=="Waistcoat"
        self.finish = {"Greatcoat":"Wool","Waistcoat":"Twill","Shirt":"Linen"}[layer]
        self.mm = 3.8 if self.coat else 1.8 if self.vest else .85
        ease = 20 if self.coat else 10 if self.vest else 5
        self.bottom = m.hem if self.coat else m.belt-(8 if self.vest else 12)
        self.pit = m.nape-.139*m.height
        self.line = [(self.bottom,*radii(m.hip+ease+(38 if self.coat else -6),.83))]
        if self.coat:
            self.line.append((m.inseam+3,*radii(m.hip+ease,.8)))
        self.line.extend([(m.belt,*radii(m.waist+ease,.81)),
                          (self.pit,*radii(m.chest+ease,.76)),
                          (m.nape-7,m.shoulder/2+.09*ease,m.chest*.104+.09*ease),
                          (m.nape,m.neck*.148+.085*ease,m.neck*.148+.085*ease)])

    def point(self,side,u,z):
        m = self.m
        w,d = interpolate(self.line,z)
        low = max(0,(m.belt-z)/(m.belt-self.bottom)) if self.coat else 0
        split = max(0,(m.inseam-4-z)/(m.inseam-4-m.hem)) if self.coat else 0
        opening = .12+split*(2.5+side*.8)
        notch = max(0,(z-m.belt)/(m.nape-m.belt))
        front = (.28+low*.13 if self.coat else .005)
        front += notch**2*(1.12 if self.coat else .98 if self.vest else .04)
        a = opening/w+u*(pi-opening/w-front)
        # Bias the skirt towards one leg and ease the centre back seam.
        fold = low*(1.25*sin(11*a+side+z*.035)+.49*cos(19*a+side))
        h = z+low**3*(1.6*side*sin(a)+1.4*cos(2*a+.5))
        if self.vest:
            h -= 3*max(0,1-abs(u-.924)*12)*max(0,1-(z-self.bottom)/6)
        return (side*(w+fold)*sin(a),(d+fold)*cos(a)+low*low*2,h)

    def sleeve(self,side,armhole):
        m = self.m
        centre = sum(map(Vector,armhole),Vector())/len(armhole)
        # A cutting pitch only. Actual humerus and forearm axes come from fitting.
        axis = Vector((.59*side,-.07,-.805)).normalized()
        u = Vector((0,1,0)).cross(axis).normalized()*(-side)
        v = Vector((0,1,0))
        rows = [armhole]
        length = m.sleeve-(m.nape-centre.z)*.76
        for t in (.07,.14,.23,.33,.41,.445,.48,.51,.55,.59,.63,.74,.85,.95,1):
            curve = max(0,t-.47)**1.5
            c = centre+axis*(length*t)+Vector((side*(2.2+4*(1-t)),-curve*14,-curve*.9))
            r = (.085-.027*t)*m.chest+(1.45 if self.coat else .13)
            row = []
            for i,p in enumerate(armhole):
                # First seven steps lead from the back corner to the underarm.
                a = pi+2*pi*(i-7)/len(armhole)
                ripple = max(0,1-abs(t-.5)*7)*.67*cos(t*65+2*sin(a))
                q = c+(r+ripple)*(u*cos(a)+v*sin(a))
                roll = min(1,t/.29)
                base = Vector(p)+Vector((side*length*t*.77,0,-length*t*.45))
                row.append(base.lerp(q,roll))
            rows.append(row)
        self.q.sheet(self.name+" sleeve",self.finish,rows,self.mm,True)
        self.q.cord("Sleeve seam",self.finish,[row[0] for row in rows],.115)
        self.q.cord("Bound cuff",self.finish,rows[-1]+[rows[-1][0]],.22)

    def half(self,side):
        m = self.m
        zlist = sorted(set([self.bottom+(self.pit-self.bottom)*i/16 for i in range(16)]
                           +[m.belt,self.pit]))
        start = len(zlist)-1
        zlist += [self.pit+(m.nape-7-self.pit)*t for t in span(8)[1:]]+[m.nape-4,m.nape-2,m.nape]
        rows = [[self.point(side,u,z) for u in span(48)] for z in zlist]
        lo,hi = 17,31
        end = start+8
        def cut(j,i):
            return start<=j<end and lo<=i<hi
        self.q.sheet(self.name+" panel",self.finish,rows,self.mm,omit=cut)
        # Trace the actual four cut edges, so sleeve and body share the seam line.
        edge = (rows[start][lo:hi]+[row[hi] for row in rows[start:end]]+
                rows[end][hi:lo:-1]+[row[lo] for row in rows[end:start:-1]])
        if not self.vest:
            self.sleeve(side,edge)
        self.q.cord(self.name+" armscye",self.finish,edge+[edge[0]],.18)
        self.q.cord(self.name+" hem",self.finish,rows[0],.16)
        self.q.cord(self.name+" back seam",self.finish,[r[0] for r in rows],.13)
        self.q.cord(self.name+" facing",self.finish,[r[-1] for r in rows],.15)
        if not self.coat:
            return
        # Fold the lapel out from the front edge with a break and notched gorge.
        lapel = []
        for t,width in ((0,1),(.24,4),(.56,7),(.78,8),(.86,4.6),(.89,7.3),(1,4)):
            z = m.belt+5+(m.nape-m.belt-10)*t
            x,y,h = self.point(side,1,z)
            lapel.append([(x+side*width*k,y-.44+width*(.23*k-.18*sin(pi*k)),h+width*.29*k)
                          for k in span(8)])
        self.q.sheet("Notched lapel","Wool",lapel,3.8)
        self.q.cord("Lapel roll","Facing",[r[-1] for r in lapel],.2)

    def make(self):
        m = self.m
        for side in (-1,1):
            self.half(side)
        if self.coat:
            half = []
            for dz in (-2.45,0,2.45):
                w,d = interpolate(self.line,m.belt+dz)
                row = [((w+.45)*sin(a),(d+.55)*cos(a),m.belt+dz-.8*cos(a))
                       for a in [-.53+1.06*t for t in span(28)]]
                half.append(row)
            self.q.sheet("Half belt","Facing",half,4.2)
            for i in (3,-4):
                self.q.button("Belt horn",half[1][i],(0,1,0),1.14)
            for side in (-1,1):
                for dz in (3,12,21):
                    x,y,z = self.point(side,.93,m.belt+dz)
                    self.q.button("Coat button",(x,y-.25,z),(0,-1,0),1.05)
        if self.vest:
            for dz in (-4,1,6,11,16,21):
                x,y,z = self.point(1,.984,m.belt+dz)
                self.q.button("Waistcoat horn",(x,y-.18,z),(0,-1,0),.68)
            for side in (-1,1):
                welt = [[self.point(side,.7+t*.18,m.belt+dz-1.4*t) for t in span(10)]
                        for dz in (3,4.6)]
                self.q.sheet("Welt pocket","Facing",[[(x,y-.25,z) for x,y,z in r] for r in welt],2)
        if not self.vest:
            w,d = radii(m.neck+(11 if self.coat else 2),1.06)
            limit = 2.12 if self.coat else 3.08
            profile = [(-3,1.14),(1,1.05),(3,1.12)] if self.coat else [(-1,1),(3,1),(4,1.03)]
            band = [[(w*k*sin(a),d*k*cos(a),m.nape+z+.5*cos(a))
                     for a in [limit*(2*t-1) for t in span(52)]] for z,k in profile]
            self.q.sheet(self.name+" collar",self.finish,band,self.mm)
            self.q.cord("Collar seam",self.finish,band[-1],.13)
