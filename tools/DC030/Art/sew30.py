"""Join the paired armhole seams while keeping their UV islands and skin weights."""
import bmesh
import numpy as np


def weld(mesh,parts,sleeve_sizes):
    offsets=np.cumsum([0]+[len(p.rest) for p in parts])
    panels=[i for i,p in enumerate(parts) if p.name=="Greatcoat panel"]
    sleeves=[i for i,p in enumerate(parts) if p.name=="Greatcoat sleeve"]
    deltas=[]
    bm=bmesh.new()
    try:
        bm.from_mesh(mesh)
        bm.verts.ensure_lookup_table()
        pairs={}
        caps=[]
        for i,j in zip(panels,sleeves,strict=True):
            p,s=parts[i],parts[j]
            n=sleeve_sizes[j]
            edge=list(range(44))+list(range(n,n+44))
            source=s.rest[edge]
            delta=np.linalg.norm(source[:,None,:]-p.rest[None,:,:],axis=2)
            matches=delta.argmin(axis=1)
            err=float(delta[np.arange(len(edge)),matches].max())
            if err>.00001 or len(set(matches))!=88:
                raise ValueError(f"Sleeve seam: {err} cm")
            deltas.append(err)
            target={bm.verts[offsets[i]+k] for k in matches}
            sleeve={bm.verts[offsets[j]+k] for k in edge}
            for sk,pk in zip(edge,matches,strict=True):
                pairs[bm.verts[offsets[j]+sk]]=bm.verts[offsets[i]+pk]
            for f in bm.faces:
                if set(f.verts)<=target or set(f.verts)<=sleeve:
                    caps.append(f)
        if len(pairs)!=176 or len(caps)!=176:
            raise ValueError(f"Unexpected seam rims {len(pairs)} / {len(caps)}")
        bmesh.ops.delete(bm,geom=caps,context="FACES_ONLY")
        bmesh.ops.weld_verts(bm,targetmap=pairs)
        # Clear any rim cross-edges left by removing the paired wall faces.
        bmesh.ops.delete(bm,geom=[e for e in bm.edges if not e.link_faces],context="EDGES")
        if any(not e.is_manifold for e in bm.edges):
            raise ValueError("Open shell after stitching")
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(mesh)
    finally:
        bm.free()
    mesh.update()
    return dict(joined_vertices=len(pairs),matched_cm=deltas)
