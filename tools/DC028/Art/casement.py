"""Joinery in world metres. Sill backs meet the existing pane at Y=501.8 cm."""
from math import cos,sin,pi


def shop(q):
    def rail(mat,x,y,z,w,d,h,b=.004):
        q.block(mat,y-d*.5,y+d*.5,x-w*.5,x+w*.5,z-h*.5,z+h*.5,b)
    # The doorway occupies X -25 to 125 cm. No added trim enters that interval.
    for x in (-.37,1.396,6.51):
        rail("Bole",x,4.802,1.533,.202,.253,2.967,.011)
        for u in (-.056,0,.056):
            rail("Rim",x+u,4.661,1.545,.037,.036,2.146)
        for z,w,d,h in ((.312,.226,.291,.352),(.49,.232,.321,.047),(2.628,.221,.332,.094),
                        (2.714,.235,.355,.071),(2.761,.237,.37,.025)):
            rail("Heartwood",x,4.791,z,w,d,h,.007)
        for z in (.361,2.625):
            q.rod("Brass",(4.612,x,z),(4.59,x,z),.044,.035,18)
    for i in range(4):
        x=2.2875+1.175*i
        rail("Bole",x,4.821,.612,1.161,.126,.623,.008)
        for side in (-1,1):
            c=x+side*.263
            rail("Heartwood",c,4.751,.627,.455,.027,.421)
            for s in (-1,1):
                rail("Rim",c+s*.216,4.731,.627,.025,.044,.429)
                rail("Rim",c,4.731,.627+s*.204,.426,.044,.024)
                for z in (.457,.796):
                    q.rod("Brass",(4.726,c+s*.181,z),(4.716,c+s*.181,z),.009,.008,8)
        for z,d,h in ((.323,.175,.094),(.885,.172,.051),(.956,.244,.082),(1.023,.278,.045)):
            rail("Bole" if h>.07 else "Rim",x,4.793,z,1.171,d,h,.007)
        rail("Brass",x,4.653,1.021,1.165,.013,.012,.002)
        for j in range(8):
            rail("Rim",x-.512+j*.146,4.696,2.721,.08,.105,.067)
        # Thin glazing bars divide the transom above the clock faces.
        rail("Heartwood",x,4.933,2.261,1.152,.136,.037)
        for dx in (-.27,.271):
            rail("Rim",x+dx,4.931,2.458,.018,.137,.371,.002)
        for z in (2.694,2.785):
            rail("Heartwood",x,4.751,z,1.175,.235,.044,.006)
        for j in (-1,1):
            rail("Bole",x+j*.546,4.907,1.852,.073,.207,1.628,.008)
            rail("Rim",x+j*.546,4.791,1.852,.047,.058,1.639,.006)
            rail("Brass",x+j*.546,4.764,1.852,.009,.012,1.633,.001)
    for z in (2.787,3.376):
        rail("Lead",3.926,4.711,z,5.345,.314,.047,.007)
    # Raised fanlight with a swept radial grille.
    rail("Bole",.5,4.759,2.736,1.671,.126,.546)
    rail("Sash",.5,4.665,2.741,1.457,.028,.358)
    for i in range(17):
        a,b=i*pi/17,(i+1)*pi/17
        def arc(t):
            return 4.634,.5+.715*cos(t),2.57+.343*sin(t)
        q.rod("Brass",arc(a),arc(b),.013)
        if i%2:
            q.rod("Rim",(4.631,.5,2.57),arc(a),.011)
    for z in (2.525,2.967):
        rail("Rim",.5,4.64,z,1.725,.203,.07,.009)
    # Match the surveyed slab across the apron and vary the bottom of each kickboard.
    for i in range(16):
        x=1.846875+.29375*i
        low=.04*x+.008
        rail("Reveal",x,4.771,(.312+low)*.5,.293,.156,.312-low,.006)
