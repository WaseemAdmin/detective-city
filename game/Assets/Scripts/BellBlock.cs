using System.Collections.Generic;
using UnityEngine;

namespace DetectiveCity
{
    internal sealed partial class BellBlock
    {
        readonly BellGeometry g;
        readonly Material road, flags, stone, ashlar, slate, iron, glass, glow, wine, pine, frame, lettering;
        static float Height(float z) => BellStreet.Height(z);
        readonly Material sandstone, timber, brick, boards, apple, pear, foliage;

        public BellBlock(BellGeometry geometry, Texture2D[] scans, List<Object> owned)
        {
            g = geometry;
            Material Scan(string id, float metres, Color colour, bool wet = false, bool wood = false, bool pair = false)
            {
                var shader = Resources.Load<Shader>(wood ? "BellWeatherTimber" : "BellWeatherStone");
                var m = new Material(shader) { name = id };
                m.SetFloat("_Street", wet ? (id == "stone_floor" ? .52f : 1f) : 0f);
                owned.Add(m);
                Texture2D Map(string suffix) => System.Array.Find(scans, t => t && t.name == $"{id}_{suffix}")
                    ?? throw new System.InvalidOperationException($"Missing Bell scan {id} {suffix}");
                m.SetTexture("_BaseMap", Map(pair ? "1K-JPG_Color" : "diff_2k"));
                m.SetTexture("_BumpMap", Map(pair ? "1K-JPG_NormalGL" : "nor_gl_2k"));
                if (!pair) m.SetTexture("_OcclusionMap", Map("arm_2k"));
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
            sandstone = Scan("old_sandstone_02", 1.5f, new Color(.87f, .81f, .73f));
            brick = Scan("Bricks096", 2f, new Color(.78f,.73f,.69f), pair:true);
            boards = Scan("Wood080", 1.2f, new Color(.86f,.73f,.58f), wood:true, pair:true);
            foliage = Finish("Winter ivy", new Color32(80, 96, 51, 255), .32f);
            apple = Finish("Russet apples", new Color32(161, 51, 27, 255), .37f);
            pear = Finish("Winter pears", new Color32(165, 159, 67, 255), .27f);
            slate = Finish("Slate", new Color32(58, 61, 70, 255), .42f);
            iron = Finish("Lamp black", new Color32(32, 31, 34, 255), .44f);
            iron.enableInstancing = true;
            render = Scan("damaged_plaster", 3.1f, new Color(.63f, .59f, .51f));
            brass = Finish("Tarnished brass", new Color32(174, 130, 71, 255), .56f);
            brass.SetFloat("_Metallic", .61f);
            warm = Finish("Drawn curtains", new Color32(127, 85, 51, 255), .55f);
            warm.EnableKeyword("_EMISSION");
            warm.SetColor("_EmissionColor", new Color(.47f, .205f, .074f));
            glass = Finish("Reflected sky", new Color32(68, 78, 90, 255), .88f);
            glow = Finish("Gas mantle", new Color32(255, 193, 107, 255), .36f);
            glow.EnableKeyword("_EMISSION");
            glow.SetColor("_EmissionColor", new Color(6f, 2.63f, .65f));
            Material Paint(string name, Color32 color, bool crossGrain = false)
            {
                var m = Scan("weathered_peeling_timber", 1.1f, color, wood:true);
                m.name = name;
                m.SetFloat("_GrainTurn", crossGrain ? 1 : 0);
                return m;
            }
            wine = Paint("Oxide red", new Color32(153, 65, 45, 255));
            pine = Paint("Painted pine", new Color32(54, 107, 91, 255), true);
            timber = Paint("Sawn oak", new Color32(158, 114, 76, 255));
            pane = Finish("Salt-streaked glazing", new Color32(115, 144, 157, 39), .86f);
            pane.SetFloat("_Surface", 1);
            pane.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
            pane.SetOverrideTag("RenderType", "Transparent");
            pane.SetFloat("_SrcBlend", (float)UnityEngine.Rendering.BlendMode.SrcAlpha);
            pane.SetFloat("_DstBlend", (float)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
            pane.SetFloat("_ZWrite", 0);
            pane.renderQueue = (int)UnityEngine.Rendering.RenderQueue.Transparent;
            frame = Finish("Limestone", new Color32(163, 148, 128, 255), .24f);
            lettering = new Material(Resources.Load<Shader>("StreetLettering"));
            owned.Add(lettering);
        }

        public void Build(Transform root, MeshFilter[] facade, Texture2D[] maps, List<Object> owned)
        {
            var kit = new BellArchitectureKit(root, facade, maps, owned);
            Street();
            LowerCourt(kit);
            UpperGate(root);
            for (int z = -6; z <= 42; z += 8)
            {
                if (z != 18) Tenement(kit, -1, z);
                if (z != 10 && z != 18 && z != 34) Tenement(kit, 1, z);
            }
            Signs(root);
            Terrace();
            kit.Report();
            ProduceStand();
            StreetDetails();
            Passage(-1, 18);
            Passage(1, 34);
            Tower();
            var socket = new GameObject("A - Clockmaker threshold").transform;
            socket.SetParent(root, false);
            socket.localPosition = new Vector3(5, .12f, 2);
            socket.localRotation = Quaternion.Euler(0, -90, 0);
            BellShop.Build(socket, pine, timber);
        }

        // Each half-metre section shares its two end profiles with the next one.
        // Only the exposed faces collide, so the walker never hits an internal slab end.
        void Strip(Material m, float x0, float x1, int start, int end, float top,
            float? bottom = null, bool solid = true)
        {
            for (float z = start; z < end; z += .5f)
            {
                Vector3 Point(float x, float at) => new(x, Height(at) + top, at);
                Vector3 a = Point(x0,z), b = Point(x0,z+.5f), c = Point(x1,z+.5f), d = Point(x1,z);
                g.Face(m, a,b,c,d,solid);
                if (!bottom.HasValue) continue;
                var drop = Vector3.up * (top - bottom.Value);
                g.Face(m, a-drop,b-drop,b,a,solid);
                g.Face(m, d,c,c-drop,d-drop,solid);
            }
        }

        void Street()
        {
            g.FollowKerb = true;
            Strip(road, -3.06f, 3.06f, -10, 46, 0);
            for (int side = -1; side <= 1; side += 2)
            {
                Strip(flags, side < 0 ? -5.7f : 3.24f, side < 0 ? -3.24f : 5.7f, -10, 46, .12f);
                Strip(ashlar, side*3.15f-.09f, side*3.15f+.09f, -10, 46, .125f, 0);
                for (int z = -9; z < 46; z++)
                {
                    float angle = Slope(z);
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
            g.FollowKerb = false;
        }

        static float Slope(float z) => -Mathf.Atan(Height(z+.5f) - Height(z-.5f)) * Mathf.Rad2Deg;

        void Passage(int side, int z)
        {
            float y = Height(z);
            g.FollowKerb = true;
            Strip(flags, side < 0 ? -13 : 5.7f, side < 0 ? -5.7f : 13, z - 4, z + 4, .12f);
            g.FollowKerb = false;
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
            stop.center = new Vector3(BellStreet.Offset(46), 5, 46.5f);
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
                for (int end = -1; end <= 1; end += 2)
                {
                    var foot = new Vector3(x + side * 2.17f, 17.98f, z + end * 2.17f);
                    g.Rod(ashlar, foot, foot + Vector3.up * 1.05f, .34f, .23f);
                    g.Rod(slate, foot + Vector3.up * 1.05f, foot + Vector3.up * 2.31f, .28f, .02f);
                }
            }
            g.Box(ashlar, new(x, 18.2f, z), new(5.38f, .44f, 5.38f));
            g.Rod(slate, new(x,18.39f,z), new(x,18.91f,z), 2.79f, 2.08f);
            g.Rod(slate, new(x,18.89f,z), new(x,21.47f,z), 2.1f, .13f);
            g.Rod(brass, new(x,21.37f,z), new(x,21.64f,z), .19f, .12f);
            for (int i = -6; i <= 6; i++)
            {
                float a = i * Mathf.PI / 13;
                g.Box(ashlar, new(x + 1.17f * Mathf.Sin(a), 16.87f + 1.17f * Mathf.Cos(a), 46.59f),
                    new(.294f, i == 0 ? .55f : .35f, .52f), roll: -a * Mathf.Rad2Deg);
            }
            g.Rod(iron, new(x,17.13f,z), new(x,18.12f,z), .091f);
            g.Rod(iron, new(x,16.39f,z), new(x,17.16f,z), .456f, .306f, 16);
            g.Rod(iron, new(x,16.14f,z), new(x,16.4f,z), .709f, .455f, 16);
            g.Rod(brass, new(x,16.09f,z), new(x,16.17f,z), .733f, .71f, 16);
            g.Rod(iron, new(x,15.9f,z), new(x,16.13f,z), .098f);
            g.Box(iron, new(x, 21.8f, z), new(.12f, 2.2f, .12f));
            g.Box(iron, new(x, 22.46f, z), new(.89f, .1f, .12f));
            g.Box(ashlar, new(x, 14.86f, z), new(5.3f, .39f, 5.3f));
            for (int i = 0; i < 36; i++)
            {
                float a = i * 10 * Mathf.Deg2Rad;
                var ray = new Vector3(Mathf.Sin(a), Mathf.Cos(a), 0);
                g.Box(i%3 == 0 ? sandstone : ashlar, new Vector3(x,12.4f,46.49f)+ray*1.964f,
                    new(.326f,i%3 == 0 ? .432f : .35f,.35f), roll:-i*10);
            }
            foreach (int s in new[] {-1,1})
            for (int j = 0; j < 5; j++)
            {
                float y = 9.32f + j * 1.84f;
                g.Box(sandstone,new(x+s*2.17f,y,46.5f),new(.76f,.19f,.84f));
                g.Box(ashlar,new(x+s*2.17f,y+.14f,46.5f),new(.63f,.11f,.69f));
            }
            g.Rod(iron, new(x,12.4f,46.60f), new(x,12.4f,46.48f), 1.805f, sides:48);
            g.Rod(brass, new(x,12.4f,46.48f), new(x,12.4f,46.455f), 1.68f, sides:48);
            g.Rod(frame, new(x,12.4f,46.455f), new(x,12.4f,46.425f), 1.56f, sides:48);
            for (int i = 0; i < 12; i++)
            {
                float a = i * Mathf.PI / 6;
                g.Box(iron, new(x + 1.32f * Mathf.Sin(a), 12.4f + 1.32f * Mathf.Cos(a), 46.39f),
                    new(.096f, .28f, .1f), false, 0, -i * 30);
            }
            g.Box(iron, new(x + .3f, 12.91f, 46.31f), new(.095f, 1.3f, .13f), false, 0, -30);
            g.Box(iron, new(x - .36f, 12.19f, 46.31f), new(.12f, .96f, .12f), false, 0, -60);
        }
    }
}
