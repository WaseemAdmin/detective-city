"""Blender elevations in metres along the original uphill and shop axes."""
from math import cos,sin,pi
from quarry import PALETTE

WALL,ROOF,DARK,LIT="SurveyWall","SurveySlate","Shutter","AmberSash"
PALETTE.update(SurveyWall=(.23,.21,.17),SurveySlate=(.064,.068,.071),
               Shutter=(.026,.038,.045),AmberSash=(.9,.45,.12))
IRON="Iron_Forged"


def arch(q,y,x,z,r,thick,depth,n=17):
    for i in range(n):
        low,high=pi*i/n+.004,pi*(i+1)/n-.004
        def p(a,d):
            return y+d*cos(a),z+d*sin(a)
        key=i==n//2
        outer=r+thick+(.085 if key else 0)
        q.prism("Stone_Key" if key else q.stone(),
                (p(low,r),p(low,outer),p(high,outer),p(high,r)),
                x-(.08 if key else q.rng.uniform(.016,.043)),x+depth,.009)


def stair(q):
    # The upper treads merge into the old landing over the existing stair core.
    for i in range(23):
        x=2.43+i*.34
        z=.097+(i+1)*.142
        q.block(q.stone(True),-4.055,-3.036,x,x+.34,.04*x-.055,z-.082,.012)
        q.block("Coping_Tread",-4.052,-3.021,x-.027,x+.34,z-.083,z,.012)
        if i%3==0:
            q.rod(IRON,(-3.068,x+.05,z),(-3.068,x+.05,z+.89),.021)
            q.rod("Iron_Oxide",(-3.068,x+.05,z+.84),(-3.068,x+.05,z+.94),.036)
    q.block("Coping_Tread",-4.06,-3.04,10.25,11.81,3.319,3.50)
    q.rod(IRON,(-3.068,2.48,1.129),(-3.068,10.30,4.395),.039)
    q.block(WALL,-4.50,-4.053,2.36,8.85,-.045,6.6,.02)
    # Deep stone entry with a real void for the flight.
    for side in (-1,1):
        centre=-3.551+side*.735
        for i in range(10):
            q.block(q.stone(i<3),centre-.196,centre+.196,3.38+q.rng.uniform(-.02,.04),3.97,
                    .11+.304*i,.406+.304*i,.014)
        for z in (.36,3.12):
            q.block("Coping_Drip",centre-.238,centre+.238,3.32,4.01,z-.094,z+.09)
    arch(q,-3.551,3.38,3.15,.539,.362,.60)
    q.block(WALL,-4.5,-2.62,3.39,4.0,4.05,7.5)
    for z in (4.11,4.31,7.38):
        q.block("Coping_Drip",-4.57,-2.58,3.29,4.035,z-.072,z+.065)
    for i in range(4):
        q.block(q.stone(),-2.84,-2.63,3.43,3.95,3.14+i*.228,3.36+i*.228)
    q.block(DARK,-4.08,-3.04,3.35,3.42,4.62,6.61)
    q.block(LIT,-3.97,-3.16,3.32,3.36,4.77,6.49)
    for z in (5.17,5.63,6.06):
        q.block(IRON,-3.98,-3.15,3.29,3.33,z,z+.034,.003)
    q.block(IRON,-3.585,-3.55,3.29,3.33,4.73,6.50,.004)


def belfry(q):
    y,x=6.9,55.8
    q.block(WALL,y-1.96,y+1.96,x,x+3.54,1.64,21.58,.037)
    for z in (13,17.34,20.47,21.44,25.39,25.85):
        q.block("Coping_Drip",y-2.15,y+2.15,x-.15,x+3.74,z,z+.23,.034)
    for k in (-1,1):
        b=y+1.55*k
        q.block(WALL,b-.46,b+.46,x,x+3.57,21.58,25.52)
        for step in range(9):
            c=y+k*1.93
            q.block(q.stone(),c-.27,c+.27,x-.24,x+.48,20+.69*step,20.67+.69*step)
        for xx in (x,x+3.33):
            q.rod("Stone_Soot",(b,xx,25.64),(b,xx,28.24),.48,.027,6)
            q.rod(IRON,(b,xx,28.15),(b,xx,28.66),.047)
    arch(q,y,x-.07,24.04,1.09,.45,3.7)
    q.block(WALL,y-1.91,y+1.91,x,x+3.53,25.53,25.91)
    q.rod(ROOF,(y,x+1.73,25.9),(y,x+1.73,28.6),2.02,.035,8)
    q.rod(IRON,(y,x+.97,24.94),(y,x+.97,23.98),.088)
    for z,a,b,h in ((23.69,.43,.24,.31),(23.10,.54,.43,.59),(22.91,.73,.54,.19),(22.80,.75,.73,.11)):
        q.rod(IRON,(y,x+.97,z),(y,x+.97,z+h),a,b,28)
    q.rod(IRON,(y,x+.97,22.53),(y,x+.97,22.86),.114)


def house(q,x,y,side,width,floors):
    h=.04*x
    top=h+floors*2.83+.31
    def box(mat,off,z,w,d,height,inset=0):
        s=y+side*inset
        q.block(mat,s-d/2,s+d/2,x+off-w/2,x+off+w/2,h+z,h+z+height,.009)
    box(WALL,0,-.64,width,4,top-h+.64,2)
    box("Coping_Drip",0,top-h-.21,width+.14,.51,.22)
    for floor in range(floors):
        z=.59+floor*2.83
        for u in (-width*.305,0,width*.305):
            box(DARK,u,z,1.28,.15,1.74,-.08)
            if q.rng.random()<.30:
                box(LIT,u,z+.08,1.09,.025,1.59,-.163)
            for s in (-1,1):
                box(q.stone(),u+s*.67,z-.07,.122,.28,1.82,-.094)
            box(IRON,u,z,.045,.036,1.68,-.182)
            box(IRON,u,z+.83,1.12,.036,.052,-.19)
            box("Coping_Drip",u,z-.12,1.62,.42,.13,-.11)
            box(q.stone(),u,z+1.74,1.48,.3,.18,-.08)
    for sideRoof in (-1,1):
        mid=y+side*2
        e=mid+sideRoof*2.32
        q.prism(ROOF,[(e,top),(mid,top+2.28),(mid,top+2.46),(e,top+.18)],x-width/2,x+width/2)
    box(WALL,width*.37,top-h,1.31,1,3.38,1.86)
    for i in (-1,0,1):
        p=(y+side*1.86,x+width*.37+.36*i)
        q.rod("Stone_Ochre",(*p,top+3.38),(*p,top+4.01),.132,.109)


def distance(q):
    # These are scenery beyond the traversal volumes. The close bends behind the second bank.
    q.solid("Stone_Damp",[(y,x,.04*x-.26) for y,x in ((-6,52),(16,52),(16,109),(-6,109))],
            [(y,x,.04*x-.035) for y,x in ((-6,52),(16,52),(16,109),(-6,109))])
    for side in (-1,1):
        for i in range(8):
            x=40.8+i*8.01
            y=side*(4.03+q.rng.uniform(-.21,.44))+max(0,i-2)*1.59
            house(q,x,y,side,8.02,3+(i+int(side>0))%3)
    belfry(q)
    for x,y in ((17.7,-3.55),(23,3.27),(32,-3.27),(43,3.36),(56,-2.95),(67,4.96)):
        z=x*.04
        q.rod(IRON,(y,x,z),(y,x,z+3.12),.065,.033)
        q.rod(IRON,(y,x,z+2.98),(y,x,z+3.09),.19,.15,6)
        q.rod("Glass_Amber",(y,x,z+3.09),(y,x,z+3.56),.15,.218,6)
        q.rod(IRON,(y,x,z+3.56),(y,x,z+3.77),.275,.035,6)
        q.rod(IRON,(y,x,z+3.76),(y,x,z+3.90),.037,.018)
