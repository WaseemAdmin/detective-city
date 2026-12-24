"""Trouser fork, ankle boots, felt bowler and gusseted leather dispatch bag."""
from math import cos, sin, pi

from mathutils import Vector

from pattern import angles, radii, rings, span


def trousers(q,m):
    w,d = radii(m.hip+8,.81)
    waist,depth = radii(m.waist+4,.82)
    for sign in (-1,1):
        rows = []
        # Back crease, outer seam, front crease and inseam around each leg.
        for t,r in ((.09,.071),(.11,.072),(.13,.069),(.18,.073),(.3,.067),(.46,.069),
                    (.50,.067),(.54,.071),(.58,.068),(.62,.073),(.75,.082),(.89,.09),(1,.094)):
            row = []
            for a in angles(48):
                w1 = r*m.hip
                ripple = cos(7*a+t*32)*(.35 if t<.7 else .17)
                row.append((sign*(w*.53+(w1+ripple)*sin(a)),(1.09*w1+ripple)*cos(a),
                            t*m.inseam+sin(2*a+t*14)*.39))
            rows.append(row)
        q.sheet("Trouser leg","Serge",rows,1.72,True)
        q.cord("Outer seam","Facing",[r[12] for r in rows],.115)
        q.cord("Turn up","Serge",rows[0]+[rows[0][0]],.19)
        # Open the leg at the inner seam to form the front and back fork.
        fork = [rows[-1][36:]+rows[-1][:37]]
        for i,k in ((0,.12),(-1,-.12)):
            x,y,z = fork[0][i]
            fork[0][i] = (x,y+k,z)
        for t in (.15,.34,.52,.7,.87,1):
            line = []
            for i,k in enumerate(span(48)):
                a = pi*k
                x = sign*(.09+sin(a)*(w+(waist-w)*t*t))
                y = cos(a)*(d+(depth-d)*t*t)
                z = m.inseam+t*(m.belt+2-m.inseam)
                p = Vector(fork[0][i])
                pt = p.lerp(Vector((x,y,z)),min(1,t*2))
                pt.z = z
                line.append(pt)
            fork.append(line)
        q.sheet("Trouser rise","Serge",fork,1.72)
    q.sheet("High waistband","Serge",rings([(m.belt-1,0,0,waist+.49,depth+.53),
                                            (m.belt+3,0,0,waist+.3,depth+.3)]),2.6,True)


def boots(q,m):
    for side in (-1,1):
        x = side*radii(m.hip+8,.81)[0]*.53
        length = m.foot+2.35
        def section(z,d,w,y,lift=0):
            row = []
            for a in angles(64):
                toe = max(0,-cos(a))
                ball = 1+.17*sin(a)**2-.25*cos(a)
                row.append((x+w*length*sin(a)*ball+side*.036*length*toe,
                            length*(y+d*cos(a)),z+lift*toe**3))
            return row
        sole = [section(*s) for s in ((.07,.493,.16,-.266,.9),(.25,.503,.163,-.266,.9),
                                      (1.32,.505,.163,-.266,.72),(1.6,.497,.16,-.266,.7))]
        q.solid("Stacked sole","Sole",sum(sole,[]),
                [tuple(range(64))]+[(k+i,k+(i+1)%64,k+(i+1)%64+64,k+i+64)
                                     for k in (0,64,128) for i in range(64)]+[tuple(range(192,256))])
        upper = [section(*s) for s in ((1.51,.49,.15,-.266,.7),(3.1,.484,.15,-.266,.49),
                                               (4.72,.464,.147,-.252,.1),(5.97,.377,.142,-.18),
                                               (7.5,.269,.132,-.078),(10,.222,.133,-.025),
                                               (13,.213,.141,0),(17,.22,.151,0))]
        q.sheet("Boot upper","Calf",upper,2.4,True)
        q.cord("Welt","Sole",sole[-1]+[sole[-1][0]],.18)
        q.cord("Quarter piping","Calf",upper[-1]+[upper[-1][0]],.19)
        for i in (12,52):
            q.cord("Side seam","Sole",[r[i] for r in upper],.116)
        for j in range(4):
            a,b = upper[3+j],upper[4+j]
            q.cord("Lace","Sole",[a[29],a[32],b[35]],.117)
            q.cord("Lace","Sole",[a[35],b[32],b[29]],.117)


def bowler(q,m):
    w,d = radii(m.head+1.6,1.22)
    h = m.hatline
    profile = [(0,1),(3,1.016),(6,1.01),(8,.965),(9.7,.871),(11,.706),
               (11.8,.525),(12.3,.28),(12.44,.077)]
    crown = rings([(h+z,0,0,w*k,d*k) for z,k in profile],64)
    q.sheet("Steam shaped crown","Felt",crown,3.8,True)
    cap = crown[-1]+[(x,y,z-.32) for x,y,z in crown[-1]]
    q.solid("Felt closure","Felt",cap,[tuple(range(64)),tuple(range(64,128))]+
            [(i,(i+1)%64,(i+1)%64+64,i+64) for i in range(64)])
    brim = [[((w+4.16*t)*sin(a),(d+4.6*t)*cos(a),
              h+t*t*(2.5*sin(a)**2-.6)+.82*t**7) for a in angles(72)] for t in span(8)]
    q.sheet("Curled brim","Felt",brim,3.3,True)
    q.cord("Bound brim","Ribbon",brim[-1]+[brim[-1][0]],.22)
    band = rings([(h+z,0,0,w+.36,d+.39) for z in (.38,3.15)],64)
    q.sheet("Grosgrain","Ribbon",band,1.8,True)
    q.sheet("Ribbon keeper","Ribbon",[[(-w-.54,y,h+z) for y in (-1,1.6)] for z in (.25,3.29)],1.9)


def satchel(q,m):
    # Keep the bag on the left rear quarter, with its flap facing the viewer.
    h = m.belt-7
    width,depth = radii(m.hip+21,.8)
    origin = Vector((-.69*width,depth+6,h))
    def at(x,y,z):
        return origin+Vector((.952*x-.306*y,.306*x+.952*y,z))
    for side in (-1,1):
        body = [[at(12.1*k,side*(3.46+.47*cos(k*pi/2)),z+.76*k**6)
                 for k in [2*t-1 for t in span(22)]] for z in (-19,-18.5,-11,-4,0)]
        q.sheet("Bag panel","Hide",body,3.5)
        q.cord("Piped bag bottom","Welt",body[0],.22)
        gusset = [[at(side*(12.1-.48*(1-t*t)),t*3.46,z) for t in (-1,-.8,0,.8,1)]
                  for z in (-18.25,-9,.76)]
        q.sheet("Concertina gusset","Hide",gusset,3)
        for k in (-1,1):
            q.cord("Gusset piping","Welt",[at(side*12.1,3.46*k,z) for z in (-18.25,.76)],.24)
    bottom = [[at(x,y,-19+.76*(x/12.1)**6) for x in (-12.1,-10,-6,0,6,10,12.1)] for y in (-3.46,3.46)]
    q.sheet("Bag base","Hide",bottom,3.5)
    flap = [[at(x*11.87,y,z+x*x) for x in [2*t-1 for t in span(24)]]
            for y,z in ((-4,-3),(-4,.65),(-3,1.5),(2,1.5),(4.33,.6),(4.54,-2),(4.54,-8.7))]
    q.sheet("Scalloped flap","Hide",flap,3.1)
    q.cord("Flap piping","Welt",flap[-1],.17)
    q.sheet("Latch","Hide",[[at(x,4.92,z) for x in (-1.28,1.28)] for z in (-14,-4)],2.8)
    q.cord("Buckle","Brass",[at(x,5.23,z) for x,z in
                              ((-1.6,-11),(1.6,-11),(1.6,-8.8),(-1.6,-8.8),(-1.6,-11))],.175)
    q.button("Latch pin",at(0,5.23,-10),(0,1,0),.38,"Brass")
    shoulder = .322*m.shoulder
    r = m.nape-3
    chest = radii(m.chest+20,.76)[1]
    centres = [at(10.65,0,1),(-3,depth+1,h+6),(2,chest+1.4,m.belt+15),
               (9,chest+.8,m.nape-19),(shoulder,10,r-4),(shoulder,5,r),
               (shoulder,-4,r),(shoulder-1,-12,r-6),(8,-chest-2,r-17),
               (-3,-chest-2,m.belt+16),(-14,-depth-1,m.belt+4),
               (-width-2,-7,h+2),(-width-4,5,h+1),at(-10.65,0,1)]
    rows = []
    for i,c in enumerate(centres):
        tangent = (Vector(centres[min(i+1,len(centres)-1)])-Vector(centres[max(i-1,0)])).normalized()
        axis = Vector((1,0,0)) if i<11 else Vector((0,0,1))
        across = (axis-axis.dot(tangent)*tangent).normalized()
        if rows and (rows[-1][-1]-rows[-1][0]).dot(across)<0:
            across.negate()
        rows.append([Vector(c)+across*t for t in (-1.62,0,1.62)])
    q.sheet("Right shoulder sling","Hide",rows,3.3)
    for i in (0,-1):
        q.cord("Sling stitch","Welt",[row[i] for row in rows],.081)
        q.button("Strap rivet",rows[i][1],(0,1,0),.59,"Brass")
