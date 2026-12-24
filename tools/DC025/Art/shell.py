"""Front return, landing, hinged leaves and attached room. Local origin is (220,540,2)."""
from craft import OAK, RED, EDGE, GOLD, DARK, BRIGHT, WALL, lamp
from shop import rear, furniture

def shop(q):
    for i in range(40):
        y=12.5+i*25
        seam=(i*127)%412-205
        for a,b in ((-410,seam),(seam,410)):
            q.box(OAK,(a+b)/2,y,-2.5,b-a-.1,24.88,5,.24)
            for x in (a+3,b-3):
                q.disc(DARK,x,y,-.05,.34,.07,6)
    for side in (-1,1):
        q.box(WALL,side*410,500,174,20,1040,360)
        for i in range(21):
            q.box(RED,side*398,i*50,51,5,49.5,102)
            q.box(OAK,side*395,i*50,51,3,41,86)
        for z in (8,98,104,300,322):
            q.box(EDGE,side*393,500,z,9,1000,7)
        for i in range(6):
            q.box(OAK,side*388,200*i,172,18,18,344,.65)
    for i in range(6):
        q.box(OAK,0,200*i,331,800,19,28,.8)
    q.box(RED,0,500,355,840,1060,12)

    for x,w in ((-322.5,155),(-37.5,115),(380,40)):
        q.box(WALL,x,-10,175,w,20,350)
        q.trim(x,2,54,w-2,105)
    for x,w in ((-322.5,155),(152.5,495)):
        q.box(WALL,x,1010,175,w,20,350)
    q.box(WALL,-170,1000,294,150,20,112)
    for x in (-249,-91):
        q.box(OAK,x,1000,120,14,34,240)
        q.box(EDGE,x,1000,120,9,37,240)
    q.box(RED,-170,1000,243,188,32,14)
    q.box(EDGE,-170,1000,250,195,39,4)
    q.box(RED,196,-4,45,346,10,90)
    q.box(RED,196,-4,316,346,10,69)
    q.box(EDGE,196,0,284,350,13,6)
    entrance(q)
    rear(q)
    furniture(q)


def entrance(q):
    for i in range(6):
        x=-232.5+i*25
        q.box(OAK,x,-29,-2.61,24.87,61,5,.22)
    q.box(GOLD,-170,-59.6,.01,150,3,.16,.03)
    q.box(RED,-170,-25,293,172,54,106)
    for i in range(7):
        q.box(EDGE,-230+i*20,-52.7,274,1.9,3,44)
    for side in (-1,1):
        x=-170+side*82
        q.box(OAK,x,-30,120,14,60,240,.55)
        q.box(EDGE,x,-59,120,14,3,240)
        q.box(GOLD,x,-60.8,120,1,1,237)
        # Paired leaves folded back 90 degrees, outboard of the clear reveal.
        q.box(RED,x,39,119,5,75,237,.6)
        for z in (44,132,205):
            q.box(OAK,x-2.4*side,39,z,2,59,58)
            for s in (-1,1):
                q.box(EDGE,x-3*side,39,z+s*27,1.8,55,2)
                q.box(EDGE,x-3*side,39+s*27,z,1.8,2,55)
        for z in (16,114,221):
            q.pin(GOLD,(x,2,z),(x,2,z+9),1.25)
        q.box(GOLD,x-3*side,67,103,1.8,8,19)
        q.pin(BRIGHT,(x-4*side,67,107),(x-7*side,67,107),1.2,2.4)
    for z in (242,248,303):
        q.box(EDGE,-170,-57,z,175,12,5)
    q.box(OAK,-170,-29,241,150,58,2)
    q.box(RED,-170,3,249,185,10,18)
    q.box(EDGE,-170,5,259,194,15,4)
