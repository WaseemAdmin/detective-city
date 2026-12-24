"""Case fittings, a handled carriage clock and a watchmaker's bench behind the glass."""
from math import cos, sin, tau

BRASS, GOLD, DARK = "Brass_Worn", "Brass_Bright", "Iron_Forged"


def arc(q, name, centre, radius, gauge, first, last, steps, across=False):
    r,s,h = centre
    for i in range(steps+1):
        a = first+(last-first)*i/steps
        x = radius*cos(a)
        p = (r+x,s,h+radius*sin(a)) if across else (r,s+x,h+radius*sin(a))
        if i:
            q.rod(name, prev, p, gauge, sides=6)
        prev = p


def mount(q, s):
    # Each inherited clock has a 55 cm oak case and a 47 cm chapter ring.
    arc(q,GOLD,(5.146,s,1.602),.223,.008,0,tau,28)
    for sign in (-1,1):
        x = s+sign*.243
        q.rod(BRASS,(5.213,x,1.144),(5.213,x,1.464),.019)
        for z in (1.144,1.412):
            q.rod(GOLD,(5.213,x,z),(5.213,x,z+.043),.029,.023)
    q.rod(BRASS,(5.215,s,1.225),(5.215,s,1.363),.01)
    q.rod(GOLD,(5.184,s,1.225),(5.222,s,1.225),.066,sides=20)
    q.rod(BRASS,(5.175,s,1.225),(5.184,s,1.225),.044,.053,20)
    q.rod(BRASS,(5.32,s,1.917),(5.32,s,1.956),.048,.023)
    q.rod(GOLD,(5.32,s,1.956),(5.32,s,2.025),.04,.008)


def carriage_clock(q):
    s,h = 3.28,1.665
    # Span the red pocket-watch case without covering its dial.
    for sign in (-1,1):
        x = s+sign*.262
        q.block("Wood_Oak",5.205,5.575,x-.024,x+.024,1.017,1.342)
    q.block("Wood_Faded",5.164,5.61,2.976,3.588,1.342,1.387)
    q.block("Wood_Claret",5.267,5.482,s-.18,s+.18,1.432,1.891)
    for z in (1.387,1.891):
        q.block(BRASS,5.185,5.526,s-.209,s+.209,z,z+.045,.009)
    for sign in (-1,1):
        x = s+sign*.187
        q.rod(GOLD,(5.221,x,1.432),(5.221,x,1.891),.018)
    for r, radius, name in ((5.236,.167,BRASS),(5.217,.156,GOLD),(5.198,.138,DARK)):
        q.rod(name,(r,s,h),(r+.019,s,h),radius,sides=32)
    arc(q,BRASS,(5.36,s,1.936),.099,.014,0,tau/2,14)
    for i in range(12):
        a = i*tau/12
        q.rod(GOLD,(5.19,s+.121*sin(a),h+.121*cos(a)),
              (5.19,s+.098*sin(a),h+.098*cos(a)),.007)
    for x,z in ((.079,.057),(-.079,.032)):
        q.rod(GOLD,(5.176,s,h),(5.176,s+x,h+z),.011,.005)
    q.rod(BRASS,(5.162,s,h),(5.198,s,h),.017)


def tools(q):
    # A gear wheel in a low brass stand flanked by turned tool handles.
    s,h = 4.723,1.412
    q.block("Wood_Oak",5.13,5.61,4.442,5.021,1.017,1.099)
    q.rod(BRASS,(5.397,s,1.099),(5.397,s,h),.023)
    q.rod(GOLD,(5.219,s,h),(5.425,s,h),.034)
    arc(q,BRASS,(5.26,s,h),.185,.018,0,tau,30)
    for i in range(24):
        a = i*tau/24
        def spoke(radius):
            return (5.26,s+radius*cos(a),h+radius*sin(a))
        q.rod(GOLD,spoke(.19),spoke(.218),.012,sides=6)
        if i%4 == 0:
            q.rod(BRASS,spoke(.02),spoke(.177),.011,sides=6)
    for i in range(4):
        start = (5.199,4.53+i*.108,1.121)
        q.rod("Wood_Faded",start,(5.199,4.598+i*.108,1.121),.022,.014)
        q.rod(GOLD,(5.199,4.598+i*.108,1.121),(5.199,4.634+i*.108,1.121),.006)


def fit_shop(q):
    for s in (2.22,3.96,5.47):
        mount(q,s)
    carriage_clock(q)
    tools(q)
    # Filigree beneath the projecting iron sign arm, outside the shop lettering.
    for r,h,radius in ((4.43,3.37,.063),(4.57,3.339,.094),(4.674,3.258,.044)):
        arc(q,DARK,(r,1.449,h),radius,.014,0,tau,18,True)
        q.rod(BRASS,(r,1.43,h+radius),(r,1.475,h+radius),.019)
    q.rod(DARK,(4.372,1.449,3.426),(4.703,1.449,3.196),.017)
    q.rod(DARK,(4.372,1.449,3.438),(4.782,1.449,3.438),.017)
