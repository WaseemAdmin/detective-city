using System.Collections.Generic;
using UnityEngine;

namespace DetectiveCity
{
    // Build curved panels in vehicle space. Combine each finish into one mesh per car.
    internal sealed class StreetCoachwork
    {
        sealed class Surface
        {
            public readonly List<Vector3> Vertices = new();
            public readonly List<int> Indices = new();
            public readonly List<Vector3> Normals = new();
        }

        readonly Dictionary<string, Surface> surfaces = new();

        public void Panel(string finish, Vector3 at, Vector3 size, float radius = .012f, float pitch = 0)
        {
            var rotation = Quaternion.Euler(pitch, 0, 0);
            Vector3 half = size * .5f;
            radius = Mathf.Min(radius, Mathf.Min(half.x, Mathf.Min(half.y, half.z)) * .99f);
            Vector3 core = half - Vector3.one * radius;
            foreach (var normal in new[] {Vector3.up, Vector3.down, Vector3.right, Vector3.left, Vector3.forward, Vector3.back})
            {
                var a = normal.y == 0 ? Vector3.up : Vector3.right;
                var b = Vector3.Cross(normal, a);
                float Extent(Vector3 dir) => Mathf.Abs(Vector3.Dot(half, dir));
                float Edge(int i, float r) => i switch { 0 => -r, 1 => -r + radius, 2 => r - radius, _ => r };
                Patch(finish, 3, 3, (i, j) =>
                {
                    Vector3 point = normal * Extent(normal) + a * Edge(i, Extent(a)) + b * Edge(j, Extent(b));
                    Vector3 inner = Vector3.Max(-core, Vector3.Min(point, core));
                    Vector3 n = (point - inner).normalized;
                    return (at + rotation * (inner + n * radius), rotation * n);
                });
            }
        }

        // Axis is the wheel axle. A partial ring also forms the rolled mudguard.
        public void Ring(string finish, Vector3 center, Vector3 axis, float radius,
            float radial, float depth, bool guard = false)
        {
            var along = Vector3.Cross(Vector3.up, axis).normalized;
            var vertical = Vector3.Cross(axis, along).normalized;
            Patch(finish, 36, 12, (i, j) =>
            {
                float a = guard ? Mathf.Lerp(-1.89f, 1.89f, i / 36f) : i * Mathf.PI / 18;
                float t = j * Mathf.PI / 6;
                Vector3 outward = vertical * Mathf.Cos(a) + along * Mathf.Sin(a);
                Vector3 point = center + outward * (radius + radial * Mathf.Cos(t)) + axis * (depth * Mathf.Sin(t));
                Vector3 n = (outward * (Mathf.Cos(t) / radial) + axis * (Mathf.Sin(t) / depth)).normalized;
                return (point, n);
            });
        }

        public void Rod(string finish, Vector3 a, Vector3 b, float radius, int sections = 12)
        {
            var axis = (b - a).normalized;
            var tangent = Vector3.Cross(axis, Mathf.Abs(axis.y) < .9f ? Vector3.up : Vector3.forward).normalized;
            Patch(finish, sections, 3, (i, j) =>
            {
                var n = Quaternion.AngleAxis(i * 360f / sections, axis) * tangent;
                if (j == 0) return (a, -axis);
                if (j == 3) return (b, axis);
                return ((j == 1 ? a : b) + n * radius, n);
            });
        }

        void Patch(string finish, int u, int v, System.Func<int, int, (Vector3, Vector3)> sample)
        {
            if (!surfaces.TryGetValue(finish, out var data)) surfaces.Add(finish, data = new Surface());
            for (int x = 0; x <= u; x++)
            for (int y = 0; y <= v; y++)
            {
                var (p, n) = sample(x, y);
                int index = data.Vertices.Count;
                data.Vertices.Add(p);
                data.Normals.Add(n);
                if (x == 0 || y == 0) continue;
                Face(data, index - v - 2, index - 1, index);
                Face(data, index - v - 2, index, index - v - 1);
            }
        }

        static void Face(Surface surface, int a, int b, int c)
        {
            var points = surface.Vertices;
            var cross = Vector3.Cross(points[b] - points[a], points[c] - points[a]);
            if (cross.sqrMagnitude < 1e-15f) return;
            var normals = surface.Normals;
            if (Vector3.Dot(cross, normals[a] + normals[b] + normals[c]) < 0) (b, c) = (c, b);
            surface.Indices.Add(a);
            surface.Indices.Add(b);
            surface.Indices.Add(c);
        }

        public void Fit(StreetScene street, Transform parent)
        {
            foreach (var entry in surfaces)
            {
                var mesh = new Mesh { name = entry.Key + " coachwork" };
                var data = entry.Value;
                mesh.SetVertices(data.Vertices);
                mesh.SetNormals(data.Normals);
                mesh.SetTriangles(data.Indices, 0);
                var part = new GameObject(mesh.name);
                part.transform.SetParent(parent, false);
                part.AddComponent<MeshFilter>().sharedMesh = mesh;
                part.AddComponent<MeshRenderer>().sharedMaterial = street.Finish(entry.Key);
                street.Own(mesh);
            }
        }
    }
}
