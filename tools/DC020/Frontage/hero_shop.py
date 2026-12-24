"""Original scroll bracket, mouldings and suspended watches for GaslightClose."""
from math import cos, sin, tau

from shop_display import arc


IRON, GOLD, EDGE = "Iron_Forged", "Brass_Worn", "Brass_Bright"
OAK, GREEN = "Wood_Oak", "Wood_Verdigris"


def bracket(q):
    # Work forward of the short existing stay, above the dial and fascia letters.
    # The return shoe beds against the projecting top cornice.
    s = 1.316
    q.block(IRON, 4.585,4.639,s-.074,s+.074,3.575,3.934,.012)
    for z in (3.616,3.873):
        q.rod(GOLD,(4.586,s,z),(4.551,s,z),.032,.024,6)
    q.rod(IRON,(3.436,s,3.554),(4.585,s,3.554),.027,sides=12)
    q.rod(GOLD,(3.438,s-.024,3.554),(4.544,s-.024,3.554),.007)
    # Two saddles reach back to the old cross-arm.
    for r in (3.871,4.418):
        q.rod(IRON,(r,s,3.554),(r,1.472,3.517),.022)
        q.rod(EDGE,(r,s-.044,3.554),(r,s+.027,3.554),.023)

    def curl(x,z,radius,sign):
        for i in range(33):
            f = i/32
            a = -tau/4 + sign*f*tau*1.50
            d = radius * (1-.86*f)
            p = (x+d*cos(a),s,z+d*sin(a))
            if i:
                q.rod(IRON,last,p,.021-.012*f,sides=7)
            last = p
        q.rod(GOLD,(p[0],s-.023,p[2]),(p[0],s+.022,p[2]),.019)

    curl(3.661,3.68,.125,1)
    curl(3.97,3.721,.167,-1)
    curl(4.278,3.705,.151,1)
    curl(4.491,3.644,.090,-1)
    for i in range(18):
        t = i/17
        p = (3.425+1.16*t,s,3.555+.353*(1-(1-t)**3))
        if i:
            q.rod(IRON,last,p,.019)
        last = p
    for sign in (-1,1):
        q.rod(GOLD,(3.436,s,3.554),(3.436,s,3.554+sign*.057),.044,.018)
    q.rod(IRON,(3.442,s,3.554),(3.288,s,3.554),.046,.004)
    # Small suspended brass terminal below the projecting tip.
    q.rod(IRON,(3.436,s,3.497),(3.436,s,3.393),.011)
    q.rod(GOLD,(3.436,s,3.393),(3.436,s,3.345),.016,.046)
    q.rod(GOLD,(3.436,s,3.345),(3.436,s,3.279),.046,.006)


def mouldings(f):
    q = f.q
    for bay in range(4):
        s = 2.2875+1.175*bay
        # Deep ogee sill, with a bright line above the shadow cut.
        for material,r,z,d,h in ((OAK,4.853,.968,.14,.05),(GREEN,4.837,1.029,.164,.069),
                                  (GOLD,4.749,1.05,.014,.012)):
            f.plate(material,s,r,z,1.172,d,h,.004)
        for sign in (-1,1):
            f.plate(OAK,s+.471*sign,4.914,.70,.033,.052,.365)
            f.plate("Wood_Faded",s,4.91,.7+.189*sign,.961,.046,.026,.004)
        # Fanlight fans sit in front of the existing transom, never over the clocks.
        for offset in (-.35,0,.35):
            arc(q,GOLD,(4.898,s+offset,2.489),.153,.008,0,tau/2,12)
            for a in (tau/8,tau/4,3*tau/8):
                q.rod(GOLD,(4.898,s+offset,2.489),
                      (4.898,s+offset+.153*cos(a),2.489+.153*sin(a)),.005)
        f.plate(GREEN,s,4.887,2.434,1.171,.058,.068)
        f.plate(GOLD,s,4.851,2.448,1.173,.016,.012,.002)
    for i in range(5):
        s = 1.7+1.175*i
        for offset in (-.031,.031):
            f.plate(GREEN,s+offset,4.898,1.731,.031,.051,1.337,.005)
        f.plate(GOLD,s,4.901,1.731,.014,.031,1.337,.003)
        for z in (1.107,2.351):
            f.plate(OAK,s,4.865,z,.115,.084,.085)
            f.plate(GOLD,s,4.818,z,.115,.016,.014,.003)
    for s in (1.43,6.70):
        f.plate(OAK,s,4.825,1.619,.34,.087,2.15,.011)
        for j in range(-2,3):
            x = s + .058*j
            f.bar(GREEN,(4.78,x,.59),(4.78,x,2.646),.027,sides=12)
        for z in (.588,2.641):
            f.plate(GREEN,s,4.788,z,.387,.136,.092)
            f.plate(GOLD,s,4.713,z,.382,.018,.02,.004)


def suspended_watches(q):
    # The first-case brass, existing lamps and the new chains occupy separate bays.
    for s,h,radius in ((2.67,1.98,.092),(3.675,2.073,.081),(4.883,1.922,.097),
                       (5.107,2.046,.075),(6.166,1.872,.102)):
        r = 5.103
        q.rod(GOLD,(r,s,h+radius+.045),(r,s,2.727),.004,sides=6)
        arc(q,GOLD,(r,s,h+radius+.023),.024,.005,0,tau,12)
        q.rod(GOLD,(r-.02,s,h),(r+.018,s,h),radius,sides=32)
        q.rod(EDGE,(r-.026,s,h),(r-.02,s,h),radius*.89,sides=32)
        for j in range(12):
            a = j*tau/12
            u,v = radius*sin(a),radius*cos(a)
            q.rod(IRON,(r-.03,s+.69*u,h+.69*v),(r-.03,s+.81*u,h+.81*v),.003,sides=6)
        for a in (s,2*s):
            q.rod(IRON,(r-.034,s,h),(r-.034,s+.63*radius*sin(a),h+.63*radius*cos(a)),
                  .004,.002,sides=6)
        q.rod(GOLD,(r-.044,s,h),(r-.028,s,h),.009)


def shop(f):
    bracket(f.q)
    mouldings(f)
    suspended_watches(f.q)
