"""Stair nosings, forged handrail, landing grille and tapered gas lanterns."""
from math import cos, sin, tau


IRON, RUST = "Iron_Forged", "Iron_Oxide"


def stairs(q, centre):
    pitch, rise = 6/19, (3.50-.04*5.80)/20
    for i in range(19):
        x, y = 5.80+i*pitch, 5.80+(i+1)*pitch
        top = .232+(i+1)*rise
        # Clear the bookseller's shelves and then the tenement downpipe at X716.
        l, r = (-4.265 if i < 5 else -4.64), -3.155
        plan = ((l,x), (r,x), (r,y), (l,y))
        q.solid(q.stone(True), [(a,b,.04*b) for a,b in plan],
                [(a,b,top-.084) for a,b in plan], .012)
        q.block("Coping_Tread", l, r, x-.015, y-.015, top-.084, top, .011)
        side, s, z = -3.235, (x+y)/2, top+.89
        thick = i%3 == 0
        w = .027 if thick else .014
        q.rod(IRON, (side,s,top), (side,s,z), w, sides=8)
        if thick:
            for dz in (0, .665):
                q.rod(RUST, (side,s,top+dz), (side,s,top+dz+.064), .052, .037)
            q.rod(IRON, (side,s,z), (side,s,z+.085), .029, .011)
    for z, w in ((.89,.032), (.22,.014)):
        first = .232+rise+z
        q.rod(IRON, (-3.235,5.80+pitch/2,first),
              (-3.235,11.80-pitch/2,first+18*rise), w)

    # A wrought gate across the back of the landing protects the drop.
    for z in (3.59, 4.86, 5.21):
        q.block(IRON, centre-.50, centre+.50, 14.76, 14.80, z, z+.04, .003)
    for i in range(-4, 5):
        r = centre+i*.112
        cap = 5.25+(.495**2-(r-centre)**2)**.5
        q.rod(IRON, (r,14.78,3.5), (r,14.78,cap-.092), .012)
        q.rod(RUST, (r,14.78,cap-.092), (r,14.78,cap), .033, .002)


def lantern(q, x, s, h):
    # A wall shoe with a bent knee and a short drop supports the rain hood.
    q.block(IRON, x-.073, x+.073, 11.718, 11.807, h-.04, h+.54, .009)
    for z in (h+.025, h+.47):
        q.rod(RUST, (x,11.718,z), (x,11.688,z), .033, .025, 6)
    q.rod(IRON, (x,11.718,h+.406), (x,s-.095,h+.406), .024)
    arm = [(11.718,h+.088),(11.607,h+.12),(11.52,h+.21),(11.464,h+.327),(11.382,h+.406)]
    for a,b in zip(arm,arm[1:]):
        q.rod(IRON, (x,*a), (x,*b), .017)
    q.rod(IRON, (x,s,h+.315), (x,s,h+.406), .026)
    for z1, z2, a, b, name in (
            (-.334,-.238,.023,.064,IRON), (-.238,-.191,.064,.148,RUST),
            (-.191,-.164,.148,.148,IRON), (-.164,.164,.119,.172,"Glass_Amber"),
            (.164,.203,.21,.21,IRON), (.203,.298,.21,.071,IRON),
            (.298,.315,.08,.08,RUST)):
        q.rod(name, (x,s,h+z1), (x,s,h+z2), a, b, 8)
    for i in range(8):
        angle = tau*i/8
        a,b = cos(angle),sin(angle)
        q.rod(IRON, (x+.129*a,s+.129*b,h-.164), (x+.182*a,s+.182*b,h+.164), .012, sides=6)
    return [round(100*k,2) for k in (s,x,h)]


def lamps(q):
    return [lantern(q,-3.266,11.25,4.92), lantern(q,3.94,11.25,3.49)]
