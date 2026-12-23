using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering;

namespace DetectiveCity
{
    // One glTF mesh, one indexed primitive per finish, with coordinates already in world space.
    internal sealed class BellGlb
    {
        readonly MemoryStream data = new();
        readonly List<string> views=new(),accessors=new(),materials=new(),images=new(),textures=new();
        readonly List<Batch> batches=new();
        static string Json(FormattableString value) => FormattableString.Invariant(value);
        static string XYZ(Vector3 p) => Json($"[{p.x:R},{p.y:R},{p.z:R}]");

        int View(byte[] bytes)
        {
            views.Add($"{{\"buffer\":0,\"byteOffset\":{data.Length},\"byteLength\":{bytes.Length}}}");
            data.Write(bytes,0,bytes.Length);
            while (data.Length%4!=0) data.WriteByte(0);
            return views.Count-1;
        }

        public int AddImage(byte[] png)
        {
            images.Add($"{{\"bufferView\":{View(png)},\"mimeType\":\"image/png\"}}");
            textures.Add($"{{\"source\":{images.Count-1}}}");
            return textures.Count-1;
        }

        public int AddMaterial(Material plain,Color c,float metal,float rough,int map)
        {
            batches.Add(new Batch(plain));
            string tex=map<0 ? "" : $",\"baseColorTexture\":{{\"index\":{map}}}";
            var pbr=Json($"\"baseColorFactor\":[{Mathf.Clamp01(c.r):R},{Mathf.Clamp01(c.g):R},{Mathf.Clamp01(c.b):R},1],\"metallicFactor\":{metal:R},\"roughnessFactor\":{rough:R}");
            materials.Add($"{{\"name\":\"{plain.name}\",\"doubleSided\":true,\"pbrMetallicRoughness\":{{{pbr}{tex}}}}}");
            return materials.Count-1;
        }

        public void Add(MeshRenderer item,Mesh mesh,int sub,int id,Material source) =>
            batches[id].Append(item.localToWorldMatrix,mesh,sub,source);

        int Access(Array values,int count,int width,string type,string bounds="")
        {
            byte[] bytes=new byte[values.Length*4];
            Buffer.BlockCopy(values,0,bytes,0,bytes.Length);
            int component=width==1 ? 5125 : 5126;
            accessors.Add($"{{\"bufferView\":{View(bytes)},\"componentType\":{component},\"count\":{count},\"type\":\"{type}\"{bounds}}}");
            return accessors.Count-1;
        }

        public int Write(string dir,Transform parent,out Vector3 minimum,out Vector3 maximum)
        {
            var parts=new List<string>();
            var bounds=new Bounds();
            int count=0;
            for (int i=0;i<batches.Count;i++)
            {
                var batch=batches[i];
                Mesh mesh=batch.Place(parent);
                if (i==0) bounds=mesh.bounds;
                else bounds.Encapsulate(mesh.bounds);
                parts.Add(batch.Encode(this,i));
                count+=batch.indices.Count/3;
            }
            if (count==0) throw new InvalidOperationException("Empty capture");
            minimum=bounds.min; maximum=bounds.max;
            string ListOf(List<string> list) => "["+string.Join(",",list)+"]";
            string root="{\"asset\":{\"version\":\"2.0\"},\"scene\":0,\"scenes\":[{\"nodes\":[0]}],"+
                "\"nodes\":[{\"mesh\":0,\"name\":\"Workshop\"}],\"meshes\":[{\"name\":\"Workshop\",\"primitives\":"+
                ListOf(parts)+"}],\"materials\":"+ListOf(materials)+",\"images\":"+ListOf(images)+
                ",\"textures\":"+ListOf(textures)+",\"accessors\":"+ListOf(accessors)+
                ",\"bufferViews\":"+ListOf(views)+",\"buffers\":[{\"byteLength\":"+data.Length+"}]}";
            byte[] json=Encoding.UTF8.GetBytes(root.PadRight((root.Length+3)&~3));
            using var binary=new BinaryWriter(File.Create(Path.Combine(dir,"Workshop.glb")));
            binary.Write(0x46546c67); binary.Write(2); binary.Write(checked(28+json.Length+(int)data.Length));
            binary.Write(json.Length); binary.Write(0x4e4f534a); binary.Write(json);
            binary.Write((int)data.Length); binary.Write(0x004e4942); binary.Write(data.GetBuffer(),0,(int)data.Length);
            data.Dispose();
            return count;
        }

        sealed class Batch
        {
            readonly List<Vector3> points=new(),normals=new();
            readonly List<Vector2> uv=new();
            public readonly List<int> indices=new();
            readonly Material material;
            public Batch(Material plain) => material=plain;

            public void Append(Matrix4x4 world,Mesh mesh,int sub,Material source)
            {
                var matrix=world.inverse.transpose;
                var vertices=mesh.vertices;
                var normal=mesh.normals;
                var coords=mesh.uv;
                var remap=new int[vertices.Length];
                bool planar=source.HasProperty("_Metres");
                float metres=planar ? source.GetFloat("_Metres") : 1;
                bool turn=planar && source.GetFloat("_Timber")>.5f && source.GetFloat("_GrainTurn")>.5f;
                bool mapped=source.HasProperty("_BaseMap");
                Vector2 scale=mapped ? source.GetTextureScale("_BaseMap") : Vector2.one;
                Vector2 offset=mapped ? source.GetTextureOffset("_BaseMap") : Vector2.zero;
                var triangles=mesh.GetTriangles(sub);
                if (world.determinant<0)
                    for (int j=0;j<triangles.Length;j+=3)
                        (triangles[j+1],triangles[j+2])=(triangles[j+2],triangles[j+1]);
                foreach (int v in triangles)
                {
                    if (remap[v]==0)
                    {
                        Vector3 p=world.MultiplyPoint3x4(vertices[v]);
                        Vector3 n=normal.Length>v ? matrix.MultiplyVector(normal[v]).normalized : Vector3.up;
                        if (n.sqrMagnitude<.5f) n=Vector3.up;
                        Vector2 raw=planar ? BellMatchMaterials.Project(p,n,metres,turn) :
                            coords.Length>v ? coords[v] : Vector2.zero;
                        points.Add(p); normals.Add(n); uv.Add(Vector2.Scale(raw,scale)+offset);
                        remap[v]=points.Count;
                    }
                    indices.Add(remap[v]-1);
                }
            }

            public Mesh Place(Transform parent)
            {
                var obj=new GameObject(material.name);
                obj.transform.SetParent(parent,false);
                var mesh=new Mesh { indexFormat=IndexFormat.UInt32 };
                mesh.SetVertices(points); mesh.SetNormals(normals); mesh.SetUVs(0,uv);
                mesh.SetTriangles(indices,0);
                obj.AddComponent<MeshFilter>().sharedMesh=mesh;
                obj.AddComponent<MeshRenderer>().sharedMaterial=material;
                return mesh;
            }

            public string Encode(BellGlb file,int id)
            {
                int count=points.Count;
                float[] p=new float[count*3], n=new float[count*3], t=new float[count*2];
                Vector3 lo=new(float.PositiveInfinity,float.PositiveInfinity,float.PositiveInfinity), hi=-lo;
                for (int i=0;i<count;i++)
                {
                    Vector3 v=points[i], a=normals[i];
                    v.z=-v.z;
                    p[3*i]=v.x; p[3*i+1]=v.y; p[3*i+2]=v.z;
                    n[3*i]=a.x; n[3*i+1]=a.y; n[3*i+2]=-a.z;
                    t[2*i]=uv[i].x; t[2*i+1]=1-uv[i].y;
                    lo=Vector3.Min(lo,v); hi=Vector3.Max(hi,v);
                }
                // Reflect Z for glTF's right-handed basis and reverse each triangle.
                var order=indices.ToArray();
                for (int j=0;j<order.Length;j+=3) (order[j+1],order[j+2])=(order[j+2],order[j+1]);
                int pos=file.Access(p,count,3,"VEC3",",\"min\":"+XYZ(lo)+",\"max\":"+XYZ(hi));
                int nor=file.Access(n,count,3,"VEC3");
                int tex=file.Access(t,count,2,"VEC2");
                int idx=file.Access(order,order.Length,1,"SCALAR");
                return $"{{\"attributes\":{{\"POSITION\":{pos},\"NORMAL\":{nor},\"TEXCOORD_0\":{tex}}},\"indices\":{idx},\"material\":{id}}}";
            }
        }
    }
}
