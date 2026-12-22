using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace DetectiveCity
{
    // One shared, mipmapped set of fabric swatches. The five coat colours
    // correspond to BellOutfit. Reserve a gutter between neighbouring swatches.
    internal sealed class BellTailorCloth
    {
        internal const int Trouser = 5, Boot = 6, Felt = 7, Collar = 8, Brass = 9,
            Facing = 10, Apron = 11, Wine = 12, Hide = 13, Band = 14, Paper = 15;
        readonly List<Vector3> points = new();
        readonly List<Vector2> uv = new();
        readonly List<BoneWeight> skin = new();
        readonly List<int> tris = new();

        internal static Material Create(BellStreet owner)
        {
            Color32[] colours = {
                new(56,56,64,255), new(32,42,61,255), new(91,52,55,255), new(80,83,76,255),
                new(108,83,60,255), new(51,48,49,255), new(47,32,27,255), new(32,31,37,255),
                new(222,211,184,255), new(206,164,96,255), new(71,68,73,255), new(168,148,119,255),
                new(113,45,36,255), new(86,50,32,255), new(24,22,22,255), new(236,211,164,255)
            };
            const int size = 512;
            var map = new Texture2D(size, size, TextureFormat.RGBA32, true)
                { name = "Clockmaker Street wool and leather", wrapMode = TextureWrapMode.Clamp };
            owner.Own(map);
            var pixels = new Color32[size * size];
            var grain = new System.Random(1890);
            for (int y = 0; y < size; y++)
            for (int x = 0; x < size; x++)
            {
                int tile = (x >> 7) + (y >> 7) * 4;
                float fibre = (float)grain.NextDouble() - .5f;
                float twill = ((x + y * 2) % 6 < 3 ? .048f : -.048f);
                float value = tile < 6 || tile == Apron ? 1 + fibre * .49f + twill : 1 + fibre * .11f;
                if (tile == (int)BellOutfit.Clerk && ((x % 24 < 2) || (y % 24 < 2))) value *= .76f;
                Color c = colours[tile];
                pixels[y * size + x] = new Color(c.r * value, c.g * value, c.b * value, 1);
            }
            map.SetPixels32(pixels);
            map.Apply(true, true);
            var cloth = new Material(Shader.Find("Universal Render Pipeline/Lit")) { name = "Old Town tailoring" };
            owner.Own(cloth);
            cloth.SetTexture("_BaseMap", map);
            cloth.SetFloat("_Smoothness", .19f);
            cloth.SetFloat("_Cull", (float)CullMode.Off);
            return cloth;
        }

        void Stitch(int tile, Vector3 point, BoneWeight weight, float u, float v)
        {
            points.Add(point);
            skin.Add(weight);
            uv.Add(new Vector2((tile % 4 + .08f + .84f*u) / 4, (tile / 4 + .08f + .84f*v) / 4));
        }

        // Rows advance up the figure. Use separate open panels for the coat vents.
        internal void Row(int tile, int count, float v, Func<float, Vector3> shape,
            Func<float, BoneWeight> weight)
        {
            int start = points.Count;
            for (int i = 0; i <= count; i++)
            {
                float t = (float)i / count;
                Stitch(tile, shape(t), weight(t), t, v);
                if (v <= 0 || i == 0) continue;
                int c = start + i, a = c - count - 2;
                tris.Add(a); tris.Add(a+1); tris.Add(c);
                tris.Add(a); tris.Add(c); tris.Add(c-1);
            }
        }

        // Join opposing points across the sole so the underside follows the
        // instep and flexes at the same joints as the welt.
        internal void CloseSole(int sides)
        {
            int start = points.Count - sides - 1;
            for (int i = 0; i < sides/2; i++)
            {
                int a = start+i, b = start+sides-i;
                if (i > 0) { tris.Add(a); tris.Add(b); tris.Add(b-1); }
                if (a+1 < b-1) { tris.Add(a); tris.Add(b-1); tris.Add(a+1); }
            }
        }

        internal void Oval(int tile, Vector3 centre, BoneWeight weight, int sides,
            float v, float width, float depth, float curl = 0)
        {
            Row(tile, sides, v, t => {
                float a = Mathf.PI * (2*t - 1);
                float x = Mathf.Sin(a);
                return centre + new Vector3(width*x, curl*x*x, depth*Mathf.Cos(a));
            }, _ => weight);
        }

        internal void Flap(int tile, BoneWeight lower, BoneWeight upper,
            Vector3 a, Vector3 b, Vector3 c, Vector3 d)
        {
            Row(tile, 1, 0, t => Vector3.Lerp(a, b, t), _ => lower);
            Row(tile, 1, 1, t => Vector3.Lerp(c, d, t), _ => upper);
        }

        internal void Button(int tile, Vector3 centre, BoneWeight weight, float radius)
        {
            Oval(tile, centre - Vector3.up * radius, weight, 8, 0, .001f, .001f);
            Oval(tile, centre, weight, 8, .5f, radius, radius);
            Oval(tile, centre + Vector3.up * radius, weight, 8, 1, .001f, .001f);
        }

        internal Mesh Finish(Transform[] bones, Transform root, string label)
        {
            var mesh = new Mesh { name = label };
            mesh.SetVertices(points);
            mesh.SetUVs(0, uv);
            mesh.SetTriangles(tris, 0);
            mesh.boneWeights = skin.ToArray();
            mesh.bindposes = Array.ConvertAll(bones, b => b.worldToLocalMatrix * root.localToWorldMatrix);
            mesh.RecalculateNormals();
            return mesh;
        }
    }
}
