"""Suspended six-light brass gas lantern with tapered glazing and pierced cap."""
from math import cos, sin, tau

from bench import DARK, GOLD, BRIGHT, GLASS, LIGHT

R,S,Z = 5.322,3.194,2.214


def turned(q,mat,profile,sides=24):
    for (a,d),(b,e) in zip(profile,profile[1:]):
        q.rod(mat,(R,S,Z+a),(R,S,Z+b),d,e,sides)


def cage(q):
    def point(a,d,h):
        return (R+d*cos(a),S+d*sin(a),Z+h)
    for i in range(6):
        a,b = (i-.5)*tau/6,(i+.5)*tau/6
        def sheet(h,d):
            return [point(x,d+offset,h) for x,offset in
                    ((a,0),(b,0),(b,-.004),(a,-.004))]
        q.solid(GLASS,sheet(-.094,.081),sheet(.108,.129),.00065)
        q.rod(DARK,point(a,.081,-.096),point(a,.129,.11),.006,.008,8)
        q.rod(BRIGHT,point(a,.081,-.103),point(a,.081,-.089),.009,sides=8)
        q.rod(GOLD,point(a,.131,.115),point(a,.049,.202),.004,sides=8)
        for h,d in ((.108,.129),(-.094,.081),(.080,.123)):
            q.rod(GOLD,point(a,d,h),point(b,d,h),.005,sides=8)


def lantern(q):
    cage(q)
    turned(q,GOLD,[(-.158,.006),(-.139,.027),(-.129,.018),(-.11,.073),(-.105,.091),
                   (-.094,.091)],12)
    turned(q,DARK,[(-.094,.041),(-.083,.042),(-.074,.023),(-.053,.019)])
    turned(q,LIGHT,[(-.053,.018),(-.037,.034),(.004,.038),(.051,.024),(.065,.012)])
    turned(q,BRIGHT,[(.108,.14),(.115,.145),(.124,.143)],12)
    turned(q,DARK,[(.124,.142),(.141,.105),(.171,.066),(.198,.049)],24)
    for i in range(12):
        a = i*tau/12
        x,y = R+.044*cos(a),S+.044*sin(a)
        q.rod(GOLD,(x,y,Z+.198),(x,y,Z+.233),.006)
    turned(q,GOLD,[(.233,.063),(.241,.063),(.248,.038),(.263,.019),(.273,.024)])
    turned(q,DARK,[(.273,.014),(.456,.009),(.465,.044),(.475,.047)])
    for h in (.291,.317,.44):
        turned(q,BRIGHT,[(h,.015),(h+.009,.016)])
