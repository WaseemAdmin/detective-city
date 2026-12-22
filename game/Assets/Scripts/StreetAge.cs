using System.Collections.Generic;
using UnityEngine;

namespace DetectiveCity
{
    internal sealed class StreetAge
    {
        readonly StreetScene street;

        public StreetAge(StreetScene scene) => street = scene;

        // Unit-scale sockets. +Y up, +X along the wall or curb, +Z out toward the street.
        // Shop origin is the wall/floor joint. Drain origins are road-level grate centres.
        public void Dress(Transform shop, Material wood, Material iron, Material stone,
                             params Transform[] drains)
        {
            if (shop)
            {
                var delivery = MakeDelivery();
                street.Own(delivery);
                var group = Place(shop, delivery, wood, iron, stone);
                var barrier = group.AddComponent<BoxCollider>();
                barrier.center = new Vector3(0, .4f, .34f);
                barrier.size = new Vector3(1.5f, .8f, .68f);
            }

            if (drains == null) return;
            var drain = MakeDrain();
            street.Own(drain);
            foreach (var socket in drains)
            {
                if (!socket) continue;
                Place(socket, drain, iron);
            }
        }

        static GameObject Place(Transform socket, Mesh mesh, params Material[] finishes)
        {
            var item = new GameObject(mesh.name);
            item.transform.SetParent(socket, false);
            item.AddComponent<MeshFilter>().sharedMesh = mesh;
            item.AddComponent<MeshRenderer>().sharedMaterials = finishes;
            return item;
        }

        static Mesh MakeDrain()
        {
            var g = new Parts(1);
            for (int side = -1; side <= 1; side += 2)
            {
                g.Box(0, new(0, -.006f, side * .144f), new(.68f, .028f, .032f));
                g.Box(0, new(side * .324f, -.006f, 0), new(.032f, .028f, .256f));
            }
            g.Box(0, new(0, -.006f, 0), new(.616f, .023f, .021f));
            for (int i = -5; i <= 5; i++)
                g.Box(0, new(i * .055f, -.006f, 0), new(.022f, .026f, .26f));
            return g.Finish("Cast iron gutter grate");
        }

        static Mesh MakeDelivery()
        {
            var g = new Parts(3);
            Crate(g, new(-.34f, .215f, .32f), .72f, .43f, .52f, 1);
            Crate(g, new(-.38f, .605f, .30f), .56f, .35f, .42f, -1);
            Cask(g, new(.39f, 0, .34f));

            // Worn masonry fixing with a hanging iron tether ring above the cask.
            g.Box(2, new(.39f, 1.25f, .034f), new(.34f, .24f, .08f));
            g.Box(1, new(.39f, 1.25f, .082f), new(.115f, .15f, .021f));
            g.Box(1, new(.39f, 1.25f, .11f), new(.035f, .036f, .069f));
            for (int i = 0; i < 12; i++)
            {
                float a = i * Mathf.PI / 6;
                g.Box(1, new(.39f + .079f * Mathf.Cos(a), 1.171f + .079f * Mathf.Sin(a), .135f),
                    new(.013f, .046f, .014f), i * 30);
            }
            return g.Finish("Chandler's delivery");
        }

        static void Crate(Parts g, Vector3 p, float w, float h, float d, int direction)
        {
            // Three courses with a recessed core visible through the seams.
            g.Box(0, p, new(w - .055f, h - .025f, d - .055f));
            for (int i = -1; i <= 1; i++)
                g.Box(0, p + Vector3.up * (i * h / 3), new(w, h / 3 - .005f, d));
            for (int side = -1; side <= 1; side += 2)
            {
                float x = side * (w / 2 - .047f);
                g.Box(0, p + new Vector3(x, 0, d / 2), new(.067f, h, .053f));
                g.Box(0, p + new Vector3(side * w / 2, 0, 0), new(.027f, h, d - .018f));
                for (int k = -1; k <= 1; k += 2)
                    g.Box(1, p + new Vector3(x, k * (h / 2 - .038f), d / 2 + .028f),
                        new(.014f, .014f, .006f));
            }
            var brace = new Vector2(w - .16f, h - .065f);
            g.Box(0, p + Vector3.forward * (d / 2 + .011f), new(brace.magnitude, .052f, .028f),
                direction * Mathf.Atan2(brace.y, brace.x) * Mathf.Rad2Deg);
        }

        static void Cask(Parts g, Vector3 p)
        {
            // Turn a stave profile with projecting hoops and an inset head.
            Vector2[] profile = {
                new(.235f, 0), new(.244f, .04f), new(.254f, .04f), new(.263f, .08f),
                new(.253f, .08f), new(.28f, .215f), new(.29f, .215f), new(.295f, .25f),
                new(.285f, .25f), new(.298f, .39f), new(.285f, .53f), new(.295f, .53f),
                new(.29f, .565f), new(.28f, .565f), new(.253f, .7f), new(.263f, .7f),
                new(.254f, .74f), new(.244f, .74f), new(.235f, .78f), new(.214f, .78f),
                new(.214f, .758f)
            };
            const int sides = 20;
            Vector3 Point(int i, int j)
            {
                float a = (i % sides) * 2 * Mathf.PI / sides;
                Vector2 v = profile[j];
                return p + new Vector3(v.x * Mathf.Cos(a), v.y, v.x * Mathf.Sin(a));
            }
            for (int i = 0; i < sides; i++)
            {
                int last = profile.Length - 1;
                for (int j = 0; j < last; j++)
                {
                    bool hoop = (j >= 1 && j <= 3) || (j >= 5 && j <= 7)
                        || (j >= 10 && j <= 12) || (j >= 14 && j <= 16);
                    g.Quad(hoop ? 1 : 0, Point(i,j), Point(i,j+1), Point(i+1,j+1), Point(i+1,j),
                        new Vector2(profile[j].y, i * .09f));
                }
                g.Lid(p + Vector3.up * .758f, Point(i+1,last), Point(i,last));
            }
        }

        sealed class Parts
        {
            readonly List<Vector3> vertices = new();
            readonly List<Vector2> uv = new();
            readonly List<int>[] triangles;

            public Parts(int count)
            {
                triangles = new List<int>[count];
                for (int i = 0; i < count; i++) triangles[i] = new List<int>();
            }

            public void Box(int m, Vector3 p, Vector3 size, float tilt = 0)
            {
                var q = Quaternion.Euler(0, 0, tilt);
                var x = q * Vector3.right * (size.x / 2);
                var y = q * Vector3.up * (size.y / 2);
                var z = Vector3.forward * (size.z / 2);
                void Face(Vector3 n, Vector3 u, Vector3 v)
                {
                    var c = p + n;
                    Quad(m, c-u-v, c+u-v, c+u+v, c-u+v);
                }
                Face(z,x,y); Face(-z,-x,y);
                Face(x,y,z); Face(-x,-y,z);
                Face(y,z,x); Face(-y,-z,x);
            }

            public void Quad(int m, Vector3 a, Vector3 b, Vector3 c, Vector3 d, Vector2 start = default)
            {
                int n = vertices.Count;
                vertices.Add(a); vertices.Add(b); vertices.Add(c); vertices.Add(d);
                float u = (b-a).magnitude, v = (d-a).magnitude;
                uv.Add(start); uv.Add(start + new Vector2(u,0));
                uv.Add(start + new Vector2(u,v)); uv.Add(start + new Vector2(0,v));
                var t = triangles[m];
                t.Add(n); t.Add(n+1); t.Add(n+2);
                t.Add(n); t.Add(n+2); t.Add(n+3);
            }

            public void Lid(Vector3 a, Vector3 b, Vector3 c)
            {
                int n = vertices.Count;
                vertices.Add(a); vertices.Add(b); vertices.Add(c);
                uv.Add(new(a.x,a.z)); uv.Add(new(b.x,b.z)); uv.Add(new(c.x,c.z));
                triangles[0].Add(n); triangles[0].Add(n+1); triangles[0].Add(n+2);
            }

            public Mesh Finish(string name)
            {
                var mesh = new Mesh { name = name, subMeshCount = triangles.Length };
                mesh.SetVertices(vertices);
                mesh.SetUVs(0, uv);
                for (int i = 0; i < triangles.Length; i++)
                    mesh.SetTriangles(triangles[i], i);
                mesh.RecalculateNormals();
                mesh.RecalculateTangents();
                mesh.RecalculateBounds();
                return mesh;
            }
        }
    }
}
