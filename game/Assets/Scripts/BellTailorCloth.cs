using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace DetectiveCity
{
    // A single mipmapped atlas for the cast, including trimmings and hair.
    internal sealed class BellTailorCloth
    {
        internal const int Trouser = 5, Boot = 6, Felt = 7, Collar = 8, Brass = 9,
            Facing = 10, Apron = 11, Wine = 12, Hide = 13, Band = 14, Paper = 15,
            Chestnut = 16, Pewter = 17, Raven = 18, Auburn = 19, Grain = 20,
            Piping = 21, Stitching = 22, Tweed = 23, Moss = 24, Plaid = 25, Fruit = 26;
        // Two unused cells in the last column give the long coat twice the vertical resolution.
        const int Wool = 27;
        readonly List<Vector3> points = new();
        readonly List<Vector2> uv = new();
        readonly List<BoneWeight> skin = new();
        readonly List<int> tris = new();

        internal static Material Create(BellStreet owner)
        {
            Color32[] colours = {
                new(40,47,57,255), new(32,42,61,255), new(91,52,55,255), new(80,83,76,255),
                new(108,83,60,255), new(51,48,49,255), new(47,32,27,255), new(32,31,37,255),
                new(222,211,184,255), new(206,164,96,255), new(51,56,63,255), new(168,148,119,255),
                new(87,28,26,255), new(86,50,32,255), new(24,22,22,255), new(236,211,164,255),
                new(68,41,29,255), new(90,79,72,255), new(37,29,26,255), new(111,59,38,255),
                new(84,48,29,255), new(72,43,30,255), new(180,133,81,255), new(108,88,65,255),
                new(38,64,53,255), new(101,48,46,255), new(186,68,29,255)
            };
            const int width = 512, height = 1024;
            var map = new Texture2D(width, height, TextureFormat.RGBA32, true)
                { name = "Clockmaker Street wool and leather", wrapMode = TextureWrapMode.Clamp };
            owner.Own(map);
            var pixels = new Color32[width * height];
            var grain = new System.Random(1890);
            for (int y = 0; y < height; y++)
            for (int x = 0; x < width; x++)
            {
                int tile = (x >> 7) + (y >> 7) * 4;
                float fibre = (float)grain.NextDouble() - .5f;
                if (tile == Wool || tile == Wool + 4)
                {
                    Color wool = colours[(int)BellOutfit.Detective];
                    float thread = ((x + y) & 3) < 2 ? .012f : -.012f;
                    // The hem holds rain while the shoulder picks up a fine herringbone.
                    float selvage = ((x / 8) % 2 == 0 ? x + y : x - y + 1024) % 6;
                    float nap = Mathf.PerlinNoise(.075f*x, .024f*y);
                    float heightInPanel = (y - 768) / 256f;
                    float rain = 1 - Mathf.SmoothStep(0, 1, Mathf.Clamp01((heightInPanel + .09f*nap) * 4));
                    float dye = 1.08f + fibre * .19f + thread + (selvage - 2.5f)*.022f
                        + .18f*(nap - .5f) - rain*.29f;
                    pixels[y * width + x] = new Color(wool.r*dye, wool.g*dye, wool.b*dye, 1);
                    continue;
                }
                int slant = (x/12)%2 == 0 ? y : -y;
                float twill = ((x + slant + 1024) % 5 < 2 ? .075f : -.042f);
                float value = tile < 6 || tile == Apron || tile >= Tweed ? 1 + fibre * .34f + twill : 1 + fibre * .11f;
                if (tile == (int)BellOutfit.Clerk && ((x % 24 < 2) || (y % 24 < 2))) value *= .76f;
                Color c = colours[Mathf.Min(tile, Fruit)];
                if (tile >= Chestnut && tile <= Auburn)
                    value += .28f*Mathf.Sin(x*2.18f + Mathf.Sin(y*.09f)) + .21f*fibre;
                if (tile == Grain || tile == Piping)
                {
                    float patina = Mathf.PerlinNoise(x*.055f, y*.062f);
                    float edge = Mathf.Abs((x%128)-64)/54f;
                    value += .58f*(patina-.5f) + .32f*fibre + .26f*Mathf.Pow(edge, 5);
                    if ((x + y*5)%89 < 2 && patina > .62f) value += .32f;
                }
                if (tile == Felt || tile == Facing || tile == Band)
                    value += .22f*fibre + .16f*(Mathf.PerlinNoise(x*.13f,y*.24f)-.5f);
                if (tile == Band && y%3 == 0) value *= .78f;
                if (tile == Wine)
                {
                    value *= .94f+.09f*Mathf.Sin((x+y)*.9f)+.17f*fibre;
                    if ((x+y)%15 == 0 && y%8 <= 1) c = new Color32(159,107,69,255);
                }
                if (tile == Hide)
                {
                    c = new Color32(58,34,26,255);
                    value += .27f*fibre + .4f*(Mathf.PerlinNoise(.11f*x,.16f*y)-.5f);
                }
                if (tile == Fruit)
                    value *= .91f + .42f*(Mathf.PerlinNoise(x*.16f,y*.04f)-.5f) + .14f*fibre;
                if (tile == Plaid && (x%32 < 10 || y%32 < 10)) c = new Color32(41,57,68,255);
                if (tile == Plaid && (x%32 == 13 || y%32 == 13)) c = new Color32(175,144,96,255);
                pixels[y * width + x] = new Color(c.r * value, c.g * value, c.b * value, 1);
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

        internal static Vector2 Leather(float u, float v) =>
            new((Hide%4+.08f+.84f*u)/4,(Hide/4+.08f+.84f*v)/8);

        void Stitch(int tile, Vector3 point, BoneWeight weight, float u, float v)
        {
            points.Add(point);
            skin.Add(weight);
            bool wool = tile == (int)BellOutfit.Detective;
            if (wool) tile = Wool;
            float height = wool ? 1.84f : .84f;
            uv.Add(new Vector2((tile % 4 + .08f + .84f*u) / 4, (tile / 4 + .08f + height*v) / 8));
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

        internal void Cord(int tile, BoneWeight bind, Vector3 guide, Vector3[] path,
            float[] radii, int sides = 6)
        {
            for (int i = 0; i < path.Length; i++)
            {
                var axis = (path[Math.Min(i+1,path.Length-1)] - path[Math.Max(0,i-1)]).normalized;
                var u = Vector3.Cross(guide, axis).normalized;
                var v = Vector3.Cross(axis, u);
                Row(tile, sides, (float)i/(path.Length-1), t => {
                    float angle = t * 2 * Mathf.PI;
                    return path[i] + radii[i]*(u*Mathf.Cos(angle) + v*Mathf.Sin(angle));
                }, _ => bind);
            }
        }

        internal void Button(int tile, Vector3 centre, BoneWeight weight, float radius)
        {
            Oval(tile, centre - Vector3.up * radius, weight, 8, 0, .001f, .001f);
            Oval(tile, centre, weight, 8, .5f, radius, radius);
            Oval(tile, centre + Vector3.up * radius, weight, 8, 1, .001f, .001f);
        }

        internal Mesh Finish(Transform[] bones, Transform root, string label)
        {
            var mesh = FinishProp(label);
            mesh.boneWeights = skin.ToArray();
            mesh.bindposes = Array.ConvertAll(bones, b => b.worldToLocalMatrix * root.localToWorldMatrix);
            return mesh;
        }

        internal Mesh FinishProp(string label)
        {
            var mesh = new Mesh { name = label };
            mesh.SetVertices(points);
            mesh.SetUVs(0, uv);
            mesh.SetTriangles(tris, 0);
            mesh.RecalculateNormals();
            return mesh;
        }
    }
}
