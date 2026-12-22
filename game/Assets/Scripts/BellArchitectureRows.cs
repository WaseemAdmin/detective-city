#if UNITY_EDITOR
using System.Collections.Generic;
using Unity.Collections;
using UnityEngine;
using UnityEngine.Rendering;

namespace DetectiveCity
{
    // Only the scene authoring step reads the non-readable FBX. Saved players load
    // ordinary meshes, with the same occlusion and lightmap path as the rest of the street.
    internal sealed class BellArchitectureRows
    {
        readonly Dictionary<Material, Surface> surfaces = new();
        readonly List<Object> owned;
        int sections, renderers, slots, triangles;

        public BellArchitectureRows(List<Object> owned) => this.owned = owned;

        public void Append(Mesh mesh, Matrix4x4 placement, Material[] materials)
        {
            using var snapshot = UnityEditor.MeshUtility.AcquireReadOnlyMeshData(mesh);
            var data = snapshot[0];
            using var points = new NativeArray<Vector3>(data.vertexCount, Allocator.Temp);
            using var normals = new NativeArray<Vector3>(data.vertexCount, Allocator.Temp);
            using var tangents = new NativeArray<Vector4>(data.vertexCount, Allocator.Temp);
            using var uv = new NativeArray<Vector2>(data.vertexCount, Allocator.Temp);
            data.GetVertices(points);
            data.GetNormals(normals);
            data.GetTangents(tangents);
            data.GetUVs(0, uv);
            Matrix4x4 normalMatrix = placement.inverse.transpose;
            for (int i = 0; i < materials.Length; i++)
            {
                if (!surfaces.TryGetValue(materials[i], out var surface))
                    surfaces.Add(materials[i], surface = new Surface());

                // The window and glass share a source mesh. Copy only vertices used
                // by this submesh, retaining UV seams and the imported tangent basis.
                int count = data.GetSubMesh(i).indexCount;
                using var indices = new NativeArray<int>(count, Allocator.Temp);
                data.GetIndices(indices, i, true);
                var remap = new int[data.vertexCount];
                foreach (int vertex in indices)
                {
                    if (remap[vertex] == 0)
                    {
                        surface.points.Add(placement.MultiplyPoint3x4(points[vertex]));
                        surface.normals.Add(normalMatrix.MultiplyVector(normals[vertex]).normalized);
                        Vector4 tangent = tangents[vertex];
                        Vector3 direction = placement.MultiplyVector(tangent).normalized;
                        surface.tangents.Add(new Vector4(direction.x, direction.y, direction.z, tangent.w));
                        surface.uv.Add(uv[vertex]);
                        remap[vertex] = surface.points.Count;
                    }
                    surface.indices.Add(remap[vertex] - 1);
                }
                slots++;
            }
        }

        public void Flush(Transform root)
        {
            if (surfaces.Count == 0) return;
            sections++;
            foreach (var entry in surfaces)
            {
                var mesh = new Mesh { name = $"Bell facade {sections} - {entry.Key.name}" };
                owned.Add(mesh);
                entry.Value.Write(mesh);
                var item = new GameObject(mesh.name);
                item.transform.SetParent(root, false);
                item.AddComponent<MeshFilter>().sharedMesh = mesh;
                item.AddComponent<MeshRenderer>().sharedMaterial = entry.Key;
                triangles += (int)mesh.GetIndexCount(0) / 3;
                renderers++;
            }
            surfaces.Clear();
        }

        public void Check(int expected)
        {
            if (surfaces.Count != 0 || triangles != expected)
                throw new System.InvalidOperationException($"Incomplete Bell facade groups: {triangles}/{expected} triangles.");
            Debug.Log($"BELL facade sections={sections} sourceSlots={slots} groupedRenderers={renderers}");
        }

        sealed class Surface
        {
            public readonly List<Vector3> points = new(), normals = new();
            public readonly List<Vector4> tangents = new();
            public readonly List<Vector2> uv = new();
            public readonly List<int> indices = new();

            public void Write(Mesh mesh)
            {
                if (points.Count > 65535) mesh.indexFormat = IndexFormat.UInt32;
                mesh.SetVertices(points);
                mesh.SetNormals(normals);
                mesh.SetTangents(tangents);
                mesh.SetUVs(0, uv);
                // BellBakeAssets generates UV2 once on the complete group, before lighting.
                mesh.SetTriangles(indices, 0);
            }
        }
    }
}
#endif
