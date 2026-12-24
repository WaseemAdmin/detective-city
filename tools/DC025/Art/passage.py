"""Shared-world blockers and actor placement in Unreal centimetres."""
import unreal as ue
import layout

ACTORS=layout.ACTORS
DELTA=(220,-1960,2)


def barriers():
    # Keep the existing room's fitted furniture volumes. The floor is sampled by MuirMode.
    solids=[(name,x+220,y-1960,z+2,w,d,h) for name,x,y,z,w,d,h in layout.SOLIDS
            if y>=2500]
    solids.extend([
        ("West end",-510,75,124,20,810,320),("East end",510,75,124,20,810,320),
        ("Innes kerb",0,-310,122,1010,20,300),("Freight",9,-206,62,222,140,130),
        ("Delivery",386,183,103,260,232,224),("Cooperage",-241,365,31,66,66,88),
        ("Reader",334,408,87,53,47,190),
        ("Low jamb",-272.5,510,156,495,60,320),("High jamb",385,510,156,520,60,320),
        ("Fanlight",50,510,292,150,60,100),
        ("Hinge left",-32,579,122,14,78,240),("Hinge right",132,579,122,14,78,240)])
    layout.SOLIDS[:]=solids
    layout.barriers()
    return solids


def move(a,dx,dy,dz):
    a.modify()
    if not a.set_actor_location(a.get_actor_location()+ue.Vector(dx,dy,dz),False,True):
        raise ValueError("Placement "+a.get_actor_label())


def distance_layer(a,p):
    # Recess the cross-street centre tenement, keeping both corners and the belfry.
    if not a.get_actor_label().startswith("UpperClose_"):
        return False
    if 5090<p.x<5900 and abs(p.y)<422:
        move(a,1550,0,62)
        return True
    if 5050<p.x<5060 and abs(p.y)<1 and a.get_actor_scale3d().x>8:
        scale=a.get_actor_scale3d()
        a.set_actor_scale3d(ue.Vector(scale.x+15.513,scale.y,scale.z))
        move(a,775,0,31)
    return False


def prepare():
    removed=[]
    moved=[]
    background=0
    nearby=[]
    for a in ACTORS.get_all_level_actors():
        label=a.get_actor_label()
        p=a.get_actor_location()
        if (label.startswith(("Muir collision ","GaslightClose cabinet","Rain outside Sutherland"))
            or (label.startswith("Sutherland light") and p.y<2500)):
            removed.append(label)
            if not ACTORS.destroy_actor(a):
                raise RuntimeError(label)
        elif label.startswith("Sutherland "):
            move(a,*DELTA)
            moved.append(label)
        elif distance_layer(a,p):
            background+=1
        elif -190<p.x<635 and 430<p.y<1550 and -20<p.z<350:
            nearby.append((label,round(p.x),round(p.y),round(p.z)))
    if len(moved)<7 or len(removed)<26:
        raise RuntimeError(f"Unexpected actor layout {moved} {len(removed)}")
    for x in (237,448,587):
        layout.point(x,513,233,910,211,2470,10)
    layout.point(52,576,216,1200,266,2850,23)
    layout.point(1840,-294,348,4300,665,2640,21)
    layout.point(2820,343,374,4800,618,2500,17)
    layout.point(4070,-305,412,3850,613,2670,14)
    return dict(removed=removed,moved=moved,cross_street=background,nearby=nearby,solids=barriers())
