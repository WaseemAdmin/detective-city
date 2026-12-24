"""Glazed skeleton clock, open movement and watchmaker's inspection tray."""
from math import cos, sin, tau

from bench import OAK, RED, EDGE, GOLD, DARK, BRIGHT, GLASS


def wheel(q,r,s,h,d,teeth,phase):
    def radial(a,k,x=r):
        return (x,s+k*d*cos(a),h+k*d*sin(a))
    q.band(GOLD,r,s,h,.78*d,.92*d,.007,teeth*2)
    for i in range(teeth):
        a = phase+tau*i/teeth
        b = tau/teeth
        def tooth(x):
            return [radial(a+b*f,k,x) for f,k in ((-.32,.91),(-.19,1),(.19,1),(.32,.91))]
        q.solid(BRIGHT,tooth(r),tooth(r+.007))
    for i in range(5):
        a = phase+tau*i/5
        q.rod(GOLD,radial(a,.08,r+.003),radial(a,.82,r+.003),.0035,.0021,6)
    q.rod(DARK,(r-.007,s,h),(r+.03,s,h),.009,sides=16)
    q.rod(BRIGHT,(r-.011,s,h),(r-.007,s,h),.005,sides=10)


def dial(q,s,h):
    q.band(GOLD,5.201,s,h,.079,.119,.013,64)
    q.band(BRIGHT,5.198,s,h,.083,.114,.003,64)
    for i in range(60):
        a = tau*i/60
        def point(d):
            return (5.196,s+d*sin(a),h+d*cos(a))
        q.rod(DARK,point(.108),point(.089 if i%5==0 else .102),.0023 if i%5==0 else .001, sides=6)
    for r,a,d in ((5.189,-.97,.079),(5.182,1.14,.106)):
        def hand(k):
            return (r,s+k*sin(a),h+k*cos(a))
        q.rod(DARK,hand(-.028),hand(d),.005,.0015,8)
        q.rod(DARK,hand(.026),hand(.049),.007,.004,8)
    q.rod(BRIGHT,(5.173,s,h),(5.254,s,h),.009,sides=16)


def case(q,s):
    for dx in (-.127,.127):
        for r in (5.184,5.418):
            q.rod(GOLD,(r,s+dx,1.017),(r,s+dx,1.044),.018,.012,12)
    for h in (1.061,1.602):
        q.board(OAK,5.302,s,h,.31,.351,.034,.005)
        q.board(EDGE,5.302,s,h+.022,.301,.346,.01,.002)
        q.board(GOLD,5.302,s,h-.009,.315,.355,.006,.001)
    for dx in (-.152,.152):
        for r in (5.169,5.433):
            q.board(RED,r,s+dx,1.336,.027,.025,.497,.003)
            for z in (1.109,1.566):
                q.rod(GOLD,(r,s+dx,z-.018),(r,s+dx,z+.018),.019,.016,8)
        q.board(GLASS,5.301,s+dx,1.336,.233,.004,.495,.0006)
    q.board(GLASS,5.161,s,1.336,.004,.277,.495,.0006)
    for dx in (-.112,.112):
        q.rod(GOLD,(5.274,s+dx,1.088),(5.274,s+dx,1.425),.014,.009,12)
        q.rod(DARK,(5.274,s+dx,1.42),(5.274,s,1.529),.009)
        for h in (1.098,1.141,1.37):
            q.rod(BRIGHT,(5.274,s+dx,h),(5.274,s+dx,h+.013),.018,.015,12)
    q.rod(GOLD,(5.31,s,1.455),(5.31,s,1.179),.005)
    q.rod(BRIGHT,(5.297,s,1.173),(5.323,s,1.173),.054,.058,32)
    q.rod(GOLD,(5.29,s,1.173),(5.297,s,1.173),.042,.05,32)
    for dx,z,d,n in ((-.029,1.287,.065,32),(.053,1.343,.039,20),
                     (-.047,1.389,.041,20),(.01,1.431,.032,16)):
        wheel(q,5.244,s+dx,z,d,n,z)
    dial(q,s,1.444)


def tray(q,s):
    q.board(OAK,5.321,s,1.033,.344,.391,.032,.006)
    for side in (-1,1):
        q.board(RED,5.321,s+side*.186,1.08,.341,.017,.065)
        q.board(EDGE,5.321+side*.163,s,1.08,.017,.353,.065)
    # Revolving watch holder and a jeweller's loupe with a glass lens.
    q.rod(DARK,(5.31,s-.058,1.05),(5.31,s-.058,1.089),.066,.037,20)
    q.rod(GOLD,(5.31,s-.058,1.089),(5.31,s-.058,1.233),.009)
    q.rod(DARK,(5.235,s-.058,1.233),(5.319,s-.058,1.233),.011)
    q.band(BRIGHT,5.224,s-.058,1.233,.088,.099,.034)
    wheel(q,5.234,s-.058,1.233,.087,36,0)
    q.rod(DARK,(5.246,s+.103,1.05),(5.246,s+.103,1.121),.051,.032,24)
    q.rod(BRIGHT,(5.246,s+.103,1.121),(5.246,s+.103,1.13),.034,sides=24)
    q.rod(GLASS,(5.246,s+.103,1.13),(5.246,s+.103,1.135),.028,.024,24)


def display(q):
    case(q,2.77)
    tray(q,6.072)
