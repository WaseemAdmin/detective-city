using UnityEngine;

namespace DetectiveCity
{
    internal sealed partial class BellBlock
    {
        // Leave both ends open for the passage behind the seller and the handoff at z=6.53.
        void ProduceStand()
        {
            const float x = -3.77f, z = 7.54f, top = 1.135f;
            g.Barrier(new(x,.66f,z),new(.58f,.95f,1.84f),Quaternion.identity);
            for (int i = -1; i <= 1; i++)
                g.Box(boards, new(x+i*.192f,top-.035f,z),new(.188f,.07f,1.84f));
            for (int i = 0; i < 12; i++)
            {
                float at = 6.698f + i*.153f;
                float foot = Height(at) + .112f;
                g.Box(i % 5 == 0 ? timber : pine, new(-3.515f,(foot+1.07f)/2,at),
                    new(.047f,1.07f-foot,.151f));
            }
            foreach (int s in new[] {-1,1})
            {
                float end = z + s*.858f;
                float foot = Height(end) + .115f;
                foreach (float dx in new[] { -.22f, .22f })
                    g.Box(timber,new(x+dx,(top+foot)/2,end),new(.082f,top-foot,.084f));
                g.Box(pine,new(x,(foot+1.07f)/2,end),new(.51f,1.07f-foot,.056f));
                g.Box(timber,new(x+ .27f,.971f,end),new(.067f,.1f,.107f));
                g.Rod(iron,new(-5.82f,3.5f,end),new(-3.23f,2.51f,end),.026f);
                g.Rod(iron,new(-5.82f,2.56f,end),new(-3.23f,2.51f,end),.022f);
            }
            g.Box(timber,new(-3.48f,1.015f,z),new(.079f,.1f,1.84f));
            g.Box(timber,new(-3.48f,.437f,z),new(.07f,.095f,1.84f),pitch:Slope(z));
            g.Rod(iron,new(-3.23f,2.51f,6.2f),new(-3.23f,2.51f,8.8f),.034f);
            Awning();
            StallFittings();
            for (int row = 0; row < 3; row++)
            {
                float at = 7.04f + row*.565f;
                Tray(new(x,top,at), row == 1 ? pear : apple);
            }
            Freight(-4.33f,11.78f);
            BookBarrow();
        }

        void StallFittings()
        {
            // Shelves remain inside the shutter recess, clear of the seller's working lane.
            for (int shelf = 0; shelf < 2; shelf++)
            {
                float h = 1.24f + shelf*.52f;
                g.Box(timber, new(-5.46f,h,7.55f), new(.38f,.044f,2.42f));
                for (int i = 0; i < 7; i++)
                {
                    var jar = new Vector3(-5.44f,h+.023f,6.52f+i*.315f);
                    float rise = .17f + .023f*((i*7+shelf)%5);
                    bool tall = i%3 == shelf;
                    var cap = jar + Vector3.up*rise;
                    var clay = tall ? wine : pine;
                    g.Rod(clay,jar,cap,.095f,.104f,12);
                    g.Rod(clay,cap,cap+Vector3.up*.039f,.104f,.065f,12);
                    g.Rod(frame,cap+Vector3.up*.039f,cap+Vector3.up*.055f,.081f,.077f,12);
                    g.Box(frame,jar+new Vector3(.099f,rise*.54f,0),new(.011f,.061f,.091f));
                }
            }
            var lamp = new Vector3(-4.28f, 2.42f, 7.82f);
            g.Rod(iron,lamp,lamp+Vector3.up*.48f,.011f);
            g.Rod(glow,lamp-Vector3.up*.12f,lamp+Vector3.up*.045f,.071f,.086f,12);
            g.Rod(iron,lamp+Vector3.up*.04f,lamp+Vector3.up*.14f,.17f,.045f,16);
            g.Rod(brass,lamp-Vector3.up*.136f,lamp-Vector3.up*.111f,.062f,.08f,12);
        }

        void Awning()
        {
            // Curved canvas over two triangular wall brackets with a scalloped hanging hem.
            for (int i = 0; i < 12; i++)
            {
                var cloth = i%2 == 0 ? wine : frame;
                float at = 6.24f + .21f*i;
                Vector3 P(float t, float offset) =>
                    new(-5.82f + 2.59f*t, 3.55f - .99f*t - .104f*Mathf.Sin(t*Mathf.PI), at+offset);
                for (int j = 0; j < 6; j++)
                {
                    float t = j/6f, next = (j+1)/6f;
                    var a = P(t,0); var b = P(t,.21f);
                    var c = P(next,.21f); var d = P(next,0);
                    g.Face(cloth,a,b,c,d);
                    g.Face(cloth,d,c,b,a);
                    Vector3 Hem(float u) => P(1,.21f*u) - Vector3.up*(.119f+.084f*Mathf.Sin(u*Mathf.PI));
                    g.Face(cloth,P(1,.21f*t),P(1,.21f*next),Hem(next),Hem(t));
                }
            }
        }

        void Tray(Vector3 p, Material fruit)
        {
            g.Box(timber,p+Vector3.up*.018f,new(.51f,.035f,.546f));
            foreach (int s in new[] {-1,1})
            {
                g.Box(timber,p+new Vector3(.24f*s,.073f,0),new(.026f,.121f,.54f));
                g.Box(timber,p+new Vector3(0,.073f,.258f*s),new(.47f,.121f,.023f));
            }
            var grip = p + new Vector3(.276f,.048f,0);
            foreach (int side in new[]{-1,1})
            {
                var pivot = p+new Vector3(.249f,.096f,side*.086f);
                g.Rod(iron,pivot,grip+Vector3.forward*(side*.068f),.005f,sides:6);
                g.Rod(brass,pivot,pivot+Vector3.right*.012f,.009f);
            }
            g.Rod(timber,grip-Vector3.forward*.069f,grip+Vector3.forward*.069f,.009f,sides:8);

            for (int layer = 0; layer < 2; layer++)
            for (int i = 0; i < 4-layer; i++)
            for (int j = 0; j < 5-layer; j++)
            {
                var basePoint = p + new Vector3((i-1.5f+.5f*layer)*.108f, .035f+layer*.069f,
                    (j-2+.5f*layer)*.095f);
                float r = .043f + .002f*((i+2*j)%3);
                float variation = Mathf.Sin(35*i + 12*j + 4*layer + p.z);
                var lean = new Vector3(.008f*variation, 0, .006f*Mathf.Cos(i*5+j));
                var mid = basePoint + Vector3.up*r + lean;
                bool tapered = fruit == pear;
                var crown = mid + lean + Vector3.up*(tapered ? .064f : .034f);
                g.Lathe(fruit,mid,layer == 0 ? 9 : 16,11,(row,angle) => {
                    float t = row*.1f;
                    float y = -Mathf.Cos(t*Mathf.PI);
                    float lobes = Mathf.Cos(5*angle+variation);
                    float radius = r * Mathf.Max(.02f,Mathf.Sin(t*Mathf.PI)) * (1+.037f*lobes);
                    radius *= tapered ? 1-.52f*Mathf.Max(0,y) : 1+.085f*y;
                    float h = .043f*y + (tapered ? .028f*y*y : .002f*lobes)*Mathf.Max(0,y);
                    if (row == 10) h = tapered ? .064f : .034f;
                    return mid + lean*y + new Vector3(radius*Mathf.Sin(angle),h,radius*Mathf.Cos(angle));
                });
                if (layer == 0) continue;
                g.Rod(timber,crown,crown+lean+Vector3.up*.017f,.002f,sides:4);
                if (variation > .35f)
                {
                    var stem = crown+lean*.64f+Vector3.up*.011f;
                    var tip = stem+new Vector3(.015f,.012f,.023f);
                    var edge = new Vector3(.008f,0,-.005f);
                    var centre = (tip+stem)*.5f+Vector3.up*.003f;
                    g.Face(pine,stem,centre-edge,tip,centre+edge);
                    g.Face(pine,stem,centre+edge,tip,centre-edge);
                }
            }
        }

        void Freight(float x, float z)
        {
            float ground = Height(z) + .12f;
            g.Barrier(new(x,ground+.46f,z),new(.68f,.96f,.78f),Quaternion.identity);
            for (int level = 0; level < 2; level++)
            {
                var p = new Vector3(x,ground+.235f+level*.47f,z);
                for (int s = -1; s <= 1; s+=2)
                {
                    for (int board = -2; board <= 2; board++)
                    {
                        g.Box(boards,p+new Vector3(s*.3f,board*.094f,0),new(.04f,.088f,.745f));
                        g.Box(boards,p+new Vector3(0,board*.094f,s*.355f),new(.57f,.088f,.034f));
                    }
                    g.Box(iron,p+new Vector3(0,.234f,s*.26f),new(.65f,.015f,.04f));
                    g.Box(iron,p+new Vector3(.32f,0,s*.26f),new(.015f,.47f,.04f));
                }
                g.Box(timber,p+Vector3.up*.21f,new(.58f,.043f,.69f));
                g.Box(pine,p+Vector3.right*.336f,new(.033f,.071f,.79f),pitch:level==0 ? 29 : -29);
            }
        }

        void BookBarrow()
        {
            var p = new Vector3(-4.09f,.86f,3.89f);
            g.Barrier(p-Vector3.up*.32f,new(.42f,.89f,1.15f),Quaternion.identity);
            g.Box(boards,p,new(.42f,.067f,1.15f));
            foreach (int s in new[] {-1,1})
            {
                g.Box(pine,p+new Vector3(0,-.367f,s*.49f),new(.39f,.74f,.06f));
                g.Box(timber,p+new Vector3(0,.13f,s*.55f),new(.42f,.26f,.035f));
            }
            Material[] covers = { wine, pine, slate, timber };
            for (int i = 0; i < 22; i++)
            {
                float h = .19f + .017f*(i*7%6);
                var spine = p + new Vector3(-.055f,.034f+h/2,-.49f+i*.046f);
                g.Box(covers[i%4],spine,new(.22f,h,.043f));
                g.Box(brass,spine+new Vector3(.112f,h*.26f,0),new(.006f,.015f,.04f));
            }
            for (int i = 0; i < 4; i++)
                g.Box(covers[(i+1)%4],p+new Vector3(.15f,.05f+.032f*i,-.23f),new(.152f,.032f,.239f),yaw:i*5-8);
        }
    }
}
