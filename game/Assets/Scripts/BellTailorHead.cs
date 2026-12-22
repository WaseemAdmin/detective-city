using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace DetectiveCity
{
    internal static class BellTailorHead
    {
        // Keep the existing fingered rig. The resident head is left out of the
        // detective's skin entirely, including the vertices behind the new face.
        internal static Mesh Hands(Mesh source, BoneWeight[] articulated, int head)
        {
            var positions = source.vertices;
            var normals = source.normals;
            var uv = source.uv;
            var original = source.boneWeights;
            var points = new List<Vector3>();
            var surface = new List<Vector3>();
            var coords = new List<Vector2>();
            var skin = new List<BoneWeight>();
            var triangles = new List<int>();
            var map = new int[positions.Length];
            for (int i = 0; i < positions.Length; i++)
            {
                if (original[i].boneIndex0 == head) continue;
                map[i] = points.Count + 1;
                points.Add(positions[i]);
                surface.Add(normals[i]);
                coords.Add(uv[i]);
                skin.Add((articulated ?? original)[i]);
            }
            var indices = source.triangles;
            for (int i = 0; i < indices.Length; i += 3)
            {
                int a = map[indices[i]], b = map[indices[i+1]], c = map[indices[i+2]];
                if (a == 0 || b == 0 || c == 0) continue;
                triangles.Add(a-1);
                triangles.Add(b-1);
                triangles.Add(c-1);
            }
            var mesh = new Mesh();
            mesh.SetVertices(points);
            mesh.SetNormals(surface);
            mesh.SetUVs(0,coords);
            mesh.SetTriangles(triangles,0);
            mesh.bindposes = source.bindposes;
            mesh.boneWeights = skin.ToArray();
            mesh.RecalculateTangents();
            return mesh;
        }

        internal static void Fit(BellStreet street, Transform actor, Transform head)
        {
            var data = street.GetComponent<BellCasting>();
            var mesh = Read(data.Portrait);
            street.Own(mesh);
            var finish = new Material(Shader.Find("Universal Render Pipeline/Lit")) { name = "Detective complexion" };
            street.Own(finish);
            finish.SetTexture("_BaseMap",data.Complexion);
            finish.SetTexture("_BumpMap",data.SkinNormal);
            finish.EnableKeyword("_NORMALMAP");
            finish.SetFloat("_BumpScale",.74f);
            finish.SetFloat("_Smoothness",.23f);
            var face = new GameObject("Detective likeness");
            face.transform.SetParent(actor,false);
            face.transform.position = head.position;
            face.transform.SetParent(head,true);
            face.AddComponent<MeshFilter>().sharedMesh = mesh;
            face.AddComponent<MeshRenderer>().sharedMaterial = finish;
            Debug.Log($"BELL detective portrait {mesh.vertexCount} vertices, {mesh.GetIndexCount(0)/3} triangles");
        }

        // Portrait.bytes contains the reduced Grab3D head in metres with
        // Unity winding and UVs. Align the ears to the rig and tuck the nape
        // inside the collar without flattening the chin or the bridge of the nose.
        static Mesh Read(TextAsset source)
        {
            using var reader = new BinaryReader(new MemoryStream(source.bytes,false));
            int count = reader.ReadInt32(), indices = reader.ReadInt32();
            if (count != 37672 || indices != 123462 || reader.BaseStream.Length != 8 + count*32 + indices*2)
                throw new InvalidDataException("BELL unexpected portrait mesh");
            var vertices = new Vector3[count];
            var normals = new Vector3[count];
            var uv = new Vector2[count];
            for (int i = 0; i < count; i++)
            {
                float x = reader.ReadSingle(), y = reader.ReadSingle(), z = reader.ReadSingle();
                float tuck = Mathf.SmoothStep(.76f,1,y/.045f);
                vertices[i] = .956f * new Vector3(x*tuck, y-.119f, z*tuck+.002f);
                normals[i] = new Vector3(reader.ReadSingle(),reader.ReadSingle(),reader.ReadSingle());
                uv[i] = new Vector2(reader.ReadSingle(),reader.ReadSingle());
            }
            var faces = new int[indices];
            for (int i = 0; i < faces.Length; i++) faces[i] = reader.ReadUInt16();
            var mesh = new Mesh { name = "Detective head", vertices = vertices, normals = normals, uv = uv, triangles = faces };
            mesh.RecalculateTangents();
            return mesh;
        }
    }
}
