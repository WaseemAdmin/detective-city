using UnityEngine;

namespace DetectiveCity
{
    internal sealed partial class BellBlock
    {
        readonly Material render, brass, warm;

        // The end wall faces downhill, across the raised walk. Only its western bay
        // is visible below the neighbouring roof. Keep the masonry clear of the rail.
        void TerraceGable()
        {
            float baseY = Height(26) + .12f;
            for (int bay = 0; bay < 2; bay++)
            {
                float x = 6.5f + bay * 3;
                for (int floor = bay == 0 ? 0 : 2; floor < 4; floor++)
                {
                    float y = baseY + 5.65f + floor * 2.9f;
                    g.Box(iron, new(x, y, 21.974f), new(1.29f, 1.98f, .095f));
                    g.Box(floor == 1 ? warm : glass, new(x, y, 21.907f), new(1.14f, 1.82f, .055f));
                    g.Box(iron, new(x, y, 21.865f), new(.042f, 1.88f, .07f));
                    g.Box(iron, new(x, y, 21.86f), new(1.21f, .077f, .07f));
                    for (int s = -1; s <= 1; s += 2)
                    {
                        g.Box(ashlar, new(x + s * .685f, y, 21.865f), new(.18f, 2, .34f));
                        g.Box(ashlar, new(x, y + s * 1.025f, 21.836f), new(1.66f, .155f, .41f));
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
            var wall = seed % 4 == 3 ? render : seed % 3 == 1 ? ashlar : stone;

            // Keep the collision line continuous, but set the window backing behind the masonry.
            // The produce shop straddles the start of the bend. Split at the change
            // of direction to keep the stall recess and its collision line straight.
            int sectionWidth = z == 10 ? 4 : 8;
            for (int at = z - 4 + sectionWidth/2; at < z + 4; at += sectionWidth)
            {
                if (side < 0 && at == 8)
                {
                    // Walk behind the seller. Keep the first floor on the original building line.
                    g.Box(brick, new(-8.43f, y + 1.35f, at), new(5.14f, 4, 4), true);
                    g.Box(wall, new(-8.16f, y + (h+3.35f)/2, at), new(5.68f, h-3.35f, 4), true);
                    g.Box(wall, new(-5.16f, y + 3.775f, at), new(.32f,.85f,4));
                    continue;
                }
                g.Barrier(new(side * 8, y + h / 2 - .3f, at), new(6, h + .6f, sectionWidth), Quaternion.identity);
                g.Box(wall, new(side * 8.16f, y + h / 2 - .3f, at), new(5.68f, h + .6f, sectionWidth));
                g.Box(wall, new(side * 5.16f, y + 1.8f, at), new(.32f, 4.8f, sectionWidth));
            }
            int count = seed % 3 == 0 ? 4 : 3;
            float pitch = 8f / count;
            // The first storey over both shops is assembled from the imported masonry kit.
            for (int floor = z == 2 ? 1 : 0; floor < floors; floor++)
            {
                float mid = y + 5.65f + floor * 2.9f;
                for (int index = 0; index < count; index++)
                {
                    float at = z - 4 + pitch * (index + .5f);
                    bool oriel = index == 1 && count == 3 && floor < 2 && seed % 2 == 1;
                    float depth = oriel ? .59f : 0;
                    float width = oriel ? 1.85f : pitch;
                    for (int flank = -1; flank <= 1; flank += 2)
                    {
                        float strip = (width - 1.1f) / 2;
                        g.Box(wall, new(side * (5.16f - depth / 2), mid, at + flank * (.55f + strip / 2)),
                            new(.32f + depth, 2.9f, strip));
                        g.Box(wall, new(side * (5.16f - depth / 2), mid + flank * 1.17f, at),
                            new(.32f + depth, .56f, 1.1f));
                        if (!oriel) continue;
                        // Canted return panels with an iron apron and capped sandstone cornice.
                        float gap = (pitch - width) / 2;
                        float angle = side * flank * Mathf.Atan2(depth, gap) * Mathf.Rad2Deg;
                        var cheek = new Vector3(side * (5 - depth / 2), mid, at + flank * (width + gap) / 2);
                        float span = Mathf.Sqrt(gap * gap + depth * depth);
                        g.Box(wall, cheek, new(.26f, 2.9f, span + .08f), yaw: angle);
                        g.Box(glass, cheek - Vector3.right * (side * .209f), new(.04f, 1.76f, span - .11f), yaw: angle);
                        g.Box(iron, cheek - Vector3.right * (side * .25f), new(.05f, .07f, span), yaw: angle);
                        g.Box(ashlar, new(side * 4.79f, mid + flank * 1.40f, at), new(.99f, .13f, 2.02f));
                    }
                    Sash(side, at, mid, (seed + index + floor * 3) % 7 == 2, depth, floor == 0 && seed % 2 == 0);
                }
            }
            Roof(side, z, y + h, seed);
            if (z >= 2 && seed % 3 != 0) Quoins(side, z, y + 4.2f, floors);
            if (z == 10 || z == 26 && side == 1)
                StairTurret(side, z + (side < 0 ? 3.22f : -3.16f), y + h + .61f);
            if (z == 2 || z == 26 || z == 42)
                CrowSteps(side, z + (seed % 2 == 0 ? .98f : -1.19f), y + h);
            if (z != 10) Drainpipe(side, z - 3.81f, y + h);
            if (side == 1 && z == 2) return;
            Shopfront(side, z, y, seed);
            if (seed % 2 == 1 || z == 10) Lamp(side * 4.08f, y, z + 2.97f, side);
        }

        void Quoins(int side, int z, float baseY, int floors)
        {
            for (int course = 0; course < floors*8; course++)
            {
                float w = course%2 == 0 ? .56f : .32f;
                float y = baseY + (course+.5f)*.3625f;
                foreach (int end in new[] {-1, 1})
                {
                    float at = z + end*(3.99f - w/2);
                    g.Box(course%5 == 1 ? ashlar : sandstone, new(side*4.994f,y,at),
                        new(.19f,.348f,w),detail:true);
                }
            }
        }

        void Sash(int side, float z, float y, bool lit, float depth = 0, bool crown = false)
        {
            float x = 5 - depth;
            void Part(Material m, float d, float dy, float dz, float w, float h, float l, bool fine = false)
                => g.Box(m, new(side * (x + d), y + dy, z + dz), new(w,h,l), detail: fine);
            Part(iron, .28f, 0, 0, .08f, 1.83f, 1.12f);
            Part(lit ? warm : glass, .214f, 0, 0, .04f, 1.76f, 1.03f);
            for (int s = -1; s <= 1; s += 2)
            {
                Part(ashlar, .024f, 0, s * .61f, .22f, 1.92f, .16f);
                Part(iron, .145f, 0, s * .49f, .11f, 1.79f, .064f);
                Part(iron, .154f, s * .44f, 0, .05f, .032f, 1, true);
                Part(frame, -.048f, -.995f, s * .47f, .25f, .24f, .13f, true);
            }
            Part(iron, .145f, 0, 0, .055f, 1.8f, .039f, true);
            Part(iron, .135f, 0, 0, .085f, .075f, 1.03f);
            Part(ashlar, -.035f, -.94f, 0, .45f, .14f, 1.53f);
            Part(ashlar, -.028f, .955f, 0, .29f, .19f, 1.45f);
            if (!crown) return;
            for (int i = -3; i <= 3; i++)
            {
                float a = i * .17f;
                g.Box(i == 0 ? frame : ashlar,
                    new(side * (x - .045f), y + 1.24f * Mathf.Cos(a) - .055f, z + 1.24f * Mathf.Sin(a)),
                    new(.36f, i == 0 ? .30f : .18f, .216f), pitch: a * Mathf.Rad2Deg);
            }
        }

        void Roof(int side, int z, float eaves, int seed)
        {
            g.Box(ashlar, new(side * 4.97f, eaves, z), new(.53f, .31f, 8));
            g.Box(slate, new(side * 4.72f, eaves + .13f, z), new(.27f, .14f, 8));
            for (int i = 0; i < 20; i++)
                g.Box(ashlar, new(side * 4.91f, eaves - .19f, z - 3.8f + i * .4f), new(.33f, .24f, .15f), detail:true);
            for (int s = -1; s <= 1; s += 2)
            {
                g.Box(slate, new(side * (8 + s * 1.68f), eaves + .96f, z),
                    new(3.96f, .19f, 8), roll: -side * s * 30);
                float stack = z + s * 3.53f;
                for (int step = 0; step < 6; step++)
                    g.Box(stone, new(side * 8, eaves + .19f + step * .35f, stack),
                        new(6.32f - step * 1.04f, .38f, .32f));
                if (s == 1 && seed % 3 != 0) continue;
                g.Box(stone, new(side * 8, eaves + 1.46f, stack), new(1.82f, 3.14f, .75f));
                g.Box(ashlar, new(side * 8, eaves + 2.98f, stack), new(2.07f, .19f, .94f));
                for (int i = -1; i <= 1; i++)
                {
                    var foot = new Vector3(side * 8 + i * .54f, eaves + 3.06f, stack);
                    var lip = foot + Vector3.up * (.52f + .085f * (i + 1));
                    g.Rod(wine, foot, lip, .175f, .129f);
                    g.Rod(wine, lip, lip + Vector3.up * .08f, .16f);
                    g.Rod(iron, lip + Vector3.up * .08f, lip + Vector3.up * .085f, .10f);
                }
            }
        }

        void Drainpipe(int side, float z, float eaves)
        {
            var foot = new Vector3(side * 4.67f, Height(z) + .28f, z);
            var top = new Vector3(foot.x, eaves, z);
            g.Rod(iron, foot, top, .069f);
            g.Rod(iron, top - Vector3.up * .32f, top, .085f, .145f);
            g.Rod(iron, foot, foot - new Vector3(side * .16f, .09f, 0), .075f);
            for (float y = foot.y + .4f; y < eaves; y += 2.25f)
                g.Rod(iron, new(foot.x, y, z), new(foot.x, y + .09f, z), .09f, detail:true);
        }
    }
}
