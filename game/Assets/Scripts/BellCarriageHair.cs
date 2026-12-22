using System.Collections.Generic;
using UnityEngine;

namespace DetectiveCity
{
    // Shallow, overlapping locks share a single opaque draw and the horse's skeleton.
    internal sealed class BellCarriageHair
    {
        readonly List<Vector3> points = new();
        readonly List<Vector2> uv = new();
        readonly List<BoneWeight> weights = new();
        readonly List<int> triangles = new();
        readonly System.Random seed = new(1890);

        float Pick(float min, float max) => Mathf.Lerp(min, max, (float)seed.NextDouble());

        public void Fit(BellStreet street, SkinnedMeshRenderer coat, Transform[] bones, Matrix4x4[] bind)
        {
            Mane(1);
            Mane(-1);
            Tail();
            for (int i = 0; i < 4; i++) Feathers(i);

            var mesh = new Mesh { name = "Clydesdale | silver guard hair" };
            street.Own(mesh);
            mesh.SetVertices(points);
            mesh.SetUVs(0, uv);
            mesh.SetTriangles(triangles, 0);
            mesh.RecalculateNormals();
            mesh.bindposes = bind;
            mesh.boneWeights = weights.ToArray();
            var hair = new GameObject(mesh.name).AddComponent<SkinnedMeshRenderer>();
            hair.transform.SetParent(coat.transform, false);
            hair.rootBone = coat.rootBone;
            hair.bones = bones;
            hair.quality = SkinQuality.Bone4;
            hair.sharedMesh = mesh;
            hair.sharedMaterial = Fibre(street);
            hair.localBounds = coat.localBounds;
        }

        void Mane(int side)
        {
            const int locks = 42;
            for (int layer = 0; layer < 2; layer++)
            for (int i = 0; i < locks; i++)
            {
                float u = (i + .5f * layer + Pick(-.28f, .28f)) / locks;
                float z = Mathf.Lerp(-.79f, -.327f, u);
                float crest = 2.216f - u * (.086f + .162f * u);
                float reach = .345f + .086f * Mathf.Sin(u * Mathf.PI) - .082f * layer + Pick(-.042f, .045f);
                float spread = .18f + .062f * u + .009f * layer;
                float sweep = .047f + .023f * Mathf.Sin(13 * u) + Pick(-.01f, .01f);
                Vector3 a = new(.027f * side, crest - .028f, z);
                Vector3 b = new(.163f * side, crest + Pick(.021f, .04f), z - .012f);
                Vector3 c = new((spread + .058f) * side, crest - reach * .55f, z + sweep + .051f);
                Vector3 d = new((spread + Pick(.009f, .033f)) * side, crest - reach, z + sweep);
                Lock(a, b, c, d, Vector3.forward * side, Pick(.009f, .016f), -1);
            }
        }

        void Tail()
        {
            for (int i = 0; i < 44; i++)
            {
                float angle = i * 2.4f;
                Vector3 outwards = new(Mathf.Sin(angle), 0, Mathf.Cos(angle));
                Vector3 width = Vector3.Cross(outwards, Vector3.up);
                Vector3 a = new(0, 1.47f, 1.141f);
                Vector3 b = new Vector3(0, 1.31f, 1.28f) + .204f * outwards;
                Vector3 c = new Vector3(0, .67f, 1.182f) + .138f * outwards + width * Pick(-.05f, .05f);
                Vector3 d = new Vector3(0, Pick(.195f, .49f), 1.215f) + outwards * Pick(.046f, .126f);
                Lock(a, b, c, d, width, Pick(.015f, .025f), 4);
            }
        }

        void Feathers(int index)
        {
            bool front = index % 2 == 1;
            Vector3 axis = new(index < 2 ? .218f : -.218f, 0, front ? -.227f : 1.021f);
            for (int i = 0; i < 46; i++)
            {
                float angle = i * 2.4f + Pick(-.045f, .045f);
                Vector3 dir = new(Mathf.Sin(angle), 0, Mathf.Cos(angle));
                Vector3 across = Vector3.Cross(dir, Vector3.up);
                float heel = .5f + .5f * dir.z;
                float fall = Pick(.066f, .127f) + .045f * (1 - heel);
                float spread = (front ? .117f : .105f) + .026f * heel;
                Vector3 a = axis + dir * .056f + Vector3.up * Pick(.294f, .389f);
                Vector3 b = axis + dir * .106f + new Vector3(0, .252f, -.009f);
                Vector3 c = axis + dir * (spread + .017f) + new Vector3(0, .151f, -.049f)
                    + across * Pick(-.017f, .017f);
                Vector3 d = axis + dir * (spread + Pick(-.009f, .011f))
                    + new Vector3(0, fall, -.107f + .59f * (fall - .07f)) + across * Pick(-.019f, .019f);
                Lock(a, b, c, d, across, Pick(.005f, .01f), BellCarriageLeg.Start + index * BellCarriageLeg.Count);
            }
        }

        void Lock(Vector3 a, Vector3 b, Vector3 c, Vector3 d, Vector3 across, float width, int bone)
        {
            // A slight arch keeps neighbouring fibres in similar light across each lock.
            const int rows = 10;
            float u = Pick(0, 1);
            float curl = Pick(.28f, .65f) * width;
            for (int j = 0; j <= rows; j++)
            {
                float t = j / (float)rows, v = 1 - t;
                Vector3 p = v*v*v*a + 3*v*v*t*b + 3*v*t*t*c + t*t*t*d;
                Vector3 tangent = v*v*(b-a) + 2*v*t*(c-b) + t*t*(d-c);
                Vector3 outward = Vector3.Cross(across, tangent).normalized;
                float r = width * (1 - .965f * Mathf.SmoothStep(0, 1, (t - .27f) / .73f));
                p += across * (curl * Mathf.Sin(8*t + u*13) * t);
                int start = points.Count;
                var weight = Influence(bone, p);
                for (int k = 0; k < 3; k++)
                {
                    Vector3 offset = k == 1 ? .105f * outward : (k - 1) * across;
                    points.Add(p + r * offset);
                    weights.Add(weight);
                    float row = bone >= BellCarriageLeg.Start ? .515f : .015f;
                    uv.Add(new Vector2(u + .046f * k, row + .47f * t));
                    if (j == 0 || k == 0) continue;
                    int x = start + k - 1, y = x + 1;
                    triangles.Add(x - 3); triangles.Add(y - 3); triangles.Add(y);
                    triangles.Add(y); triangles.Add(x); triangles.Add(x - 3);
                }
            }
        }

        static BoneWeight Influence(int bone, Vector3 p)
        {
            if (bone < 0) return BellCarriageClyde.Weight(p);
            if (bone == 4) return new BoneWeight { boneIndex0 = bone, weight0 = 1 };
            // Roots follow the lower leg. The tips sweep with the hoof below the fetlock.
            return BellCarriageClyde.Ordered(BellCarriageLeg.Lower(bone, p.y));
        }

        static Material Fibre(BellStreet street)
        {
            const int size = 128;
            var map = new Texture2D(size, 2 * size, TextureFormat.RGB24, true) { name = "Flaxen fibres" };
            street.Own(map);
            map.wrapModeV = TextureWrapMode.Clamp;
            var pixels = new Color32[2 * size * size];
            for (int i = 0; i < size * size; i++)
            {
                float t = (i / size) / (size - 1f);
                float x = i % size + 1.4f * Mathf.Sin(t * 6f);
                float strand = Mathf.PerlinNoise(x * .62f, t * 2.1f);
                float root = Mathf.SmoothStep(0, 1, t / .38f);
                float tip = Mathf.SmoothStep(0, 1, (t - .59f) / .41f);
                float value = 130 + 49 * strand + 9 * Mathf.Sin(x * 2.75f) + 28 * root - 32 * tip;
                byte light = (byte)Mathf.Clamp(value, 0, 255);
                pixels[i] = new Color32(light, (byte)(light * .966f), (byte)(light * .893f), 255);
                // Keep the fine lower hair close to the pale socks, with a stained distal edge.
                byte sock = (byte)(219 + 19 * strand + 5 * root - 19 * tip);
                pixels[i + size * size] = new Color32(sock, (byte)(sock * .984f), (byte)(sock * .95f), 255);
            }
            map.SetPixels32(pixels);
            map.Apply(true, true);
            var material = new Material(Shader.Find("Universal Render Pipeline/Lit")) { name = map.name };
            street.Own(material);
            material.SetTexture("_BaseMap", map);
            material.SetFloat("_Smoothness", .13f);
            return material;
        }
    }
}
