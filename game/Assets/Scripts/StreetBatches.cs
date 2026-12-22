using System.Linq;
using UnityEngine;

namespace DetectiveCity
{
    // Combine only static primitives. Leave tiled surfaces, colliders and imported props intact.
    internal sealed class StreetBatches : MonoBehaviour
    {
        readonly System.Collections.Generic.List<Mesh> owned = new();

        public void Combine(Transform root)
        {
            var pieces = root.GetComponentsInChildren<MeshRenderer>()
                .Where(r => r.enabled && r.sharedMaterial)
                .Select(r => (renderer: r, mesh: r.TryGetComponent<MeshFilter>(out var filter) ? filter.sharedMesh : null))
                .Where(p => p.mesh && p.mesh.isReadable && (p.mesh.name == "Cube" || p.mesh.name == "Cylinder"))
                .Where(p => !p.renderer.HasPropertyBlock() || p.renderer.sharedMaterial.name == "Canvas")
                .GroupBy(p => (p.renderer.sharedMaterial, zone: Mathf.FloorToInt(p.renderer.bounds.center.z / 12),
                    tint: Tint(p.renderer)));
            foreach (var group in pieces)
            {
                var parts = group.ToArray();
                if (parts.Length < 3 || parts.Sum(p => p.mesh.vertexCount) > 65000) continue;
                var mesh = new Mesh { name = "Static " + group.Key.sharedMaterial.name };
                owned.Add(mesh);
                mesh.CombineMeshes(parts.Select(p => new CombineInstance
                {
                    mesh = p.mesh, transform = transform.worldToLocalMatrix * p.renderer.localToWorldMatrix
                }).ToArray());
                var batch = new GameObject(mesh.name);
                batch.transform.SetParent(transform, false);
                batch.AddComponent<MeshFilter>().sharedMesh = mesh;
                var renderer = batch.AddComponent<MeshRenderer>();
                renderer.sharedMaterial = group.Key.sharedMaterial;
                var properties = new MaterialPropertyBlock();
                parts[0].renderer.GetPropertyBlock(properties);
                if (!properties.isEmpty) renderer.SetPropertyBlock(properties);
                foreach (var piece in parts) piece.renderer.enabled = false;
            }
        }

        static Color Tint(Renderer renderer)
        {
            if (!renderer.HasPropertyBlock()) return Color.clear;
            var block = new MaterialPropertyBlock();
            renderer.GetPropertyBlock(block);
            return block.GetColor("_BaseColor");
        }

        void OnDestroy()
        {
            foreach (var mesh in owned) Destroy(mesh);
        }
    }
}
