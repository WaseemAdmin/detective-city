using System.Collections.Generic;
using UnityEngine;

namespace DetectiveCity
{
    // Emit one mesh per finish per street section. Collision stays independent of trim.
    internal sealed class BellGeometry
    {
        readonly Transform root;
        readonly Dictionary<(Material surface, int section, bool detail), Batch> groups = new();
        readonly List<Object> owned;
        int parts;

        public BellGeometry(Transform parent, List<Object> generated)
        {
            root = parent;
            owned = generated;
        }

        public void Box(Material surface, Vector3 centre, Vector3 size, bool solid = false,
            float pitch = 0, float roll = 0, bool detail = false)
        {
            Quaternion rotation = Quaternion.Euler(pitch, 0, roll);
            var key = (surface, Mathf.FloorToInt(centre.z / (detail ? 8 : 16)), detail);
            if (!groups.TryGetValue(key, out var batch)) groups[key] = batch = new Batch();
            batch.Add(centre, rotation * Vector3.right * (size.x / 2),
                rotation * Vector3.up * (size.y / 2), rotation * Vector3.forward * (size.z / 2));
            parts++;
            if (!solid) return;
            var block = new GameObject("Street collision").transform;
            block.SetParent(root, false);
            block.localPosition = centre;
            block.localRotation = rotation;
            block.gameObject.AddComponent<BoxCollider>().size = size;
        }

        public void Finish()
        {
            int detailTriangles = 0;
            foreach (var entry in groups)
            {
                var mesh = entry.Value.Create();
                owned.Add(mesh);
                var item = new GameObject(entry.Key.surface.name + " / " + entry.Key.section);
                item.transform.SetParent(root, false);
                item.AddComponent<MeshFilter>().sharedMesh = mesh;
                var renderer = item.AddComponent<MeshRenderer>();
                renderer.sharedMaterial = entry.Key.surface;
                if (!entry.Key.detail) continue;
                // Cull fine glazing bars at distance. Keep surrounds, sills and glass at every range.
                var lod = item.AddComponent<LODGroup>();
                lod.SetLODs(new[] { new LOD(.09f, new Renderer[] { renderer }) });
                lod.localReferencePoint = mesh.bounds.center;
                lod.size = 2;
                detailTriangles += (int)mesh.GetIndexCount(0) / 3;
            }
            Debug.Log($"BELL {root.name}: {parts} pieces in {groups.Count} spatial batches, " +
                $"{detailTriangles} fine triangles under LOD control");
        }

        sealed class Batch
        {
            readonly List<Vector3> vertices = new();
            readonly List<Vector2> uv = new();
            readonly List<int> triangles = new();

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
                int n = vertices.Count;
                vertices.Add(p - u - v);
                vertices.Add(p + u - v);
                vertices.Add(p + u + v);
                vertices.Add(p - u + v);
                uv.Add(Vector2.zero);
                uv.Add(Vector2.right);
                uv.Add(Vector2.one);
                uv.Add(Vector2.up);
                triangles.Add(n); triangles.Add(n + 1); triangles.Add(n + 2);
                triangles.Add(n); triangles.Add(n + 2); triangles.Add(n + 3);
            }

            public Mesh Create()
            {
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
