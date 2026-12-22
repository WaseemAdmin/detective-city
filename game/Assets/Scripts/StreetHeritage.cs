using System.Linq;
using UnityEngine;

namespace DetectiveCity
{
    internal sealed class StreetHeritage
    {
        const string Stone = "sandstone_blocks_05";
        const string Timber = "weathered_brown_planks";
        readonly StreetScene s;
        readonly MeshRenderer[] modules;

        public StreetHeritage(StreetScene stage)
        {
            s = stage;
            modules = s.Facade.GetComponentsInChildren<MeshRenderer>();
        }

        public void Build()
        {
            // Contiguous three-metre bays, from z = -21 to z = 27.
            House(-21, 3, 2, 4.03f, "plaster");
            House(-12, 2, 3, 3.89f, Stone);
            House(-6, 4, 2, 3.98f, "plaster");
            House(6, 4, 3, 3.87f, Stone);
            House(18, 3, 2, 4.04f, "plaster");
        }

        public void Shop(float middle)
        {
            if (middle == -15 || middle == -7 || middle == 21 || middle == 5 || middle == 17 || middle == -3)
            {
                Workshop(middle);
                return;
            }
            s.Box("Window", new(4.15f, 1.82f, middle), new(.15f, 3.64f, 2), true);
            foreach (float offset in new[] { -.55f, .55f })
                s.Box("GalleryGreen", new(4.04f, 1.8f, middle + offset), new(.12f, 3.6f, .066f));
            foreach (float h in new[] { 1.12f, 2.27f })
                s.Box("GalleryGreen", new(4.025f, h, middle), new(.11f, .055f, 1.8f));
            s.Box("Iron", new(4.03f, 2.54f, middle), new(.12f, .065f, 2));
            s.Box("Iron", new(4.03f, .61f, middle), new(.12f, .12f, 2));
            if (middle >= -19 && middle <= 25)
                Arch(middle);
            else
                s.Box("Brass", new(4.03f, 2.8f, middle), new(.13f, .07f, 2));
            s.Box(Stone, new(4, .26f, middle), new(.3f, .52f, 2), true, 1);
        }

        void House(int start, int bays, int levels, float face, string finish)
        {
            float span = bays * 3;
            float mid = start + span * .5f;
            float roof = 4.05f + levels * 3.15f;
            float depth = 8.95f - face - .18f;
            s.Box(Stone, new(8.95f - depth * .5f, (4.05f + roof) * .5f, mid),
                new(depth, roof - 4.05f, span));
            // One continuous stringcourse per level, reserving carved trim for the roof.
            for (int level = 1; level < levels; level++)
                s.Box(Stone, new(face - .035f, 3.97f + level * 3.15f, mid), new(.42f, .2f, span));
            for (int bay = 0; bay < bays; bay++)
            {
                float z = start + 1.5f + 3 * bay;
                for (int floor = 0; floor < levels; floor++)
                {
                    float y = 4.05f + floor * 3.15f;
                    string type = floor == 0 ? "double_01" : "large_02";
                    Module("wall_window_centered_" + type, new(face, y + 1.5f, z), finish);
                    var window = Module("window_centered_" + type,
                        new(face - .04f, y + (floor == 0 ? 1.15f : 1.3f), z));
                    if (floor == levels - 1)
                        Module("cornice_standard_standard_01", new(face - .08f, y + 3.06f, z));
                    if ((floor == 1 || floor == 0 && bay != 1) && (finish != Stone || bay == 0))
                        Shutters(window, face, bay + floor + start);
                }
                if (bay == 1) StreetGallery.Mount(s, z, 4.12f, 2.65f);
                else if (bays == 4 && bay == 3)
                    Balcony(face, z);
                Module("crown_standard_standard_01", new(face - .09f, roof + .38f, z));
            }

            // Deep party walls, capped parapets and offset flues break the roof silhouette.
            s.Box(Stone, new(face - .08f, (4.05f + roof) * .5f, start + .14f),
                new(.34f, roof - 4.05f, .28f));
            s.Box(Stone, new(face + .13f, roof + .32f, mid), new(.36f, .64f, span));
            float flue = start + (levels == 3 ? span - 1.3f : 1.6f);
            s.Box(finish, new(face + 1.48f, roof + .73f, flue), new(.64f, 1.48f, .86f));
            s.Box(Stone, new(face + 1.48f, roof + 1.48f, flue), new(.79f, .14f, 1.01f));
        }

        void Workshop(float z)
        {
            // A recessed fanlight above two weathered doors and a worn stone threshold.
            s.Box("Window", new(4.15f, 3.08f, z), new(.15f, 1.12f, 2));
            s.Box(Timber, new(4.02f, 2.54f, z), new(.21f, .15f, 1.7f));
            s.Box(Stone, new(4, .065f, z), new(.3f, .13f, 2));
            for (int side = -1; side <= 1; side += 2)
            {
                float leaf = z + side * .415f;
                s.Box(Timber, new(4.08f, 1.30f, leaf), new(.14f, 2.35f, .82f));
                s.Box(Timber, new(3.98f, .34f, leaf), new(.07f, .36f, .8f));
                s.Box("Iron", new(3.97f, 1.88f, leaf), new(.09f, .046f, .77f));
                s.Box("Brass", new(3.96f, 1.09f, z + side * .105f), new(.13f, .15f, .055f));
            }
            s.Barrier(new(4.15f, 1.82f, z), new(.15f, 3.64f, 2));
            s.Barrier(new(4, .26f, z), new(.3f, .52f, 2));
        }

        void Arch(float z)
        {
            const int pieces = 9;
            float step = Mathf.PI / pieces;
            for (int i = 0; i < pieces; i++)
            {
                float a = (i + .5f) * step;
                bool key = i == pieces / 2;
                var stone = s.Box(key ? "Ivory" : Stone,
                    new(3.89f, 2.54f + .88f * Mathf.Sin(a), z + .88f * Mathf.Cos(a)),
                    new(key ? .29f : .19f, key ? .23f : .14f, .313f));
                stone.rotation = Quaternion.Euler(90f - a * Mathf.Rad2Deg, 0, 0);
            }
        }

        void Shutters(Bounds window, float face, int seed)
        {
            // Some module bounds include the outer casing. Keep both leaves inside the bay.
            float edge = Mathf.Clamp(window.extents.z + .035f, .48f, 1.06f);
            float width = Mathf.Min(.46f, 1.43f - edge);
            float h = Mathf.Min(2.04f, window.size.y);
            for (int side = -1; side <= 1; side += 2)
            {
                int wear = Mathf.Abs(seed * 7 + side * 3) % 5;
                var turn = Quaternion.Euler(0, -side * (wear == 0 ? 56 : 8 + wear * 4), 0);
                var hinge = new Vector3(face - .18f,
                    window.center.y, window.center.z + side * edge);
                s.Box(Timber, hinge + Vector3.right * .095f, new(.23f, h, .065f));
                var center = hinge + turn * new Vector3(0, 0, side * width * .5f);
                s.Box(Timber, center, new(.055f, h, width)).rotation = turn;
                for (int k = -1; k <= 1; k += 2)
                {
                    var strap = center + turn * new Vector3(-.033f, k * h * .33f, 0);
                    s.Box("Iron", strap, new(.018f, .045f, width * .91f)).rotation = turn;
                }
            }
        }

        void Balcony(float face, float z)
        {
            s.Box(Stone, new(face - .38f, 4.12f, z), new(1.04f, .17f, 2.52f));
            float rail = face - .83f;
            s.Box("Iron", new(rail, 5.11f, z), new(.055f, .06f, 2.32f));
            for (int i = -5; i <= 5; i++)
                s.Box("Iron", new(rail, 4.65f, z + i * .226f), new(.026f, .91f, .026f));
            for (int side = -1; side <= 1; side += 2)
            {
                s.Box("Iron", new(face - .41f, 5.11f, z + side * 1.13f), new(.84f, .06f, .045f));
                s.Box(Stone, new(face - .23f, 3.93f, z + side * .87f), new(.61f, .23f, .22f));
            }
        }

        Bounds Module(string key, Vector3 center, string wall = "plaster")
        {
            var source = modules.First(item => item.name == key);
            var r = Object.Instantiate(source, s.transform);
            r.transform.rotation = Quaternion.Euler(0, -90, 0) * source.transform.rotation;
            r.transform.position += center - r.bounds.center;
            r.sharedMaterials = source.sharedMaterials.Select(m =>
            {
                string id = m.name.Replace("modular_urban_apartments_facade_", "");
                return s.Finish(id == "glass" ? "Window" : id == "plaster" ? wall : id);
            }).ToArray();
            return r.bounds;
        }
    }
}
