using System.Collections.Generic;
using UnityEngine;

namespace DetectiveCity
{
    // Build in carriage space. One renderer per rigid assembly, one submesh per finish.
    internal sealed class BellCarriageMesh
    {
        readonly List<Vector3> vertices = new();
        readonly List<Vector2> uv = new();
        readonly Dictionary<Material, List<int>> surfaces = new();

        List<int> Indices(Material m)
        {
            if (!surfaces.TryGetValue(m, out var list)) surfaces[m] = list = new List<int>();
            return list;
        }

        static void Quad(List<int> t, int a, int b, int c, int d)
        {
            t.Add(a); t.Add(b); t.Add(c);
            t.Add(a); t.Add(c); t.Add(d);
        }

        public void Panel(Material m, Vector3 a, Vector3 b, Vector3 c, Vector3 d)
        {
            int start = vertices.Count;
            Vector2 origin = new Vector2(.19f * a.z + .4f * a.y, .26f * a.x + a.y);
            Vector2 u = Vector2.right * Vector3.Distance(a, b);
            Vector2 v = Vector2.up * Vector3.Distance(a, d);
            vertices.Add(a); vertices.Add(b); vertices.Add(c); vertices.Add(d);
            uv.Add(origin); uv.Add(origin + u); uv.Add(origin + u + v); uv.Add(origin + v);
            Quad(Indices(m), start, start + 1, start + 2, start + 3);
        }

        public void Box(Material m, Vector3 centre, Vector3 size)
        {
            var along = Vector3.forward * (.5f * size.z);
            Beam(m, centre - along, centre + along, size.x, size.y);
        }

        public void Beam(Material m, Vector3 a, Vector3 b, float width, float height)
        {
            Vector3 z = (b - a).normalized;
            Vector3 up = Mathf.Abs(z.y) > .99f ? Vector3.back : Vector3.up;
            Vector3 x = Vector3.Cross(up, z).normalized * (.5f * width);
            Vector3 y = Vector3.Cross(z, x.normalized) * (.5f * height);
            Panel(m, a - x - y, b - x - y, b - x + y, a - x + y);
            Panel(m, b + x - y, a + x - y, a + x + y, b + x + y);
            Panel(m, a - x + y, b - x + y, b + x + y, a + x + y);
            Panel(m, b - x - y, a - x - y, a + x - y, b + x - y);
            Panel(m, a - x - y, a - x + y, a + x + y, a + x - y);
            Panel(m, b - x - y, b + x - y, b + x + y, b - x + y);
        }

        // Lathe profile points are (radius, distance along axis). Repeating a radius
        // with a different axial offset forms a tyre, a hub band or a bolt head.
        public void Turn(Material m, Vector3 centre, Vector3 axis, int sides, params Vector2[] profile)
        {
            axis.Normalize();
            Vector3 u = Vector3.Cross(axis, Mathf.Abs(axis.y) > .9f ? Vector3.forward : Vector3.up).normalized;
            Vector3 v = Vector3.Cross(axis, u);
            var t = Indices(m);
            for (int j = 1; j < profile.Length; j++)
            {
                var a = profile[j - 1];
                var b = profile[j];
                int first = vertices.Count;
                for (int i = 0; i < sides; i++)
                {
                    float angle = 2 * Mathf.PI * i / sides;
                    Vector3 radial = Mathf.Cos(angle) * u + Mathf.Sin(angle) * v;
                    vertices.Add(centre + radial * a.x + axis * a.y);
                    vertices.Add(centre + radial * b.x + axis * b.y);
                    uv.Add(new Vector2(angle * a.x, a.y));
                    uv.Add(new Vector2(angle * b.x, b.y));
                    int p = first + 2 * i, q = first + 2 * ((i + 1) % sides);
                    if (a.x > 0) { t.Add(p); t.Add(q); t.Add(q + 1); }
                    if (b.x > 0) { t.Add(p); t.Add(q + 1); t.Add(p + 1); }
                }
            }
        }

        public void Rod(Material m, Vector3 a, Vector3 b, float radius, int sides = 8)
        {
            float length = Vector3.Distance(a, b);
            Turn(m, a, b - a, sides, new(0, 0), new(radius, 0), new(radius, length), new(0, length));
        }

        // Transport the cross-section along the path to avoid twists at the collar.
        public void Cord(Material m, float radius, params Vector3[] path)
        {
            const int sides = 8;
            Vector3 u = Vector3.right;
            var t = Indices(m);
            float distance = 0;
            for (int i = 0; i < path.Length; i++)
            {
                var tangent = (path[Mathf.Min(i + 1, path.Length - 1)] - path[Mathf.Max(0, i - 1)]).normalized;
                u = Vector3.ProjectOnPlane(u, tangent);
                if (u.sqrMagnitude < .001f) u = Vector3.Cross(tangent, Vector3.up);
                u.Normalize();
                var v = Vector3.Cross(tangent, u);
                int start = vertices.Count;
                if (i > 0) distance += Vector3.Distance(path[i], path[i - 1]);
                for (int j = 0; j < sides; j++)
                {
                    float a = j * Mathf.PI * 2 / sides;
                    vertices.Add(path[i] + radius * (u * Mathf.Cos(a) + v * Mathf.Sin(a)));
                    uv.Add(new Vector2(distance, a * radius));
                    if (i == 0) continue;
                    int p = start + j, q = start + (j + 1) % sides;
                    Quad(t, p - sides, q - sides, q, p);
                }
            }
        }

        public Transform Finish(BellStreet street, Transform parent, string name)
        {
            var obj = new GameObject(name);
            obj.transform.SetParent(parent, false);
            var mesh = new Mesh { name = name, subMeshCount = surfaces.Count };
            street.Own(mesh);
            mesh.SetVertices(vertices);
            mesh.SetUVs(0, uv);
            var materials = new Material[surfaces.Count];
            int index = 0;
            foreach (var surface in surfaces)
            {
                materials[index] = surface.Key;
                mesh.SetTriangles(surface.Value, index++);
            }
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();
            obj.AddComponent<MeshFilter>().sharedMesh = mesh;
            obj.AddComponent<MeshRenderer>().sharedMaterials = materials;
            return obj.transform;
        }
    }
}
