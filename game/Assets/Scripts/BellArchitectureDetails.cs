using UnityEngine;

namespace DetectiveCity
{
    internal sealed partial class BellBlock
    {
        void StreetDetails()
        {
            // Keep the bookseller’s gold lettering clear from the opening camera.
            HangingSign(-1, -1.48f, true);
            HangingSign(1, 23.18f, false);
            DressedWindow(23.64f);
            DressedWindow(28.36f);
            WindowBox(-1, 2f, Height(2) + 4.79f);
            WindowBox(1, -.667f, Height(2) + 4.79f);
            GutterLeaves();
        }

        // The thin metal cut-outs are intentionally legible from either end of the street.
        void HangingSign(int side, float z, bool book)
        {
            var centre = new Vector3(side*3.74f, Height(z) + 2.89f, z);
            var top = centre + Vector3.up*.68f;
            var wall = top + Vector3.right*(side*.86f);
            g.Box(iron, wall, new(.28f,.51f,.092f));
            g.Rod(iron,wall,top-Vector3.right*(side*.62f),.03f);
            g.Rod(iron,wall+Vector3.up*.22f,top,.018f);
            g.Rod(brass,top-Vector3.right*(side*.6f),top-Vector3.right*(side*.68f),.054f,.014f);
            foreach (int s in new[] { -1, 1 })
            {
                var link = top + Vector3.right*(s*.28f);
                g.Rod(iron,link,link-Vector3.up*.41f,.012f);
            }
            void Disc(Material m, float radius, float depth) =>
                g.Rod(m,centre-Vector3.forward*depth,centre+Vector3.forward*depth,radius,sides:36);
            Disc(iron,.446f,.023f);
            Disc(brass,.418f,.027f);
            Disc(book ? wine : pine,.398f,.03f);
            Disc(brass,.365f,.031f);
            Disc(iron,.357f,.033f);
            foreach (int s in new[] { -1, 1 })
            {
                if (book)
                {
                    var page = centre + Vector3.right*(s*.125f);
                    g.Box(brass,page-Vector3.up*.023f,new(.248f,.312f,.081f),roll:s*9);
                    g.Box(frame,page,new(.227f,.275f,.092f),roll:s*9);
                    for (int row = -2; row <= 2; row++)
                        g.Box(timber,page+Vector3.up*(row*.037f),new(.156f,.009f,.096f),roll:s*9);
                }
                else
                {
                    foreach (int face in new[] { -1, 1 })
                        Shears(centre + Vector3.forward*(.054f*face), s);
                }
            }
        }

        void Shears(Vector3 pivot, int s)
        {
            var handle = pivot + new Vector3(s*.121f,-.15f,0);
            g.Rod(brass,handle,pivot+new Vector3(-s*.177f,.23f,0),.042f,.007f);
            Vector3 Loop(int i) => handle + new Vector3(.079f*Mathf.Cos(i*Mathf.PI/8),
                .081f*Mathf.Sin(i*Mathf.PI/8),0);
            for (int i = 0; i < 16; i++) g.Rod(brass,Loop(i),Loop(i+1),.016f,sides:5);
        }

        void DressedWindow(float z)
        {
            // Cloth bolts inside the tailor's shallow display, behind its four uprights.
            float y = Height(26) + .12f;
            g.Box(warm,new(4.83f,y+1.91f,z),new(.026f,2.36f,2.68f));
            for (int row = 0; row < 2; row++)
            {
                var shelf = new Vector3(4.68f,y+.73f+.89f*row,z);
                g.Box(timber,shelf,new(.267f,.053f,2.68f));
                for (int i = -5; i <= 5; i++)
                {
                    var foot = shelf + new Vector3(0,.028f,i*.231f);
                    var bolt = i%3 == 0 ? wine : i%2 == 0 ? slate : pine;
                    var tip = foot + Vector3.up*(.65f + .046f*((i+5+row)%4));
                    g.Rod(bolt,foot,tip,.098f,sides:12);
                    g.Rod(frame,tip-Vector3.up*.16f,tip-Vector3.up*.10f,.101f,sides:12);
                }
            }
        }

        void WindowBox(int side, float z, float y)
        {
            var p = new Vector3(4.75f*side,y,z);
            g.Box(boards,p,new(.32f,.19f,1.18f));
            g.Box(timber,p+Vector3.up*.095f,new(.35f,.045f,1.22f));
            g.Box(iron,p+Vector3.up*.115f,new(.27f,.015f,1.11f));
            foreach (float end in new[]{-.45f,.45f})
            {
                var elbow = p + new Vector3(-.18f*side,-.11f,end);
                g.Box(iron,elbow+Vector3.up*.114f,new(.018f,.25f,.041f));
                g.Rod(iron,elbow,elbow+new Vector3(.48f*side,-.23f,0),.023f);
            }
            var random = new System.Random(1298 + side);
            float Next() => (float)random.NextDouble();
            for (int i = 0; i < 38; i++)
            {
                var stem = p + new Vector3((Next()-.5f)*.18f,.12f,Next()-.5f);
                var tip = stem + new Vector3(-side*Next()*.21f,.06f+Next()*.22f,(Next()-.5f)*.21f);
                g.Rod(pine,stem,tip,.004f,sides:4);
                for (int j = 1; j <= 5; j++)
                {
                    var centre = Vector3.Lerp(stem,tip,j*.2f);
                    var dir = Quaternion.Euler(0,Next()*360,0);
                    var edge = dir * new Vector3(.032f,.026f,0);
                    var end = dir * new Vector3(0,.032f,.10f);
                    var green = (i+j)%3 == 0 ? pine : foliage;
                    g.Face(green,centre,centre+edge+end*.37f,centre+end,centre-edge+end*.37f);
                    g.Face(green,centre,centre-edge+end*.37f,centre+end,centre+edge+end*.37f);
                }
            }
        }

        void GutterLeaves()
        {
            // Two folded faces per leaf, concentrated in windrows near the drains.
            var random = new System.Random(1211);
            float Next() => (float)random.NextDouble();
            g.FollowKerb = true;
            for (int i = 0; i < 54; i++)
            {
                float at = Next()*34 - 6;
                int side = Next() < .5f ? -1 : 1;
                for (int k = 0; k < 8; k++)
                {
                    float z = at + Next()*.65f;
                    float x = side * (2.98f - Next()*Next()*1.37f);
                    var c = new Vector3(x,Height(z)+.009f,z);
                    var rotation = Quaternion.Euler(Slope(z),0,0) * Quaternion.Euler(0,Next()*360,0);
                    var a = rotation * Vector3.forward * (.032f + .041f*Next());
                    var b = rotation * Vector3.right * .024f;
                    var fold = Vector3.up * .007f;
                    var leaf = k%3 == 0 ? wine : k%2 == 0 ? timber : boards;
                    g.Face(leaf,c-a,c+a,c+a*.15f+b+fold,c-a*.29f+b+fold);
                    g.Face(leaf,c+a,c-a,c-a*.29f-b+fold,c+a*.15f-b+fold);
                }
            }
            g.FollowKerb = false;
        }
    }
}
