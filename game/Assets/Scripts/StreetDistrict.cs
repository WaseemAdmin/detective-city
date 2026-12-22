using System.Linq;
using UnityEngine;

namespace DetectiveCity
{
    internal sealed class StreetDistrict
    {
        readonly StreetScene s;
        const string Paving = "concrete_pavement_02";
        const string Stone = "sandstone_blocks_05";
        const string Timber = "weathered_brown_planks";

        public StreetDistrict(StreetScene stage) => s = stage;

        public void Build()
        {
            Boulevard();
            Frontage();
            Landmarks();
            CityBlocks();
        }

        void Boulevard()
        {
            s.Box(Paving, new(1, -.1f, 4), new(6, .2f, 50), true, 3.5f);
            s.Box("worn_asphalt", new(-7.5f, -.24f, 4), new(11, .2f, 50), true, 5);
            s.Box(Paving, new(-15, -.1f, 4), new(4, .2f, 50), true, 3.5f);
            for (int i = -20; i < 29; i++)
            {
                foreach (float x in new[] { -2.01f, -12.99f })
                    s.Box(Stone, new(x, -.08f, i), new(.23f, .17f, .99f));
                if (i % 5 == 0)
                    s.Box("Ivory", new(-7.5f, -.135f, i), new(.115f, .01f, 2.4f));
            }
            foreach (float x in new[] { -4.85f, -10.15f })
                s.Box("Ivory", new(x, -.135f, 4), new(.08f, .01f, 50));
            for (int i = 0; i < 11; i++)
                s.Box("Ivory", new(-2.6f - i, -.13f, 17), new(.54f, .01f, 3.4f));
            foreach (float edge in new[] { -20.8f, 28.8f })
                s.Barrier(new(-6.5f, 2, edge), new(22, 5, .15f));
            s.Barrier(new(-17, 2, 4), new(.25f, 5, 50));
        }

        void Frontage()
        {
            const float entry = 1;
            var cafe = new GameObject("Café").transform;
            cafe.position = new Vector3(4, 0, entry);
            StreetCafe.Build(cafe, s.Finish(Stone), s.Finish("Iron"), s.Finish(Timber),
                s.Finish("Canvas"), s.Finish("Window"));
            // Leave an open two-metre entrance from the pavement into the café.
            s.Box(Timber, new(7, -.1f, entry), new(6, .2f, 10), true, 2);
            s.Box(Stone, new(10, 2, entry), new(.2f, 4, 10), true, 3);
            foreach (float z in new[] { -4f, 6f })
                s.Box(Stone, new(7, 2, z), new(6, 4, .16f), true, 3);
            s.Box(Timber, new(8.6f, .51f, 1.8f), new(.82f, 1.02f, 5), true, 2);
            s.Box("Ivory", new(8.6f, 1.05f, 1.8f), new(.94f, .09f, 5.1f));
            s.Box("Amber", new(9.82f, 2.2f, 1.8f), new(.1f, .14f, 4.8f));
            s.Box(Stone, new(7, 3.85f, 4), new(6.2f, .4f, 50), true, 3);
            for (int z = -20; z < 29; z += 2)
            {
                if (z == 0 || z == 2) continue;
                s.Box(Stone, new(4.12f, 1.85f, z), new(.45f, 3.7f, .38f), true, 2);
            }
            for (int z = -20; z < 29; z += 2)
            {
                float middle = z + 1;
                if (middle == entry) continue;
                s.Box("Window", new(4.15f, 1.82f, middle), new(.15f, 3.64f, 2), true);
                s.Box("Iron", new(4.04f, 1.8f, middle), new(.12f, 3.6f, .085f));
                s.Box("Iron", new(4.03f, 2.54f, middle), new(.12f, .065f, 2));
                s.Box("Iron", new(4.03f, .61f, middle), new(.12f, .12f, 2));
                s.Box("Brass", new(4.03f, 2.8f, middle), new(.13f, .07f, 2));
                s.Box(Stone, new(4, .26f, middle), new(.3f, .52f, 2), true, 1);
            }
            for (int i = 0; i < 16; i++)
            {
                float z = -19.5f + i * 3;
                for (int floor = 0; floor < 2; floor++)
                {
                    string type = floor == 0 ? "double_01" : "large_02";
                    float y = 4.05f + floor * 3.15f;
                    Module("wall_window_centered_" + type, new(4, y + 1.5f, z));
                    Module("window_centered_" + type, new(3.96f, y + (floor == 0 ? 1.15f : 1.3f), z));
                    Module("cornice_standard_standard_01", new(3.92f, y + 3.06f, z));
                }
                Module("crown_standard_standard_01", new(3.91f, 10.73f, z));
            }
            s.Box(Stone, new(6.6f, 7.3f, 3), new(4.7f, 6.8f, 48), false, 3);
        }

        void Module(string key, Vector3 center)
        {
            var source = s.Facade.GetComponentsInChildren<MeshRenderer>().First(r => r.name == key);
            var r = Object.Instantiate(source, s.transform);
            r.transform.rotation = Quaternion.Euler(0, -90, 0) * source.transform.rotation;
            r.transform.position += center - r.bounds.center;
            r.sharedMaterials = source.sharedMaterials.Select(m =>
            {
                string id = m.name.Replace("modular_urban_apartments_facade_", "");
                return s.Finish(id == "glass" ? "Window" : id);
            }).ToArray();
        }

        void Landmarks()
        {
            foreach (int z in new[] { -16, -2, 11, 24 })
            {
                s.Prop(z > 0 ? "royal-palm-tree" : "palm-tree", new(-1.48f, 0, z), 9.4f, z * 34);
                s.Barrier(new(-1.48f, 1, z), new(.55f, 2, .55f));
                s.Prop("palm-tree", new(-14, 0, z + 1), 8, z * 12);
                s.Barrier(new(-14, 1, z + 1), new(.7f, 2, .7f));
                s.Prop("victorian-street-lamp", new(-1.42f, 0, z + 6), 3.9f, 90);
                s.Barrier(new(-1.42f, 1.5f, z + 6), new(.28f, 3, .28f));
            }
            s.Prop("post-street-clock", new(1.9f, 0, -3.45f), 3.85f, 160);
            s.Barrier(new(1.9f, 1.5f, -3.45f), new(.38f, 3, .38f));
            s.Prop("city-commuter-bicycle", new(-1.34f, 0, 2.5f), 1.24f, 189);
            s.Barrier(new(-1.34f, .59f, 2.5f), new(.6f, 1.18f, 1.72f));
            Park(-3.55f, -4, true);
            Park(-3.55f, 10, false);
            Park(-11.5f, -9, false);
            Park(-11.5f, 4, true);
            Park(-11.5f, 23, false);
            s.Barrier(new(1.72f, .9f, 5.74f), new(.38f, 1.8f, .38f));
            s.Barrier(new(2.25f, .9f, 6.78f), new(.42f, 1.8f, .42f));
            s.Barrier(new(-14.1f, .85f, 5), new(.4f, 1.7f, .4f));
            s.Prop("woman-in-jeans", new(1.72f, 0, 5.74f), 1.68f, 30);
            s.Prop("man-in-denim-jacket", new(2.25f, 0, 6.78f), 1.79f, 210);
            s.Prop("woman-in-casual-clothes", new(-14.1f, 0, 5), 1.72f, 80);
        }

        void Park(float x, float z, bool sedan)
        {
            var car = s.Prop(sedan ? "black-sedan-car" : "beige-hatchback-car",
                new(x, -.14f, z), sedan ? 1.45f : 1.52f, x < -7 ? 180 : 0);
            var b = car.GetComponentInChildren<Renderer>().bounds;
            s.Barrier(b.center, b.size);
        }

        void CityBlocks()
        {
            for (int i = 0; i < 6; i++)
            {
                var row = s.Prop(i % 2 == 0 ? "italian-apartment-building" : "stucco-apartment-building",
                    new(-24, 0, -21 + i * 13), i % 2 == 0 ? 13.8f : 16, 90);
                row.position += Vector3.right * (-17 - row.GetComponentInChildren<Renderer>().bounds.max.x);
            }
            s.Box("worn_asphalt", new(-7, -.24f, 49), new(64, .2f, 40), false, 7);
            foreach (int x in new[] { -49, -33, -16, 4, 22, 42 })
            {
                s.Prop("modern-office-building", new(x, 0, 73 + x % 8), 26 + x % 17, x);
                s.Prop("italian-apartment-building", new(x, 0, 49), 15 + x % 5, 180);
                s.Prop("stucco-apartment-building", new(x, 0, -38), 18 + x % 6, 0);
            }
        }
    }
}
