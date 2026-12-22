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
            Road(new(-7.5f, -.24f, 4), new(11, .2f, 50), true);
            s.Box(Paving, new(-15, -.1f, 4), new(4, .2f, 50), true, 3.5f);
            for (int i = -20; i < 29; i++)
            {
                foreach (float x in new[] { -2.01f, -12.99f })
                    s.Box(Stone, new(x, -.08f, i), new(.23f, .17f, .99f));
            }
            foreach (float edge in new[] { -20.8f, 28.8f })
                s.Barrier(new(-6.5f, 2, edge), new(22, 5, .15f));
            s.Barrier(new(-17, 2, 4), new(.25f, 5, 50));
        }

        void Road(Vector3 center, Vector3 size, bool solid)
        {
            var paving = s.Box(Stone, center, size, solid, 1.65f).GetComponent<Renderer>();
            var setts = new MaterialPropertyBlock();
            paving.GetPropertyBlock(setts);
            setts.SetColor("_BaseColor", new Color(.44f, .47f, .51f));
            setts.SetFloat("_Smoothness", .38f);
            paving.SetPropertyBlock(setts);
        }

        void Frontage()
        {
            var heritage = new StreetHeritage(s);
            const float entry = 1;
            var cafe = new GameObject("Café").transform;
            cafe.position = new Vector3(4, 0, entry);
            cafe.SetParent(s.transform, true);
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
                heritage.Shop(middle);
            }
            heritage.Build();
            s.gameObject.AddComponent<StreetShopSigns>().Build(s);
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
            StreetCars.Park(s, -3.55f, -4, true);
            StreetCars.Park(s, -3.55f, 10, false);
            StreetCars.Park(s, -11.5f, -9, false);
            StreetCars.Park(s, -11.5f, 4, true);
            StreetCars.Park(s, -11.5f, 23, false);
            s.Barrier(new(1.72f, .9f, 5.74f), new(.38f, 1.8f, .38f));
            s.Barrier(new(2.25f, .9f, 6.78f), new(.42f, 1.8f, .42f));
            s.Barrier(new(-14.1f, .85f, 5), new(.4f, 1.7f, .4f));
            s.Prop("woman-in-jeans", new(1.72f, 0, 5.74f), 1.68f, 30);
            s.Prop("man-in-denim-jacket", new(2.25f, 0, 6.78f), 1.79f, 210);
            s.Prop("woman-in-casual-clothes", new(-14.1f, 0, 5), 1.72f, 80);
        }

        void CityBlocks()
        {
            for (int i = 0; i < 6; i++)
            {
                var row = s.Prop(i % 2 == 0 ? "italian-apartment-building" : "stucco-apartment-building",
                    new(-24, 0, -21 + i * 13), i % 2 == 0 ? 13.8f : 16, 90);
                row.position += Vector3.right * (-17 - row.GetComponentInChildren<Renderer>().bounds.max.x);
            }
            Road(new(-7, -.24f, 49), new(64, .2f, 40), false);
            foreach (int x in new[] { -49, -33, -16, 4, 22, 42 })
            {
                s.Prop("italian-apartment-building", new(x, 0, 49), 15 + x % 5, 180);
                s.Prop("stucco-apartment-building", new(x, 0, -38), 18 + x % 6, 0);
            }
        }
    }
}
