using UnityEngine;

namespace DetectiveCity
{
    internal sealed partial class BellBlock
    {
        // Follow the same chord as the solid building, including the uphill corner.
        int CarvedFronts(BellArchitectureKit kit, int side, int z, float sill, Material wall)
        {
            int rows = z switch
            {
                2 => 2,
                -6 => 1,
                26 when side < 0 => 1,
                _ => 0
            };
            if (rows == 0) return 0;
            Vector3 Edge(float at) => new(side * 5 + BellGeometry.Front(at), sill, at);
            Vector3 a = Edge(z - 4), b = Edge(z + 4);
            Vector3 outward = Vector3.Cross((b - a).normalized, Vector3.up) * side;
            float width = (b - a).magnitude / 3;
            for (int floor = 0; floor < rows; floor++)
            {
                float lift = floor * 2.9f;
                if (floor == 0)
                {
                    g.Box(sandstone, new(side * 5.01f, sill, z), new(.40f, .22f, 8));
                    g.Box(ashlar, new(side * 4.92f, sill - .13f, z), new(.53f, .082f, 8));
                }
                for (int i = 0; i < 3; i++)
                {
                    var foot = Vector3.Lerp(a, b, (i + .5f) / 3) + Vector3.up * lift;
                    bool watchShop = z == 2 && side > 0 && floor == 0;
                    bool wide = floor == 1 || (side < 0 ? i == 1 : i != 1);
                    string cut = watchShop && i == 1 ? "double_02" : wide ? "large_02" : "small_02";
                    bool lit = floor == 1 && i == (side < 0 ? 0 : 2) || z == -6 && side < 0 && i == 1;
                    kit.Bay(foot, outward, width, 2.9f, "window_centered_" + cut,
                        floor == 0 ? wall : ashlar, lit ? warm : glass, cornice: floor == 0,
                        crownBase: z == 2 && floor == 0 ? 2.34f : null);
                }
            }
            kit.EndSection();
            return rows;
        }

        // The closes and terrace hide the lower storeys. Return the masonry into the
        // gable behind each reveal without intruding into the traversable passage.
        void GableWindows(BellArchitectureKit kit, int side, int edge, int floors)
        {
            float sill = Height(edge + 4) + 4.32f;
            float x = side * 8 + BellGeometry.Front(edge);
            bool terrace = side > 0 && edge == 22;
            for (int floor = terrace ? 0 : 1; floor < floors; floor++)
            {
                if (terrace && floor == 2) kit.EndSection();
                int count = terrace && floor < 2 ? 1 : 2;
                for (int bay = 0; bay < count; bay++)
                {
                    float centre = x + side * (bay == 0 ? -1.5f : 1.5f);
                    float y = sill + floor * 2.9f;
                    var foot = new Vector3(centre, y, edge - .29f);
                    string cut = bay == 0 && !terrace ? "large_02" : "small_02";
                    kit.Bay(foot, Vector3.back, 3, 2.9f, "window_centered_" + cut,
                        terrace ? ashlar : sandstone, floor == 1 && bay == 0 ? warm : glass);
                    float localX = centre - BellGeometry.Front(edge - .19f);
                    g.Box(ashlar, new(localX, y, edge - .19f), new(3, .16f, .52f));
                    g.Box(sandstone, new(localX + (bay == 0 ? -side : side) * 1.32f, y + 1.45f, edge - .19f),
                        new(.36f, 2.9f, .46f));
                }
            }
            kit.EndSection();
            g.Box(ashlar, new(side * 8, sill + floors * 2.9f, edge - .12f), new(6.12f, .24f, .69f));
        }

        void LowerCourt(BellArchitectureKit kit)
        {
            // Preserve the old return limit. Recess the doorway behind the collision plane.
            g.Barrier(new(0, 2, -10.2f), new(10, 5, .4f), Quaternion.identity);
            g.Box(stone, new(0, 4.4f, -12.61f), new(10, 9.6f, 4.18f));
            g.Box(ashlar, new(0, -.05f, -10.29f), new(10, .34f, .58f));
            for (int floor = 0; floor < 3; floor++)
            {
                float y = .12f + floor * 3;
                for (int bay = -1; bay <= 1; bay++)
                {
                    string opening = floor == 0 && bay == 0 ? "door_centered_large_01" :
                        floor == 1 && bay == 0 ? "window_centered_double_02" : "window_centered_large_02";
                    kit.Bay(new(bay * 3, y, -10.24f), Vector3.forward, 3, 3, opening,
                        floor == 0 ? brick : sandstone, floor == 1 && bay < 0 ? warm : glass,
                        cornice: floor > 0, crownBase: floor == 2 ? 2.95f : null);
                }
                if (floor > 0) g.Box(ashlar, new(0, y, -10.31f), new(10, .23f, .52f));
                if (floor == 0 || floor == 2) kit.EndSection();
            }
            foreach (int side in new[] { -1, 1 })
            {
                g.Box(stone, new(side * 4.75f, 4.62f, -10.28f), new(.51f, 9, .56f));
                for (int i = 0; i < 21; i++)
                    g.Box(ashlar, new(side * 4.71f, .33f + i * .43f, -10.14f),
                        new(i % 2 == 0 ? .57f : .49f, .414f, .27f));
                g.Box(slate, new(0, 9.91f, -12.46f + side * 1.27f), new(10.3f, .16f, 3.05f), pitch: side * 31);
            }
            g.Box(stone, new(0, 9.40f, -10.59f), new(10, .63f, .62f));
            g.Box(ashlar, new(0, 9.87f, -10.35f), new(10.13f, .17f, .94f));
            g.Box(brick, new(-2.92f, 10.57f, -12.21f), new(1.65f, 2.28f, .82f));
            g.Box(ashlar, new(-2.92f, 11.71f, -12.21f), new(1.86f, .18f, 1));
            for (int i = -1; i <= 1; i++)
            {
                var basePoint = new Vector3(-2.92f + i * .51f, 11.8f, -12.21f);
                g.Rod(wine, basePoint, basePoint + Vector3.up * (.58f + i * .09f), .17f, .13f);
            }
        }

        void CrowSteps(int side, float z, float eaves)
        {
            // Offset the ridge towards the stair tower. Each cap projects past its riser.
            for (int i = -4; i <= 4; i++)
            {
                float h = .37f + (i < 0 ? 4 + i : 4 - i) * .44f;
                if (i == 0) h += .34f;
                float at = z + i * .54f;
                g.Box(sandstone, new(side * 5.12f, eaves + h/2, at), new(.65f, h, .54f));
                g.Box(ashlar, new(side * 5.09f, eaves + h, at), new(.81f, .11f, .61f));
            }
            g.Rod(iron, new(side*5, eaves+1.1f, z), new(side*4.75f, eaves+1.1f, z), .36f, sides:20);
            g.Rod(frame, new(side*4.75f, eaves+1.1f, z), new(side*4.72f, eaves+1.1f, z), .25f, sides:20);
        }

        void StairTurret(int side, float z, float roof)
        {
            Vector3 P(float h) => new(side * 5.31f, h, z);
            float low = Height(z) + 4.04f;
            g.Rod(sandstone, P(low-.75f), P(low), .36f, 1.14f, 16);
            g.Rod(stone, P(low), P(roof), 1.06f, sides:16);
            for (float at = low; at < roof - 2.1f; at += 2.9f)
            {
                g.Rod(ashlar, P(at), P(at+.17f), 1.17f, 1.11f, 16);
                for (int i = -1; i <= 1; i++)
                {
                    float yaw = i * 45 + 11.25f;
                    var radial = Quaternion.Euler(0,yaw,0) * Vector3.left * side;
                    var p = P(at + 1.39f) + radial * 1.054f;
                    g.Box(iron, p, new(.09f, 1.6f, .395f), yaw:yaw);
                    g.Box(glass, p + radial * .05f, new(.024f, 1.48f, .306f), yaw:yaw);
                    g.Box(sandstone, p - Vector3.up * .79f, new(.31f, .12f, .47f), yaw:yaw);
                }
            }
            g.Rod(sandstone, P(roof-.25f), P(roof+.08f), 1.07f, 1.28f, 16);
            for (int i = 0; i < 7; i++)
            {
                float Radius(float t) => .045f + 1.27f * Mathf.Pow(1 - t / 7, 1.47f);
                g.Rod(slate, P(roof+.08f+.43f*i), P(roof+.51f+.43f*i), Radius(i)+.031f, Radius(i+1), 16);
            }
            g.Rod(brass, P(roof+3), P(roof+3.71f), .102f, .014f);
        }
    }
}
