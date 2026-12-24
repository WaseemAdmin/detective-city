"""Fit the wool back and the additional cloth layers to the posed DC020 model."""
import numpy as np

from contacts import lead, rotation, tree


def subdivide(p,n,uv,f,region):
    # Only refine closed garment islands. Keep the existing texture seams.
    selected = region[f]
    if (selected.any(1)!=selected.all(1)).any():
        raise ValueError("Incomplete garment")
    a,b,c = f[selected.all(1)].T
    edges = np.stack(([a,b],[b,c],[c,a]),axis=1).reshape(2,-1).T
    unique,index = np.unique(np.sort(edges,axis=1),axis=0,return_inverse=True)
    ab,bc,ca = index.reshape(3,-1)+len(p)
    def split(attr):
        return np.vstack((attr,attr[unique].mean(1)))
    faces = np.vstack((f[~selected.any(1)],np.stack(
        ([a,ab,ca],[ab,b,bc],[ca,bc,c],[ab,bc,ca]),axis=1).reshape(3,-1).T))
    return split(p),split(n),split(uv),faces


def drape(p):
    x,y,z = lead(p).T
    # Gravity folds below the cinched waist. The breeze turns only the skirt.
    fall = np.clip((1.02-z)/.51,0,1)
    angle = np.arctan2(y-.012,x+.073)
    crease = np.cos(12*angle+z*2.7)+.42*np.sin(19*angle-z*3.1)
    loose = .013*fall*crease
    bend = np.cos(38*z+14*y+4*x)*np.exp(-((z-1.10)/.16)**2)
    x = x-.044*fall**2+loose*np.cos(angle)+.006*bend
    y = y-.021*fall**2+loose*np.sin(angle)
    z = z+fall**2*(.016*np.cos(5*angle)-.028*y)
    return np.column_stack((np.column_stack((x,y))@rotation(7)-[1.65,.47],z-.07305))


def shape(p,n,mask,fn):
    # Transform the source shading normals by the local inverse transpose.
    q = p[mask]
    jac = np.stack([(fn(q+d)-fn(q-d))/.00002 for d in np.eye(3)*.00001],axis=1)
    if np.min(np.linalg.det(jac))<.25:
        raise ValueError("Fold reverses the cloth")
    n[mask] = np.linalg.solve(jac,n[mask,:,None])[:,:,0]
    p[mask] = fn(q)


def cut_coat(p,n,uv,f):
    # Two UV islands form one coat back on the pinned WatchDetective export.
    idx = np.arange(len(p))
    body = ((idx>=1699)&(idx<2143))|((idx>=3842)&(idx<4286))
    for _ in range(2):
        p,n,uv,f = subdivide(p,n,uv,f,body)
        body = np.r_[body,np.ones(len(p)-len(body),bool)]
    shape(p,n,body,drape)
    return (p,n,uv,f),tree(lead(p),f[body[f].all(1)])


def resident(p):
    # A heavier hem and different crease spacing on each pedestrian.
    x,y,z = p.T
    owner = np.where(x<3,0,np.where(x<6.75,1,2))
    cx,cy,bottom = np.array([[1.225,4.056,.51],[6.414,-1.51,.867],[7.09,-1.145,.991]])[owner].T
    angle = np.arctan2(y-cy,x-cx)
    weight = np.clip(1-(z-bottom)/.395,0,1)
    fold = weight*(.015+.012*np.sin(10*angle+z*3))
    return np.column_stack((x+fold*np.cos(angle),y+fold*np.sin(angle),z+weight*.012*np.cos(5*angle)))


def cut_residents(p,n,uv,f):
    # Identify the three complete 408-vertex torso islands by shared edges.
    vertices,inv = np.unique(p.round(5),axis=0,return_inverse=True)
    labels = np.arange(len(vertices))
    joined = inv.reshape(-1)[f]
    while True:
        prev = labels.copy()
        np.minimum.at(labels,joined,labels[joined].min(1)[:,None])
        labels = labels[labels]
        if np.array_equal(prev,labels):
            break
    labels = labels[inv.reshape(-1)]
    body = np.bincount(labels)[labels]==408
    if body.sum()!=1224:
        raise ValueError("Unexpected resident garment count")
    p,n,uv,f = subdivide(p,n,uv,f,body)
    shape(p,n,np.r_[body,np.ones(len(p)-len(body),bool)],resident)
    return p,n,uv,f


def tailoring(q,back):
    # Fold-over shoulder yoke, centre vent and horn fastening below the strap.
    def front(y,h,extra=.004):
        hit = back.ray_cast((-.6,y,h),(1,0,0),.7)[0]
        if hit is None:
            raise ValueError(f"Outside the coat at {y},{h}")
        return (hit.x-extra,y,h)

    def strip(mat,path,depth):
        for i in range(len(path)-1):
            edge = [*path[i],*path[i+1][::-1]]
            q.solid(mat,edge,[(x+depth,y,z) for x,y,z in edge])

    rows = []
    for z in np.linspace(1.256,1.432,10):
        t = (z-1.256)/.176
        rows.append([front(.022+a*(.148-.057*t),z+.033*a*a*(1-t),.009-.005*t)
                     for a in np.linspace(-1,1,29)])
    for a,b in zip(rows,rows[1:]):
        strip("Wool",list(zip(a,b)),.011)
    for a,b in zip(rows[0],rows[0][1:]):
        q.rod("Welt",a,b,.0026,sides=6)
    for y in (-.063,.092):
        x,_,h = front(y,1.045,.019)
        q.rod("Horn",(x+.018,y,h),(x-.002,y,h),.013,.011,14)
        q.rod("Stud",(x-.002,y,h),(x-.004,y,h),.004,sides=8)
    vent = []
    for h in np.linspace(.523,.995,28):
        y = .023-.04*(1-h)
        vent.append([front(y,h,.006),front(y+.022,h,.002)])
    strip("Wool",vent,.009)
    for a,b in zip(vent,vent[1:]):
        q.rod("Welt",a[0],b[0],.0018,sides=6)
