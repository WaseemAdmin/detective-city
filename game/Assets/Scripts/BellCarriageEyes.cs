using System.Collections.Generic;
using UnityEngine;

namespace DetectiveCity
{
    // Small curved caps on the existing sockets, in the oriented Clydesdale's metre space.
    internal sealed class BellCarriageEyes
    {
        const int Sides = 24;
        readonly List<Vector3> vertices = new();
        readonly List<int> cornea = new(), lids = new(), sky = new();

        public void Fit(BellStreet street, Transform frame, Transform skull, BellCarriageMuzzle muzzle)
        {
            Eye(-1);
            Eye(1);
            Nose(-1, muzzle);
            Nose(1, muzzle);
            var mesh = new Mesh { name = "Clydesdale | eyes and muzzle", subMeshCount = 3 };
            street.Own(mesh);
            mesh.SetVertices(vertices);
            mesh.SetTriangles(cornea, 0);
            mesh.SetTriangles(lids, 1);
            mesh.SetTriangles(sky, 2);
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();

            var eyes = new GameObject(mesh.name);
            eyes.transform.SetParent(frame, false);
            eyes.transform.SetParent(skull, true);
            eyes.AddComponent<MeshFilter>().sharedMesh = mesh;
            var renderer = eyes.AddComponent<MeshRenderer>();
            renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            var reflection = Finish("Sky catchlight", new Color32(180, 202, 218, 255), .65f);
            reflection.EnableKeyword("_EMISSION");
            reflection.SetColor("_EmissionColor", new Color(.32f, .42f, .51f));
            renderer.sharedMaterials = new[] {
                Finish("Wet dark iris", new Color32(25, 16, 12, 255), .94f),
                Finish("Bay eyelid", new Color32(68, 37, 29, 255), .38f),
                reflection
            };

            Material Finish(string name, Color colour, float smoothness)
            {
                var material = new Material(Shader.Find("Universal Render Pipeline/Lit")) { name = name };
                street.Own(material);
                material.SetColor("_BaseColor", colour);
                material.SetFloat("_Smoothness", smoothness);
                return material;
            }
        }

        // Reuse the eye and lid finishes so the moist lining and lip need no extra draw.
        void Nose(int side, BellCarriageMuzzle muzzle)
        {
            int centre = vertices.Count;
            vertices.Add(muzzle.Nostril(side, 0, 0, .002f));
            for (int ring = 1; ring <= 6; ring++)
            {
                int start = vertices.Count;
                float radius = ring * .21f;
                float height = ring switch { 4 => .004f, 5 => .006f, 6 => -.003f, _ => .0025f };
                for (int i = 0; i < Sides; i++)
                {
                    float angle = -side * i * (2 * Mathf.PI / Sides);
                    vertices.Add(muzzle.Nostril(side, radius * Mathf.Cos(angle), radius * Mathf.Sin(angle), height));
                }
                if (ring == 1) Fan(cornea, centre, start, Sides);
                else Join(ring <= 4 ? cornea : lids, start);
            }
            muzzle.Lip(side, vertices, cornea);
        }

        void Eye(int side)
        {
            // Tangent plane measured on the cheek between the noseband and browband.
            Vector3 Surface(float z, float y, float depth) =>
                new(side * (.121f + .65f * z + .30f * y + depth), 2.009f + y, -1.038f + z);

            int centre = vertices.Count;
            vertices.Add(Surface(0, 0, .011f));
            for (int ring = 1; ring <= 6; ring++)
            {
                int start = vertices.Count;
                float r = ring switch { 5 => 1.105f, 6 => 1.31f, _ => ring * .25f };
                for (int i = 0; i < Sides; i++)
                {
                    float angle = -side * i * (2 * Mathf.PI / Sides);
                    float u = Mathf.Cos(angle), v = Mathf.Sin(angle);
                    float y = .003f * u + (v > 0 ? .016f : .012f) * v * (1 - .3f * u * u);
                    float depth = ring switch {
                        5 => .005f + .002f * Mathf.Max(v, 0),
                        6 => -.005f, // Bury the outer edge in the coat.
                        _ => .011f - .0075f * r * r
                    };
                    vertices.Add(Surface(.024f * r * u, y * r, depth));
                }
                if (ring == 1) Fan(cornea, centre, start, Sides);
                else Join(ring <= 4 ? cornea : lids, start);
            }

            // A small, cool oval on the upper forward quadrant of the wet surface.
            int glint = vertices.Count;
            vertices.Add(Surface(-.005f, .004f, .0114f));
            for (int i = 0; i < 12; i++)
            {
                float angle = -side * i * Mathf.PI / 6;
                float z = -.005f + .0032f * Mathf.Cos(angle);
                float y = .004f + .0022f * Mathf.Sin(angle);
                float u = z / .024f, v = (y - .003f * u) / .016f;
                vertices.Add(Surface(z, y, .0115f - .0075f * (u * u + v * v)));
            }
            Fan(sky, glint, glint + 1, 12);
        }

        static void Fan(List<int> triangles, int centre, int start, int count)
        {
            for (int i = 0; i < count; i++)
            {
                triangles.Add(centre);
                triangles.Add(start + i);
                triangles.Add(start + (i + 1) % count);
            }
        }

        static void Join(List<int> triangles, int start)
        {
            for (int i = 0; i < Sides; i++)
            {
                int a = start + i, b = start + (i + 1) % Sides;
                triangles.Add(a - Sides); triangles.Add(a); triangles.Add(b);
                triangles.Add(a - Sides); triangles.Add(b); triangles.Add(b - Sides);
            }
        }
    }
}
