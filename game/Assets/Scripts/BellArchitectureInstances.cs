using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace DetectiveCity
{
    // One turned iron spindle, shared across eight uphill railing panels.
    internal sealed class BellArchitectureInstances
    {
        readonly BellStreet street;
        readonly Matrix4x4[] matrices = new Matrix4x4[8 * 11];
        readonly Material iron;
        Material ordinary;
        readonly Mesh spindle;
        bool reported;
        public int Count { get; private set; }
        public int Batches { get; private set; }

        public static Material CreateIron()
        {
            var material = new Material(Shader.Find("Universal Render Pipeline/Lit"))
                { name = "Bell terrace iron", enableInstancing = true };
            material.SetColor("_BaseColor", new Color32(35, 39, 40, 255));
            material.SetFloat("_Smoothness", .48f);
            return material;
        }

        public BellArchitectureInstances(BellStreet street)
        {
            this.street = street;
            iron = street.TerraceIron;
            if (!iron || !iron.enableInstancing)
                throw new System.InvalidOperationException("Rebuild the Bell scene with its instanced terrace material.");
            spindle = Cast();
            street.Own(spindle);
            int i = 0;
            for (int panel = 0; panel < 8; panel++)
            for (int bar = 1; bar <= 11; bar++)
            {
                float z = 6 + 2 * panel + bar / 6f;
                matrices[i++] = street.transform.localToWorldMatrix *
                    Matrix4x4.Translate(new Vector3(5 + BellStreet.Offset(z), 2.41f + BellStreet.Height(z), z));
            }

            // Synchronous Editor captures can render hundreds of times in a single frame.
            // A persistent combined copy avoids accumulating one-frame draw submissions.
            if (!Application.isPlaying)
            {
                var parts = new CombineInstance[matrices.Length];
                for (int j = 0; j < parts.Length; j++)
                    parts[j] = new CombineInstance { mesh = spindle, transform = street.transform.worldToLocalMatrix * matrices[j] };
                var combined = new Mesh { name = "Editor terrace" };
                combined.CombineMeshes(parts);
                street.Own(combined);
                var go = new GameObject("Ironwork for stills");
                go.transform.SetParent(street.transform, false);
                go.AddComponent<MeshFilter>().sharedMesh = combined;
                go.AddComponent<MeshRenderer>().sharedMaterial = iron;
            }
        }

        public void Submit()
        {
            Count = Batches = 0;
            if (!Application.isPlaying || !street.View) return;
            bool useBatch = street.UseInstancing && SystemInfo.supportsInstancing;
            if (!useBatch && !ordinary)
            {
                // The benchmark must never mutate the saved scene material.
                ordinary = new Material(iron) { enableInstancing = false };
                street.Own(ordinary);
            }
            var draw = new RenderParams(useBatch ? iron : ordinary)
            {
                camera = street.View, shadowCastingMode = ShadowCastingMode.On,
                worldBounds = new Bounds(street.transform.TransformPoint(6.6f, 3.7f, 14), new Vector3(3.6f, 3f, 16.3f)),
                receiveShadows = true, lightProbeUsage = LightProbeUsage.Off
            };
            if (useBatch)
            {
                Graphics.RenderMeshInstanced(draw, spindle, 0, matrices, matrices.Length);
                Count = matrices.Length;
                Batches = 1;
            }
            else
            {
                foreach (var matrix in matrices) Graphics.RenderMesh(draw, spindle, 0, matrix);
            }
            if (reported) return;
            reported = true;
            Debug.Log($"BELL terrace submitted {Count} instances in {Batches} instanced calls. " +
                $"Requested={street.UseInstancing}, supported={SystemInfo.supportsInstancing}, mesh={spindle.name}");
        }

        static Mesh Cast()
        {
            const int sides = 8;
            Vector2[] profile = { new(.035f, 0), new(.035f, .10f), new(.016f, .15f),
                new(.013f, .67f), new(.034f, .73f), new(.013f, .79f), new(.013f, 1.06f),
                new(.03f, 1.085f), new(.018f, 1.10f), new(.041f, 1.14f), new(.002f, 1.24f) };
            var vertices = new List<Vector3>();
            var indices = new List<int>();
            for (int r = 0; r < profile.Length; r++)
            for (int j = 0; j < sides; j++)
            {
                float a = j * 2 * Mathf.PI / sides;
                var p = profile[r];
                vertices.Add(new Vector3(p.x * Mathf.Cos(a), p.y, p.x * Mathf.Sin(a)));
                if (r == 0) continue;
                int i = (r - 1) * sides + j, next = (r - 1) * sides + (j + 1) % sides;
                indices.Add(i); indices.Add(i + sides); indices.Add(next);
                indices.Add(next); indices.Add(i + sides); indices.Add(next + sides);
            }
            var mesh = new Mesh { name = "Bell cast finial" };
            mesh.SetVertices(vertices);
            mesh.SetTriangles(indices, 0);
            mesh.RecalculateNormals();
            return mesh;
        }
    }
}
