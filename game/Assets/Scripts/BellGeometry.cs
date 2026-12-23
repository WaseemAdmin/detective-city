using System.Collections.Generic;
using UnityEngine;

namespace DetectiveCity
{
    // Emit one mesh per finish per street section. Collision stays independent of trim.
    internal sealed class BellGeometry
    {
        readonly Transform root;
        readonly Dictionary<(Material surface, int section, bool detail, bool street), Batch> groups = new();
        readonly List<Object> owned;
        readonly bool bend;
        readonly Batch obstacles = new(), paving = new();
        public bool FollowKerb { get; set; }
        int parts;

        public BellGeometry(Transform parent, List<Object> generated, bool bend = false)
        {
            root = parent;
            owned = generated;
            this.bend = bend;
        }

        Batch Group(Material surface, Vector3 centre, bool detail)
        {
            var key = (surface, Mathf.FloorToInt(centre.z / (detail ? 8 : 16)), detail, FollowKerb);
            if (!groups.TryGetValue(key, out var batch)) groups[key] = batch = new Batch();
            parts++;
            return batch;
        }

        public void Box(Material surface, Vector3 centre, Vector3 size, bool solid = false,
            float pitch = 0, float roll = 0, bool detail = false, float yaw = 0)
        {
            Quaternion rotation = Quaternion.Euler(pitch, yaw, roll);
            var batch = Group(surface, centre, detail);
            batch.Add(centre, rotation * Vector3.right * (size.x / 2),
                rotation * Vector3.up * (size.y / 2), rotation * Vector3.forward * (size.z / 2));
            if (detail)
            {
                // From the street the front silhouette survives long after the returns disappear.
                Vector3 face = centre - Vector3.right * (Mathf.Sign(centre.x) * size.x * .5f);
                batch.Silhouette(face, size.z * .5f, size.z * .5f, size.y);
            }
            if (!solid) return;
            Barrier(centre, size, rotation);
        }

        public void Rod(Material material, Vector3 a, Vector3 b, float radius, float topRadius = -1,
            int sides = 8, bool detail = false)
        {
            var axis = (b - a).normalized;
            var u = Vector3.Cross(axis, Mathf.Abs(axis.y) > .9f ? Vector3.forward : Vector3.up).normalized;
            var v = Vector3.Cross(axis, u);
            var batch = Group(material, (a + b) * .5f, detail);
            if (topRadius < 0) topRadius = radius;
            if (detail) batch.Silhouette((a + b) * .5f, radius, topRadius, b.y - a.y);
            Vector3 Ray(int i)
            {
                float angle = 2 * Mathf.PI * i / sides;
                return u * Mathf.Cos(angle) + v * Mathf.Sin(angle);
            }
            for (int i = 0; i < sides; i++)
            {
                var p = Ray(i);
                var q = Ray(i + 1);
                batch.Quad(a + p * radius, a + q * radius, b + q * topRadius, b + p * topRadius);
                batch.Triangle(a, a + q * radius, a + p * radius);
                batch.Triangle(b, b + p * topRadius, b + q * topRadius);
            }
        }

        public void Barrier(Vector3 centre, Vector3 size, Quaternion rotation)
        {
            if (bend && centre.z + size.z / 2 > 10)
            {
                var collision = FollowKerb ? paving : obstacles;
                collision.Add(centre, rotation * Vector3.right * (size.x / 2),
                    rotation * Vector3.up * (size.y / 2), rotation * Vector3.forward * (size.z / 2));
                return;
            }
            var block = new GameObject("Street collision").transform;
            block.SetParent(root, false);
            block.localPosition = centre;
            block.localRotation = rotation;
            block.gameObject.AddComponent<BoxCollider>().size = size;
        }

        // Reuse each ring across adjacent rows for a continuous normal at every profile change.
        public void Lathe(Material material, Vector3 centre, int sides, int rows,
            System.Func<int, float, Vector3> profile) =>
            Group(material,centre,false).Lathe(sides,rows,profile);

        public void Face(Material m, Vector3 a, Vector3 b, Vector3 c, Vector3 d, bool solid = false)
        {
            Group(m, (a+c)*.5f, false).Quad(a,b,c,d);
            if (solid) (FollowKerb ? paving : obstacles).Quad(a,b,c,d);
        }

        // House fronts follow straight chords between party walls. The kerb follows the curve.
        public static float Front(float z)
        {
            if (z <= 10 || z >= 46) return BellStreet.Offset(z);
            float a = z < 14 ? 10 : 14 + 8 * Mathf.Floor((z - 14) / 8);
            float span = z < 14 ? 4 : 8;
            return Mathf.Lerp(BellStreet.Offset(a), BellStreet.Offset(a + span), (z - a) / span);
        }

        void Collider(Batch batch, bool street)
        {
            if (batch.Empty) return;
            var mesh = batch.Create(true, street);
            mesh.name = street ? "Continuous paving" : "Frontage collision";
            owned.Add(mesh);
            var item = new GameObject(mesh.name);
            item.transform.SetParent(root, false);
            item.AddComponent<MeshCollider>().sharedMesh = mesh;
        }

        public void Finish()
        {
            Collider(paving, true);
            Collider(obstacles, false);
            int detailTriangles = 0, distantTriangles = 0;
            foreach (var entry in groups)
            {
                var mesh = entry.Value.Create(bend, entry.Key.street);
                owned.Add(mesh);
                var item = new GameObject(entry.Key.surface.name + " / " + entry.Key.section);
                item.transform.SetParent(root, false);
                item.AddComponent<MeshFilter>().sharedMesh = mesh;
                var renderer = item.AddComponent<MeshRenderer>();
                renderer.sharedMaterial = entry.Key.surface;
                if (entry.Key.surface.renderQueue >= 3000)
                    renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                if (!entry.Key.detail) continue;
                // Switch from solid profiles to thin silhouettes, then drop subpixel detailing.
                var simplified = entry.Value.Distant.Create(bend, entry.Key.street);
                owned.Add(simplified);
                var far = new GameObject(item.name + " / LOD1");
                far.transform.SetParent(item.transform, false);
                far.AddComponent<MeshFilter>().sharedMesh = simplified;
                var reduced = far.AddComponent<MeshRenderer>();
                reduced.sharedMaterial = renderer.sharedMaterial;
                reduced.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                var lod = item.AddComponent<LODGroup>();
                lod.SetLODs(new[] { new LOD(.15f, new Renderer[] { renderer }),
                    new LOD(.067f, new Renderer[] { reduced }) });
                lod.localReferencePoint = mesh.bounds.center;
                lod.size = 2;
                detailTriangles += (int)mesh.GetIndexCount(0) / 3;
                distantTriangles += (int)simplified.GetIndexCount(0) / 3;
            }
            Debug.Log($"BELL {root.name}: {parts} pieces in {groups.Count} spatial batches, " +
                $"fine detail triangles LOD0={detailTriangles}, LOD1={distantTriangles}");
        }

        sealed class Batch
        {
            readonly List<Vector3> vertices = new();
            readonly List<Vector2> uv = new();
            readonly List<int> triangles = new();
            public bool Empty => vertices.Count == 0;
            public Batch Distant { get; private set; }

            public void Silhouette(Vector3 centre, float bottom, float top, float height)
            {
                Distant ??= new Batch();
                var right = Vector3.forward * Mathf.Sign(centre.x);
                var rise = Vector3.up * (height * .5f);
                Distant.Quad(centre - rise - right * bottom, centre - rise + right * bottom,
                    centre + rise + right * top, centre + rise - right * top);
            }

            public void Add(Vector3 p, Vector3 x, Vector3 y, Vector3 z)
            {
                Face(p + x, y, z);
                Face(p - x, z, y);
                Face(p + y, z, x);
                Face(p - y, x, z);
                Face(p + z, x, y);
                Face(p - z, y, x);
            }

            void Face(Vector3 p, Vector3 u, Vector3 v)
            {
                Quad(p - u - v, p + u - v, p + u + v, p - u + v);
            }

            public void Lathe(int sides, int rows, System.Func<int, float, Vector3> profile)
            {
                for (int row = 0; row < rows; row++)
                for (int i = 0; i < sides; i++)
                {
                    float u = (float)i/sides;
                    int current = vertices.Count;
                    vertices.Add(profile(row, u*2*Mathf.PI));
                    uv.Add(new Vector2(u,(float)row/(rows-1)));
                    if (row == 0) continue;
                    int next = current + (i == sides-1 ? 1-sides : 1);
                    triangles.Add(current-sides); triangles.Add(next-sides); triangles.Add(next);
                    triangles.Add(current-sides); triangles.Add(next); triangles.Add(current);
                }
            }

            public void Triangle(Vector3 a, Vector3 b, Vector3 c)
            {
                int n = vertices.Count;
                vertices.Add(a); vertices.Add(b); vertices.Add(c);
                uv.Add(Vector2.zero); uv.Add(Vector2.right); uv.Add(Vector2.up);
                triangles.Add(n); triangles.Add(n + 1); triangles.Add(n + 2);
            }

            public void Quad(Vector3 a, Vector3 b, Vector3 c, Vector3 d)
            {
                int n = vertices.Count;
                vertices.Add(a); vertices.Add(b); vertices.Add(c); vertices.Add(d);
                uv.Add(Vector2.zero);
                uv.Add(Vector2.right);
                uv.Add(Vector2.one);
                uv.Add(Vector2.up);
                triangles.Add(n); triangles.Add(n + 1); triangles.Add(n + 2);
                triangles.Add(n); triangles.Add(n + 2); triangles.Add(n + 3);
            }

            public Mesh Create(bool bend, bool street)
            {
                if (bend)
                    for (int i = 0; i < vertices.Count; i++)
                    {
                        var p = vertices[i];
                        p.x += street ? BellStreet.Offset(p.z) : Front(p.z);
                        vertices[i] = p;
                    }
                var mesh = new Mesh { name = "Clockmaker Street masonry and joinery" };
                if (vertices.Count > 65535) mesh.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
                mesh.SetVertices(vertices);
                mesh.SetUVs(0, uv);
                mesh.SetTriangles(triangles, 0);
                mesh.RecalculateNormals();
                mesh.RecalculateTangents();
                return mesh;
            }
        }
    }
}
