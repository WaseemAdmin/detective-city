using System.Collections.Generic;
using UnityEngine;

namespace DetectiveCity
{
    public static class PeriodCabin
    {
        // Generate once per fleet. The caller owns the returned mesh.
        public static Mesh CreateMesh()
        {
            var b = new Builder();
            b.Frame();
            b.Sunshade();
            b.Wiper();
            return b.Finish();
        }

        public static Transform Mount(Transform anchor, Mesh mesh, Material enamel,
            Material nickel, Material rubber, float width = 1.40f,
            float length = 1.70f, float rise = .50f)
        {
            var go = new GameObject("Saloon brightwork");
            go.transform.SetParent(anchor, false);
            go.transform.localScale = new Vector3(width / 1.4f, rise / .5f, length / 1.7f);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            go.AddComponent<MeshRenderer>().sharedMaterials = new[] { enamel, nickel, rubber };
            return go.transform;
        }

        private sealed class Builder
        {
            const int Paint = 0, Metal = 1, Seal = 2;
            readonly List<Vector3> vertices = new();
            readonly List<Vector2> uv = new();
            readonly List<int>[] indices = { new(), new(), new() };

            // A closed section with four narrow bevels catches light along the rails.
            static readonly Vector2[] Ring = {
                new(.76f,1), new(-.76f,1), new(-1,.76f), new(-1,-.76f),
                new(-.76f,-1), new(.76f,-1), new(1,-.76f), new(1,.76f)
            };

            public void Frame()
            {
                for (int side = -1; side <= 1; side += 2)
                {
                    float x = side * .65f;
                    Rail(Paint, new(x,.5f,-.77f), new(x,.5f,.77f), .078f, .084f);
                    Rail(Seal, new(x,.46f,-.76f), new(x,.46f,.76f), .047f, .022f);
                    Rail(Metal, new(side*.689f,.505f,-.77f), new(side*.689f,.505f,.77f), .018f, .018f);
                    Rail(Paint, new(side*.70f,0,-.86f), new(side*.70f,0,.86f), .056f, .050f);
                    Rail(Metal, new(side*.727f,.006f,-.84f), new(side*.727f,.006f,.84f), .012f, .018f);

                    for (int end = -1; end <= 1; end += 2)
                    {
                        var foot = new Vector3(side*.70f,0,end*.85f);
                        var head = new Vector3(x,.50f,end*.75f);
                        Rail(Paint, foot, head, .085f, end < 0 ? .127f : .080f);
                        Vector3 inset = Vector3.right * (-side*.044f);
                        Rail(Seal, foot + inset, head + inset, .020f, .056f);
                    }
                    Rail(Paint, new(side*.70f,0,-.08f), new(x,.50f,-.08f), .057f, .068f);
                    Rail(Metal, new(side*.729f,0,-.08f), new(side*.679f,.50f,-.08f), .011f, .022f);
                }

                for (int end = -1; end <= 1; end += 2)
                {
                    float z = end * .75f;
                    Rail(Paint, new(-.67f,.50f,z), new(.67f,.50f,z), .080f, .084f);
                    Rail(Seal, new(-.65f,.46f,z), new(.65f,.46f,z), .044f, .022f);
                    Rail(Paint, new(-.70f,0,end*.85f), new(.70f,0,end*.85f), .054f, .050f);
                }

                Rail(Seal, new(0,0,.85f), new(0,.50f,.75f), .030f, .034f);
                Rail(Metal, new(0,0,.867f), new(0,.50f,.767f), .016f, .009f);
            }

            public void Sunshade()
            {
                // A shallow pressed visor with a rolled leading edge and end stays.
                Rail(Paint, new(0,.51f,.75f), new(0,.459f,.971f), 1.34f, .026f);
                Rail(Metal, new(-.67f,.459f,.971f), new(.67f,.459f,.971f), .022f, .022f);
                for (int side = -1; side <= 1; side += 2)
                    Rail(Metal, new(side*.66f,.365f,.777f),
                        new(side*.646f,.457f,.953f), .014f, .014f);
            }

            public void Wiper()
            {
                // Single top-mounted motor and blade, following the windscreen rake.
                Rail(Seal, new(.32f,.478f,.758f), new(.32f,.478f,.819f), .085f, .056f);
                Rail(Metal, new(.32f,.478f,.817f), new(.32f,.478f,.84f), .026f, .026f);
                Rail(Metal, new(.32f,.478f,.837f), new(.43f,.188f,.848f), .012f, .012f);
                Rail(Seal, new(.306f,.113f,.836f), new(.554f,.263f,.806f), .014f, .016f);
                Rail(Metal, new(.43f,.188f,.820f), new(.43f,.188f,.852f), .020f, .020f);
            }

            // Full section width and height, in metres, perpendicular to the segment.
            void Rail(int material, Vector3 a, Vector3 b, float width, float height)
            {
                Vector3 axis = (b - a).normalized;
                Vector3 up = Mathf.Abs(axis.y) > .9f ? Vector3.forward : Vector3.up;
                Quaternion rotation = Quaternion.LookRotation(axis, up);
                Vector3 Rim(int i) => rotation * new Vector3(
                    Ring[i].x * width * .5f, Ring[i].y * height * .5f, 0);
                float span = Vector3.Distance(a, b);
                for (int i = 0; i < 8; i++)
                {
                    Vector3 u = Rim(i), v = Rim((i + 1) % 8);
                    int n = vertices.Count;
                    vertices.Add(a + u); vertices.Add(a + v);
                    vertices.Add(b + v); vertices.Add(b + u);
                    float edge = Vector3.Distance(u, v);
                    uv.Add(Vector2.zero); uv.Add(new Vector2(edge, 0));
                    uv.Add(new Vector2(edge, span)); uv.Add(new Vector2(0, span));
                    Tri(material, n, n+1, n+2);
                    Tri(material, n, n+2, n+3);
                }

                for (int cap = 0; cap < 2; cap++)
                {
                    int n = vertices.Count;
                    for (int i = 0; i < 8; i++)
                    {
                        vertices.Add((cap == 0 ? a : b) + Rim(i));
                        uv.Add(Ring[i] * .5f + Vector2.one * .5f);
                    }
                    for (int i = 1; i < 7; i++)
                        Tri(material, n, n+i+1-cap, n+i+cap);
                }
            }

            void Tri(int m, int a, int b, int c)
            {
                indices[m].Add(a); indices[m].Add(b); indices[m].Add(c);
            }

            public Mesh Finish()
            {
                var mesh = new Mesh { name = "Port saloon fittings", subMeshCount = 3 };
                mesh.SetVertices(vertices);
                mesh.SetUVs(0, uv);
                for (int i = 0; i < 3; i++) mesh.SetTriangles(indices[i], i, false);
                mesh.RecalculateNormals();
                mesh.RecalculateTangents();
                mesh.RecalculateBounds();
                return mesh;
            }
        }
    }
}
