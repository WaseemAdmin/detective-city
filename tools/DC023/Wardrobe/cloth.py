"""Blender drafting primitives. Each named part keeps its own editable shell."""
from math import cos, sin, tau

import bpy
import bmesh
from mathutils import Vector


class Workroom:
    def __init__(self,materials):
        self.materials = materials
        self.parts = []

    def solid(self,name,finish,points,faces,uvs=None):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([Vector(p)*.01 for p in points],[],faces)
        if mesh.validate():
            raise ValueError(f"Unexpected geometry repair in {name}")
        layer = mesh.uv_layers.new(name="CutMetres")
        for face in mesh.polygons:
            face.use_smooth = uvs is not None
            coords = uvs[face.index] if uvs else None
            if not coords:
                # Cut edges and hardware use a planar metric frame.
                u = (mesh.vertices[face.vertices[1]].co-mesh.vertices[face.vertices[0]].co).normalized()
                v = face.normal.cross(u)
                coords = [(mesh.vertices[i].co.dot(u),mesh.vertices[i].co.dot(v)) for i in face.vertices]
                face.use_smooth = False
            for idx,uv in zip(face.loop_indices,coords):
                layer.uv[idx].vector = uv
        bm = bmesh.new()
        try:
            bm.from_mesh(mesh)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            if not all(e.is_contiguous for e in bm.edges) or bm.calc_volume(signed=True)<=0:
                raise ValueError(f"Open or reversed {name}")
            bm.to_mesh(mesh)
        finally:
            bm.free()
        mesh.materials.append(self.materials[finish])
        obj = bpy.data.objects.new(name,mesh)
        bpy.context.scene.collection.objects.link(obj)
        self.parts.append(obj)
        return obj

    def sheet(self,name,finish,rows,mm,wrap=False,omit=None):
        """Offset both skins along the cut surface and stitch every free edge."""
        n = len(rows[0])
        if not all(len(row)==n for row in rows):
            raise ValueError(name)
        p = [Vector(v) for row in rows for v in row]
        normals = [Vector((0,0,0)) for _ in p]
        panels,uvs,rim = [],[],set()
        height = 0
        for j in range(len(rows)-1):
            length = 0
            rise = sum((p[j*n+i]-p[j*n+n+i]).length for i in range(n))/(100*n)
            for i in range(n if wrap else n-1):
                a,b = j*n+i,j*n+(i+1)%n
                width = ((p[b]-p[a]).length+(p[b+n]-p[a+n]).length)/200
                if not omit or not omit(j,i):
                    quad = (a,b,b+n,a+n)
                    normal = (p[b+n]-p[a]).cross(p[a+n]-p[b]).normalized()
                    for x,y in zip(quad,quad[1:]+quad[:1]):
                        normals[x] += normal
                        if (y,x) in rim:
                            rim.remove((y,x))
                        else:
                            rim.add((x,y))
                    panels.append(quad)
                    uvs.append([(length,height),(length+width,height),
                                (length+width,height+rise),(length,height+rise)])
                length += width
            height += rise
        used = sorted({i for face in panels for i in face})
        ids = {x:i for i,x in enumerate(used)}
        k = len(ids)
        points = [p[i]+normals[i].normalized()*s*mm/20 for s in (-1,1) for i in used]
        # A twisted quad can choose opposite diagonals on its two skins.
        # Pair the triangulation explicitly before closing the rim.
        cuts = ((0,1,2),(0,2,3))
        faces = [tuple(ids[face[i]] for i in cut) for face in panels for cut in cuts]
        uvs = [[row[i] for i in cut] for row in uvs for cut in cuts]
        faces += [tuple(i+k for i in reversed(face)) for face in faces]
        faces += [(ids[a],ids[a]+k,ids[b]+k,ids[b]) for a,b in sorted(rim)]
        uv = uvs+[row[::-1] for row in uvs]+[None]*len(rim)
        obj = self.solid(name,finish,points,faces,uv)
        obj["thickness_mm"] = mm
        obj["skin_vertices"] = k
        return obj

    def cord(self,name,finish,path,radius,sides=8):
        """Swept piping, binding, welt, lace or cast metal wire."""
        path = list(map(Vector,path))
        cyclic = path[0]==path[-1]
        if cyclic:
            path.pop()
        p,faces = [],[]
        u = None
        for i,v in enumerate(path):
            delta = (path[(i+1)%len(path)]-path[i-1] if cyclic else
                     path[min(i+1,len(path)-1)]-path[max(0,i-1)])
            axis = delta.normalized()
            if u is None:
                u = axis.orthogonal()
            else:
                # Transport the section around corners without collapsing a ring.
                u = previous.rotation_difference(axis) @ u
            u = (u-axis*axis.dot(u)).normalized()
            previous = axis
            w = axis.cross(u)
            for j in range(sides):
                a = tau*j/sides
                p.append(v+radius*(u*cos(a)+w*sin(a)))
                if i:
                    c,d = i*sides+j,i*sides+(j+1)%sides
                    faces.append((c-sides,d-sides,d,c))
        if cyclic:
            k = len(p)-sides
            shift = min(range(sides),key=lambda j:sum((p[k+i]-p[(i+j)%sides]).length_squared
                                                     for i in range(sides)))
            for i in range(sides):
                faces.append((k+i,k+(i+1)%sides,(i+shift+1)%sides,(i+shift)%sides))
        else:
            faces += [tuple(reversed(range(sides))),tuple(range(len(p)-sides,len(p)))]
        return self.solid(name,finish,p,faces)

    def button(self,name,v,axis,r,finish="Horn"):
        axis = Vector(axis).normalized()
        v = Vector(v)
        self.cord(name,finish,[v-.23*axis,v+.22*axis],r,20)
        self.cord(name+" stud","Brass",[v+.21*axis,v+.32*axis],r*.23,10)
