"""Masonry on the stair return, granite curb and coopered freight barrel."""
from math import cos, sin, tau


def stair_return(q):
    # Each course dies into the flight. Its height follows the original nosings.
    pitch = 6/19
    step = (3.50-.04*5.80)/20
    for row in range(10):
        begin = 5.80+2*row*pitch
        end = 11.695
        if begin >= end:
            break
        base = .232+row*2*step
        pos = begin
        while pos < end:
            nxt = pos+q.rng.uniform(.44,.77)
            if nxt > end-.325:
                nxt = end
            # The first block in each row steps under the exposed end tread.
            if pos == begin:
                nxt = min(end,begin+pitch)
            z = base+(step if pos==begin else 2*step)-.014
            r = q.rng.uniform(-3.079,-3.048)
            def at(x):
                return .04*x+.002 if row==0 else base-.01
            profile = [(pos,at(pos)),(nxt-.007,at(nxt-.007)),(nxt-.007,z),(pos,z)]
            q.solid(q.stone(row<2),[(-3.153,x,h) for x,h in profile],
                    [(r,x,h) for x,h in profile],.012)
            pos = nxt
    for i in range(19):
        s = 5.8+i*pitch
        z = .232+(i+1)*step
        q.block("Stone_Silver",-3.153,-3.023,s-.01,min(11.703,s+pitch-.012),
                z-.014,z+.036,.007)


def curb(q):
    # All caps sit inside the original 18 cm edge band. Keep the 6 m road clear.
    x = -2.04
    while x < 8.44:
        end = min(8.44,x+q.rng.uniform(.42,.91))
        if end > 8.22:
            end = 8.44
        y = q.rng.uniform(3.006,3.023)
        p = q.rng.uniform(.021,.055)
        footprint = [(y+p,x),(3.165,x),(3.174,end-.036),(3.15,end-.007),
                     (y+.019,end-.007),(y,end-.063),(y+.006,x+.076)]
        height = q.rng.uniform(.026,.05)
        lower = [(r,s,.04*s+.001) for r,s in footprint]
        upper = [(r,s,.04*s+height+(r-y)*.036) for r,s in footprint]
        q.solid(q.stone(True),lower,upper,.008)
        x = end


def cooperage(q):
    # Tapered, jointed oak staves and riveted hoops. Seat the head on the grade.
    r,s = 3.654,-.957
    rings = [(0,.269),(.155,.302),(.39,.324),(.626,.302),(.781,.269)]
    def point(a,d,z):
        x = s+d*sin(a)
        return (r+d*cos(a), x, .04*x+.002+z)

    def section(mat,a,b,lo,hi,thickness):
        def layer(z,d):
            return [point(a,d,z),point(b,d,z),point(b,d-thickness,z),point(a,d-thickness,z)]
        q.solid(mat,layer(*lo),layer(*hi),.0025)

    for i in range(22):
        a,b = tau*i/22,tau*(i+1)/22
        timber = q.rng.choice(["Wood_Oak","Wood_Oak","Wood_Faded","Wood_Claret"])
        for lo,hi in zip(rings,rings[1:]):
            section(timber,a+.003,b-.003,lo,hi,.022)
        for z,d in ((.05,.293),(.19,.321),(.591,.321),(.731,.293)):
            section("Iron_Oxide" if i%7==0 else "Iron_Forged",a,b,
                    (z-.021,d),(z+.021,d),.014)
            if i%3==0:
                mid = (a+b)/2
                q.rod("Brass_Worn",point(mid,d-.006,z),point(mid,d+.006,z),.009,sides=6)
    # Fit individual planks to the circular head.
    for i in range(9):
        a,b = -.245+i*.055, -.245+i*.055+.052
        def corners(u):
            w = (.248**2-u*u)**.5
            return [(r+u,x,.04*x+.739) for x in (s-w,s+w)]
        top = corners(a)+corners(b)[::-1]
        q.solid("Wood_Oak" if i%3 else "Wood_Faded",[(x,y,z-.025) for x,y,z in top],top,.003)
    q.rod("Wood_Claret",(r+.09,s,.04*s+.739),(r+.09,s,.04*s+.753),.031,sides=12)
