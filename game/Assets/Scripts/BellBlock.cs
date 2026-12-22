using System.Collections.Generic;
using UnityEngine;

namespace DetectiveCity
{
    internal sealed class BellBlock
    {
        readonly BellGeometry g;
        readonly Material road, flags, stone, ashlar, slate, iron, glass, glow, wine, pine, frame, lettering;
        const float Grade = .075f;
        static float Height(float z) => Mathf.Max(0, z - 6) * Grade;

        public BellBlock(BellGeometry geometry, Texture2D[] scans, List<Object> owned)
        {
            g = geometry;
            Material Scan(string id, float metres, Color colour, bool wet = false)
            {
                var m = new Material(Resources.Load<Shader>("HarbourMasonry")) { name = id };
                owned.Add(m);
                Texture2D Map(string suffix) => System.Array.Find(scans, t => t.name == $"{id}_{suffix}_2k");
                m.SetTexture("_BaseMap", Map("diff"));
                m.SetTexture("_OcclusionMap", Map("arm"));
                m.SetTexture("_BumpMap", Map("nor_gl"));
                m.SetFloat("_Metres", metres);
                m.SetFloat("_Smoothness", wet ? 1.15f : .39f);
                m.SetFloat("_BumpScale", wet ? 1.1f : .86f);
                m.SetColor("_BaseColor", colour);
                return m;
            }
            Material Finish(string name, Color32 tint, float polish)
            {
                var m = new Material(Shader.Find("Universal Render Pipeline/Lit")) { name = name };
                owned.Add(m);
                m.SetColor("_BaseColor", tint);
                m.SetFloat("_Smoothness", polish);
                return m;
            }

            road = Scan("cobblestone_floor_02", 2.4f, new Color(.69f, .71f, .79f), true);
            flags = Scan("stone_floor", 2.85f, new Color(.84f, .8f, .77f), true);
            stone = Scan("old_stone_wall_02", 3.8f, new Color(.76f, .72f, .68f));
            ashlar = Scan("old_stone_wall_02", 3.1f, new Color(.96f, .87f, .76f));
            slate = Finish("Slate", new Color32(58, 61, 70, 255), .42f);
            iron = Finish("Lamp black", new Color32(32, 31, 34, 255), .44f);
            glass = Finish("Reflected sky", new Color32(68, 78, 90, 255), .88f);
            glow = Finish("Gas mantle", new Color32(255, 193, 107, 255), .36f);
            glow.EnableKeyword("_EMISSION");
            glow.SetColor("_EmissionColor", new Color(1.6f, .66f, .16f));
            wine = Finish("Oxide red", new Color32(99, 42, 36, 255), .35f);
            pine = Finish("Painted pine", new Color32(37, 54, 51, 255), .38f);
            frame = Finish("Limestone", new Color32(163, 148, 128, 255), .24f);
            lettering = new Material(Resources.Load<Shader>("StreetLettering"));
            owned.Add(lettering);
        }

        public void Build(Transform root)
        {
            Street(-10, 6);
            Street(6, 46);
            g.Box(stone, new(0, 2, -10.2f), new(10, 5, .4f), true);
            UpperGate(root);
            for (int z = -6; z <= 42; z += 8)
            {
                if (z != 18) Tenement(-1, z);
                if (z != 10 && z != 18 && z != 34) Tenement(1, z);
            }
            Bookseller(root);
            Terrace();
            Passage(-1, 18);
            Passage(1, 34);
            Tower();
            var socket = new GameObject("A - Clockmaker threshold").transform;
            socket.SetParent(root, false);
            socket.localPosition = new Vector3(5, .12f, 2);
            socket.localRotation = Quaternion.Euler(0, -90, 0);
            BellShop.Build(socket);
        }

        // Rotate the whole slab about its top centre so the flat and graded runs meet exactly.
        void Slab(Material m, float x, float width, float a, float b, float lift, float depth)
        {
            float pitch = -Mathf.Atan2(Height(b) - Height(a), b - a) * Mathf.Rad2Deg;
            var centre = new Vector3(x, (Height(a) + Height(b)) / 2 + lift, (a + b) / 2);
            centre -= Quaternion.Euler(pitch, 0, 0) * Vector3.up * (depth / 2);
            g.Box(m, centre, new(width, depth, (b - a) / Mathf.Cos(pitch * Mathf.Deg2Rad)), true, pitch);
        }

        void Street(int a, int b)
        {
            Slab(road, 0, 6.2f, a, b, 0, .28f);
            for (int side = -1; side <= 1; side += 2)
            {
                Slab(flags, side * 4.12f, 1.76f, a, b, .12f, .29f);
                Slab(ashlar, side * 3.15f, .18f, a, b, .125f, .25f);
                float angle = -Mathf.Atan2(Height(b) - Height(a), b - a) * Mathf.Rad2Deg;
                for (int z = a + 1; z < b; z++)
                {
                    g.Box(slate, new(side * 3.15f, Height(z) + .067f, z),
                        new(.185f, .12f, .013f), false, angle);
                    if ((z + 11 * side) % 9 != 0) continue;
                    for (int i = -4; i <= 4; i++)
                    {
                        float at = z + i * .056f;
                        g.Box(iron, new(side * 2.87f, Height(at) + .003f, at),
                            new(.34f, .01f, .032f), false, angle);
                    }
                }
            }
        }

        void Tenement(int side, int z)
        {
            float y = Height(z) + .12f;
            int seed = (z + 6) / 8 + (side > 0 ? 1 : 0);
            int floors = 2 + seed % 3;
            float h = 4.2f + floors * 2.9f;
            var wall = seed % 3 == 1 ? ashlar : stone;
            g.Box(wall, new(side * 8, y + h / 2 - .3f, z), new(6, h + .6f, 8), true);
            g.Box(ashlar, new(side * 4.92f, y + h, z), new(.39f, .28f, 8));
            g.Box(slate, new(side * 6.52f, y + h + .92f, z), new(3.94f, .18f, 8), false, 0, side * 30);
            g.Box(slate, new(side * 9.88f, y + h + .92f, z), new(3.94f, .18f, 8), false, 0, -side * 30);
            g.Box(wall, new(side * 8, y + h + 1.36f, z - 3.47f), new(1.85f, 3.15f, .78f));
            g.Box(ashlar, new(side * 8, y + h + 2.94f, z - 3.47f), new(2.1f, .17f, .97f));
            for (int i = -1; i <= 1; i++)
                g.Box(wine, new(side * 8 + i * .55f, y + h + 3.28f, z - 3.47f), new(.29f, .57f, .3f));

            for (int level = 0; level < floors; level++)
                for (int bay = -1; bay <= 1; bay++)
                    Sash(side, z + bay * 2.44f, y + 5.54f + level * 2.9f, (seed + bay + level * 3) % 9 == 4);
            if (side == 1 && z == 2) return;
            Shopfront(side, z, y, seed % 2 == 0 ? wine : pine);
            if (seed % 2 == 1) Lamp(side * 4.18f, y, z + 2.97f, side);
        }

        void Sash(int side, float z, float y, bool lit)
        {
            g.Box(iron, new(side * 4.96f, y, z), new(.11f, 1.98f, 1.16f));
            g.Box(lit ? glow : glass, new(side * 4.89f, y, z), new(.04f, 1.77f, .98f));
            for (int s = -1; s <= 1; s += 2)
            {
                g.Box(ashlar, new(side * 4.89f, y, z + s * .62f), new(.23f, 2, .14f));
                g.Box(ashlar, new(side * 4.87f, y + s * 1.02f, z), new(.32f, .15f, 1.49f));
                g.Box(iron, new(side * 4.85f, y + s * .44f, z), new(.05f, .032f, 1), detail: true);
            }
            g.Box(iron, new(side * 4.85f, y, z), new(.05f, 1.84f, .044f), detail: true);
            g.Box(iron, new(side * 4.84f, y, z), new(.07f, .075f, 1.03f));
        }

        void Shopfront(int side, float z, float y, Material paint)
        {
            g.Box(paint, new(side * 4.94f, y + 1.66f, z), new(.19f, 4.1f, 7.87f), true);
            g.Box(paint, new(side * 4.8f, y + 3.42f, z), new(.32f, .5f, 7.95f));
            g.Box(iron, new(side * 4.72f, y + 3.75f, z), new(.52f, .14f, 8));
            g.Box(ashlar, new(side * 4.86f, y + .1f, z), new(.35f, 1, 8), true);
            for (int bay = -1; bay <= 1; bay++)
            {
                float mid = z + bay * 2.55f;
                g.Box(bay == 0 ? iron : glass, new(side * 4.81f, y + 1.88f, mid), new(.11f, 2.42f, 2.24f));
                for (int k = -2; k <= 2; k++)
                    g.Box(paint, new(side * 4.72f, y + 1.89f, mid + k * .55f), new(.11f, 2.55f, k % 2 == 0 ? .094f : .04f));
                g.Box(paint, new(side * 4.71f, y + 2.49f, mid), new(.12f, .076f, 2.3f));
                g.Box(paint, new(side * 4.69f, y + .65f, mid), new(.24f, .13f, 2.39f));
            }
            g.Box(iron, new(side * 4.76f, y + 4.8f, z - 3.78f), new(.115f, 10, .12f));
        }

        void Bookseller(Transform root)
        {
            // Rows of cloth bindings in the two shallow display bays opposite the clockmaker.
            Material[] bindings = { wine, pine, slate, frame, iron };
            foreach (float mid in new[] { -.55f, 4.55f })
            {
                for (int row = 0; row < 3; row++)
                {
                    float y = .87f + row * .47f;
                    g.Box(pine, new(-4.64f, y, mid), new(.3f, .045f, 2.12f));
                    for (int j = 0; j < 23; j++)
                    {
                        float height = .23f + ((j * 7 + row * 3) % 11) * .016f;
                        float z = mid + (j - 11) * .089f;
                        g.Box(bindings[(j * 3 + row) % bindings.Length],
                            new(-4.64f, y + .022f + height / 2, z), new(.196f, height, .082f));
                        g.Box(frame, new(-4.537f, y + height * .78f, z), new(.012f, .024f, .066f));
                    }
                }
                g.Box(pine, new(-4.64f, .48f, mid), new(.31f, .74f, 2.16f), true);
            }
            var label = new GameObject("Bookseller fascia").AddComponent<TextMesh>();
            label.transform.SetParent(root, false);
            label.transform.localPosition = new Vector3(-4.625f, 3.54f, 2);
            label.transform.localRotation = Quaternion.Euler(0, -90, 0);
            label.font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
            label.anchor = TextAnchor.MiddleCenter;
            label.fontSize = 64;
            label.characterSize = .048f;
            label.text = "B O O K S    &    P R I N T S";
            var renderer = label.GetComponent<MeshRenderer>();
            renderer.sharedMaterial = lettering;
            lettering.mainTexture = label.font.material.mainTexture;
            renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }

        void Terrace()
        {
            Slab(stone, 6.5f, 3, 6, 22, 2.31f, 2.6f);
            Slab(ashlar, 5.06f, .47f, 6, 22, 2.42f, .19f);
            for (int j = 0; j < 80; j++)
            {
                float z = 6 + j * .2f;
                bool post = j % 10 == 0;
                float w = post ? .095f : .032f;
                g.Box(iron, new(5, Height(z) + 2.97f, z), new(w, post ? 1.36f : 1.15f, w));
                if (post && j % 30 == 0) Lamp(5, Height(z) + .53f, z, 0);
            }
            float angle = -Mathf.Atan(Grade) * Mathf.Rad2Deg;
            g.Box(iron, new(5, Height(14) + 3.47f, 14), new(.08f, .08f, 16.06f), false, angle);
            g.Box(stone, new(10, 4.6f, 14), new(4, 10, 16));
        }

        void Lamp(float x, float y, float z, int side)
        {
            if (side != 0)
                g.Box(iron, new(x + side * .39f, y + 3.05f, z), new(.79f, .067f, .067f));
            g.Box(iron, new(x, y + 3.14f, z), new(.086f, .35f, .086f));
            g.Box(glow, new(x, y + 3.48f, z), new(.28f, .41f, .28f));
            for (int a = -1; a <= 1; a += 2)
                for (int b = -1; b <= 1; b += 2)
                    g.Box(iron, new(x + a * .14f, y + 3.48f, z + b * .14f), new(.025f, .44f, .025f));
            g.Box(iron, new(x, y + 3.25f, z), new(.32f, .065f, .32f));
            g.Box(iron, new(x, y + 3.72f, z), new(.43f, .08f, .43f));
            g.Box(iron, new(x, y + 3.81f, z), new(.26f, .15f, .26f));
            g.Box(iron, new(x, y + 3.96f, z), new(.06f, .2f, .06f));
        }

        void Passage(int side, int z)
        {
            float y = Height(z);
            Slab(flags, side * 9, 8, z - 4, z + 4, .12f, .28f);
            g.Box(stone, new(side * 12.9f, y + 3, z), new(.4f, 7, 8), true);
            for (int s = -1; s <= 1; s += 2)
                g.Box(stone, new(side * 9, y + 3, z + s * 3.55f), new(8, 7, .9f), true);
            if (side < 0)
            {
                // A vaulted close on the left, with a full-height gap under the bridge.
                g.Box(stone, new(-6.1f, y + 5.9f, z), new(2.2f, 2.3f, 8), true);
                for (int i = 0; i < 19; i++)
                {
                    float angle = (i + .5f) * Mathf.PI / 19;
                    g.Box(ashlar, new(-6, y + 2.14f + 3.27f * Mathf.Sin(angle),
                        z + 3.27f * Mathf.Cos(angle)), new(2.32f, .58f, .59f), false,
                        90 - angle * Mathf.Rad2Deg);
                }
                for (int i = -1; i <= 1; i++) Sash(side, z + 2.2f * i, y + 6.16f, false);
            }
            else
            {
                // Two striped canvas stalls frame the wider market approach.
                for (int s = -1; s <= 1; s += 2)
                {
                    g.Box(pine, new(10, y + .51f, z + s * 2.35f), new(4, 1.3f, 1.24f), true);
                    for (int i = 0; i < 10; i++)
                        g.Box(i % 2 == 0 ? wine : frame, new(8.2f + i * .4f, y + 2.64f, z + s * 2.29f),
                            new(.4f, .06f, 1.8f), false, -s * 14);
                    for (int i = -1; i <= 1; i += 2)
                        g.Box(pine, new(10 + i * 1.87f, y + 1.74f, z + s * 2.35f), new(.08f, 1.95f, .08f));
                }
            }
        }

        void UpperGate(Transform root)
        {
            // The gate retains the original end stop. The vault and rising roofs beyond are scenery.
            var stop = root.gameObject.AddComponent<BoxCollider>();
            stop.center = new Vector3(0, 5, 46.5f);
            stop.size = new Vector3(12, 6, 1);
            const float centre = -1.15f, spring = 5.55f, radius = 2.2f;
            g.Box(stone, new(-4.68f, 5.62f, 47.6f), new(2.66f, 5.5f, 3.2f));
            g.Box(stone, new(3.53f, 5.62f, 47.6f), new(4.96f, 5.5f, 3.2f));
            g.Box(road, new(centre, 2.87f, 49), new(4.5f, .26f, 6));
            g.Box(iron, new(centre, 5.5f, 52), new(4.55f, 5.45f, .28f));
            for (int i = -10; i <= 10; i++)
            {
                float x = i * .21f;
                float crown = spring + Mathf.Sqrt(radius * radius - x * x);
                g.Box(stone, new(centre + x, (8.37f + crown) / 2, 47.6f),
                    new(.211f, 8.37f - crown, 3.2f));
                g.Box(iron, new(centre + x, (3 + crown) / 2, 46.08f),
                    new(.044f, crown - 3, .075f));
                float angle = i * 180f / 21;
                float a = angle * Mathf.Deg2Rad;
                g.Box(i == 0 ? frame : ashlar, new(centre + 2.42f * Mathf.Sin(a),
                    spring + 2.42f * Mathf.Cos(a), 45.91f), new(.373f, i == 0 ? .78f : .54f, .4f),
                    roll: -angle);
            }
            g.Box(iron, new(centre, spring, 46.04f), new(4.42f, .14f, .1f));
            g.Box(iron, new(centre, 3.62f, 46.04f), new(4.42f, .11f, .1f));
            for (int s = -1; s <= 1; s += 2)
            {
                float x = centre + s * 2.44f;
                g.Box(ashlar, new(x, 4.24f, 45.94f), new(.55f, 2.65f, .46f));
                g.Box(ashlar, new(x, spring, 45.89f), new(.85f, .18f, .61f));
            }
            g.Box(ashlar, new(0, 8.45f, 46.24f), new(12.1f, .23f, .95f));
            Roofline(-4.35f, 49, 5.6f, 13.3f);
            Roofline(.15f, 55, 5.2f, 10.6f);
            Roofline(-3.15f, 61, 6.2f, 17.35f);
        }

        void Roofline(float x, float z, float width, float eaves)
        {
            g.Box(stone, new(x, (eaves + 8) / 2, z + 2), new(width, eaves - 8, 4));
            g.Box(ashlar, new(x, eaves, z), new(width + .23f, .22f, .51f));
            g.Box(slate, new(x, eaves + .68f, z + 1), new(width + .36f, .19f, 2.74f), pitch: -34);
            for (int bay = -1; bay <= 1; bay++)
            {
                float at = x + bay * width * .29f;
                g.Box(iron, new(at, eaves - 1.37f, z - .05f), new(.88f, 1.86f, .16f));
                g.Box(ashlar, new(at, eaves - 2.34f, z - .13f), new(1.14f, .14f, .31f));
            }
            float chimney = x + width * .31f;
            g.Box(stone, new(chimney, eaves + 1, z + 1.42f), new(1.18f, 2.85f, .81f));
            g.Box(ashlar, new(chimney, eaves + 2.41f, z + 1.42f), new(1.45f, .17f, 1));
            for (int i = -1; i <= 1; i++)
                g.Box(wine, new(chimney + i * .4f, eaves + 2.75f, z + 1.42f), new(.23f, .56f, .25f));
        }

        void Tower()
        {
            const float x = 3.7f, z = 49;
            g.Box(stone, new(x, 8, z), new(4.8f, 14, 4.8f));
            for (int side = -1; side <= 1; side += 2)
            {
                g.Box(ashlar, new(x + side * 2.13f, 11, z - 2.4f), new(.52f, 13.6f, .52f));
                g.Box(stone, new(x + side * 1.78f, 16.5f, z), new(1.25f, 3.5f, 4.8f));
                g.Box(slate, new(x + side * 1.35f, 19.82f, z), new(4.5f, .26f, 5.45f), false, 0, -side * 51);
            }
            g.Box(ashlar, new(x, 18.2f, z), new(5.38f, .44f, 5.38f));
            for (int i = 0; i < 12; i++)
                g.Box(slate, new(x, 18.46f + i * .24f, z), new(4.85f - i * .4f, .25f, 4.8f));
            g.Box(iron, new(x, 17.5f, z), new(.13f, 1.1f, .13f));
            g.Box(iron, new(x, 16.76f, z), new(.87f, .8f, .82f));
            g.Box(iron, new(x, 16.33f, z), new(1.25f, .16f, 1.12f));
            g.Box(iron, new(x, 21.8f, z), new(.12f, 2.2f, .12f));
            g.Box(iron, new(x, 22.46f, z), new(.89f, .1f, .12f));
            g.Box(ashlar, new(x, 14.86f, z), new(5.3f, .39f, 5.3f));
            // Overlapping radial planks make an opaque dial behind the hour marks.
            for (int i = 0; i < 12; i++)
            {
                float a = i * Mathf.PI / 6;
                g.Box(frame, new(x, 12.4f, 46.49f + i * .001f), new(.47f, 3.14f, .11f), false, 0, i * 15);
                g.Box(iron, new(x + 1.32f * Mathf.Sin(a), 12.4f + 1.32f * Mathf.Cos(a), 46.39f),
                    new(.096f, .28f, .1f), false, 0, -i * 30);
            }
            g.Box(iron, new(x + .3f, 12.91f, 46.31f), new(.095f, 1.3f, .13f), false, 0, -30);
            g.Box(iron, new(x - .36f, 12.19f, 46.31f), new(.12f, .96f, .12f), false, 0, -60);
        }
    }
}
