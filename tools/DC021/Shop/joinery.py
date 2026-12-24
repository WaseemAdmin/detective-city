"""Layer the casement without disturbing the inherited glass or brass pulls."""
from bench import OAK, RED, EDGE, GOLD, BRIGHT, DARK


def field(q,s):
    # Two hand-planed raised panels flank each original drawer pull.
    for sign in (-1,1):
        x = s+.265*sign
        def rectangle(r,w,h):
            return [(r,x+i*w,.70+j*h) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        q.solid(RED,rectangle(4.938,.191,.167),rectangle(4.901,.171,.143),.005)
        q.board(OAK,4.897,x,.70,.012,.334,.278)
        for side in (-1,1):
            q.board(EDGE,4.898,x+side*.176,.70,.011,.009,.292,.002)
            q.board(RED,4.868,x+side*.205,.70,.021,.041,.354,.004)
            q.board(RED,4.878,x,.70+side*.161,.023,.378,.037,.005)
            q.board(EDGE,4.865,x,.70+side*.146,.009,.372,.006,.001)
    for z in (.484,.918):
        q.board(OAK,4.848,s,z,.079,1.169,.043,.007)
        q.board(EDGE,4.804,s,z+.009,.012,1.165,.013,.002)
    for sign in (-1,1):
        q.board(RED,4.857,s+sign*.512,.7,.058,.068,.386,.004)


def stile(q,s):
    # Fluted cover with pegged shoulder blocks and a turned brass rosette.
    q.board(RED,4.838,s,1.73,.064,.097,1.138,.006)
    for side in (-1,1):
        q.board(OAK,4.8,s+side*.037,1.73,.026,.021,1.134,.003)
        q.rod(EDGE,(4.787,s+side*.027,1.164),(4.787,s+side*.027,2.296),.005)
    for z in (1.113,2.344):
        q.board(RED,4.779,s,z,.056,.117,.092,.008)
        q.rod(GOLD,(4.751,s,z),(4.743,s,z),.033,.029,16)
        q.rod(DARK,(4.743,s,z),(4.739,s,z),.022,sides=16)
        q.rod(BRIGHT,(4.739,s,z),(4.731,s,z),.016,.009,8)
        for sign in (-1,1):
            q.rod(EDGE,(4.752,s+.043*sign,z),(4.749,s+.043*sign,z),.005)


def returns(q):
    # Depth is visible through the original 5.018 m pane at grazing angles.
    for s in (1.756,6.344):
        for j in range(5):
            q.board(OAK if j%2 else RED,5.133+j*.106,s,1.873,.103,.039,1.705,.004)
        for h in (1.086,1.912,2.605):
            q.board(EDGE,5.346,s+(.026 if s<4 else -.026),h,.525,.015,.038)
    for r,z,d,h,mat in ((5.549,2.588,.123,.064,RED),(5.509,2.633,.202,.026,EDGE),
                        (5.499,2.673,.216,.051,OAK),(5.492,2.708,.225,.017,RED)):
        q.board(mat,r,4.05,z,d,4.549,h,.005)
    for i in range(43):
        q.board(OAK,5.469,1.866+i*.104,2.585,.034,.054,.061,.005)
    q.board(GOLD,5.475,4.05,2.553,.029,4.512,.009,.002)
    q.board(OAK,5.34,3.194,2.705,.16,.135,.03,.004)


def joinery(q):
    for i in range(4):
        field(q,2.2875+i*1.175)
    # Leave the near jamb recessed or it masks the first dial at hero yaw.
    for i in range(1,5):
        stile(q,1.7+i*1.175)
    returns(q)
