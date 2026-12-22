using UnityEngine;

namespace DetectiveCity
{
    internal sealed partial class BellBlock
    {
        void Terrace()
        {
            g.FollowKerb = true;
            Strip(brick, 5, 8, 6, 22, 2.31f, -.29f);
            Strip(ashlar, 4.825f, 5.295f, 6, 22, 2.42f, 2.23f);
            foreach (int end in new[] { 6, 22 })
                g.Box(sandstone,new(6.5f,Height(end)+1,end),new(3,2.61f,.11f),true);
            for (int j = 0; j <= 8; j++)
            {
                float z = 6 + j * 2;
                var p = new Vector3(5, Height(z) + 2.39f, z);
                g.Rod(iron, p, p + Vector3.up * 1.29f, .066f, .042f);
                g.Rod(iron, p, p + Vector3.up * .21f, .11f, .073f);
                g.Rod(iron, p + Vector3.up * 1.2f, p + Vector3.up * 1.32f, .096f, .025f);
                if (j % 3 == 0) Lamp(5, Height(z) + .53f, z, 0);
                if (j == 8) break;
                float angle = Slope(z+1);
                g.Box(ashlar, new(4.96f, Height(z + 1) + .39f, z + 1),
                    new(.22f, .47f, 1.99f), pitch:angle);
                g.Box(ashlar, new(4.915f, Height(z) + 1.48f, z + .18f),
                    new(.21f, 1.78f, .34f), pitch:angle);
                for (int i = -4; i <= 4; i++)
                {
                    float a = i * .304f;
                    float at = z + 1.18f + .71f * Mathf.Sin(a);
                    g.Box(i == 0 ? frame : ashlar,
                        new(4.957f,Height(at)+1.22f+.71f*Mathf.Cos(a),at),
                        new(.19f,i == 0 ? .31f : .18f,.209f),pitch:a*Mathf.Rad2Deg);
                }
                var scupper = new Vector3(5,Height(z+1.18f)+1.25f,z+1.18f);
                g.Rod(iron,scupper,scupper-Vector3.right*.11f,.237f,sides:16);
                g.Rod(brass,scupper-Vector3.right*.11f,scupper-Vector3.right*.146f,.145f,sides:16);
            }
            for (int z = 6; z < 22; z++)
                foreach (float h in new[] { 2.56f, 3.31f, 3.47f })
                    g.Box(iron, new(5, Height(z+.5f) + h, z+.5f), new(.075f, .055f, 1.012f), pitch:Slope(z+.5f));
            g.FollowKerb = false;
            foreach (int z in new[] { 10, 18 })
            {
                g.Box(stone, new(10, 4.6f, z), new(4, 10, 8));
                g.Box(ashlar, new(8, 9.6f, z), new(.51f, .25f, 8));
                g.Box(slate, new(10, 10.57f, z), new(5.15f, .23f, 8), roll:27);
            }
            for (int i = 0; i < 6; i++)
                Sash(1, 7.5f + 2.55f * i, 7.32f, i == 2, -2.72f);
            Lamp(-5.75f, Height(18) + .14f, 18, 0);
        }

        void Lamp(float x, float y, float z, int side)
        {
            Vector3 P(float h) => new(x, y + h, z);
            if (side != 0)
            {
                Vector3 wall = P(3.05f) + Vector3.right * (side * .86f);
                g.Box(iron, wall, new(.13f, .74f, .21f));
                g.Rod(iron, wall, P(3.05f), .039f);
                var previous = wall - Vector3.up * .35f;
                for (int j = 1; j <= 8; j++)
                {
                    float t = j / 8f;
                    var next = Vector3.Lerp(wall, P(3.05f), t) - Vector3.up * (.35f * (1 - t * t));
                    g.Rod(iron, previous, next, .022f);
                    previous = next;
                }
            }
            else if (x < 0)
            {
                g.Rod(iron, P(4.7f), P(3.85f), .031f);
            }
            g.Rod(iron, P(3.02f), P(3.28f), .05f, .087f);
            g.Rod(iron, P(3.23f), P(3.28f), .164f, .193f, 6);
            g.Rod(glow, P(3.28f), P(3.69f), .163f, .23f, 6);
            for (int j = 0; j < 6; j++)
            {
                float a = j * Mathf.PI / 3;
                Vector3 u = new(Mathf.Sin(a), 0, Mathf.Cos(a));
                g.Rod(iron, P(3.27f) + .17f * u, P(3.71f) + .24f * u, .014f, sides:5);
            }
            g.Rod(iron, P(3.68f), P(3.73f), .257f, .277f, 6);
            g.Rod(iron, P(3.73f), P(3.86f), .277f, .09f, 6);
            g.Rod(brass, P(3.86f), P(3.92f), .081f, .054f);
            g.Rod(iron, P(3.92f), P(4.035f), .048f, .009f);
        }
    }
}
