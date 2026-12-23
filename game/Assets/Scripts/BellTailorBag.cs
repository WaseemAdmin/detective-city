using UnityEngine;
using static DetectiveCity.BellTailorCloth;

namespace DetectiveCity
{
    // The curved shoulder sling, gusset, piping and buckle all share the suit atlas.
    internal sealed class BellTailorBag
    {
        internal static readonly Vector3 Pivot = new(.127f,.054f,-.181f);
        readonly BellTailorCloth cut;
        readonly Vector3 top;
        readonly BoneWeight bag;

        internal BellTailorBag(BellTailorCloth cloth, Vector3 seat, Vector3 shoulders,
            int hips, int spine, int swivel)
        {
            cut = cloth;
            top = seat + Pivot;
            bag = new BoneWeight { boneIndex0 = swivel, weight0 = 1 };
            Body();
            Strap(seat, shoulders, hips, spine);
            Buckle();
        }

        Vector3 At(float x,float y,float z) => top + new Vector3(x,y,z);

        void Body()
        {
            // Round the corners without rounding away the flat writing case.
            void Course(float y, float w, float d, float v)
            {
                cut.Row(Grain,32,v,t => {
                    float a = (2*t-1)*Mathf.PI;
                    float Rounded(float x) => Mathf.Sign(x)*Mathf.Pow(Mathf.Abs(x),.38f);
                    return At(w*Rounded(Mathf.Sin(a)), y, d*Rounded(Mathf.Cos(a)));
                },_ => bag);
            }
            Course(-.215f,.004f,.002f,0);
            Course(-.212f,.105f,.037f,.05f);
            Course(-.194f,.119f,.049f,.14f);
            Course(-.056f,.122f,.047f,.73f);
            Course(-.012f,.115f,.038f,.94f);
            Course(-.004f,.107f,.002f,1);
            void Flap(float y,float depth,float width,float v)
            {
                cut.Row(Grain,16,v,t => {
                    float x = 1-2*t;
                    return At(x*width, y + .017f*x*x*(1-v), depth+.007f*x*x);
                },_ => bag);
            }
            Flap(-.118f,-.058f,.109f,0);
            Flap(-.108f,-.061f,.119f,.11f);
            Flap(-.038f,-.057f,.122f,.56f);
            Flap(-.006f,-.045f,.118f,.76f);
            Flap(.002f,-.022f,.115f,.88f);
            Flap(-.016f,.039f,.111f,1);
            foreach (int s in new[] {-1,1})
            {
                cut.Cord(Piping,bag,Vector3.forward,new[] { At(.114f*s,-.023f,-.034f),
                    At(.117f*s,-.166f,-.037f),At(.108f*s,-.200f,-.037f),At(.093f*s,-.207f,-.04f),
                    At(0,-.208f,-.041f) },new[] {.003f,.004f,.004f,.003f,.003f});
                cut.Button(Brass,At(.1f*s,-.031f,-.052f),bag,.005f);
            }
            for (int i = -11; i <= 11; i++)
            {
                float x = i/11f;
                var p = At(.103f*x,-.111f+.014f*x*x,-.061f+.005f*x*x);
                cut.Flap(Stitching,bag,bag,p,p-Vector3.right*.005f,
                    p+Vector3.up*.0013f,p-Vector3.right*.005f+Vector3.up*.0013f);
            }
        }

        void Buckle()
        {
            cut.Flap(Piping,bag,bag,At(.015f,-.179f,-.057f),At(-.015f,-.179f,-.057f),
                At(.015f,-.066f,-.065f),At(-.015f,-.066f,-.065f));
            cut.Button(Brass,At(0,-.078f,-.066f),bag,.006f);
            cut.Cord(Brass,bag,Vector3.forward,new[] { At(-.018f,-.119f,-.066f),
                At(.018f,-.119f,-.066f),At(.018f,-.145f,-.066f),
                At(-.018f,-.145f,-.066f),At(-.018f,-.119f,-.066f) },
                new[] {.003f,.003f,.003f,.003f,.003f});
            cut.Cord(Brass,bag,Vector3.right,new[] { At(0,-.145f,-.068f),At(0,-.126f,-.069f) },
                new[] {.002f,.0015f});
        }

        void Strap(Vector3 seat, Vector3 shoulder, int hips, int spine)
        {
            var line = new[] {
                At(-.103f,-.031f,-.014f),At(-.104f,.016f,-.002f),
                seat + new Vector3(.002f,.146f,-.159f),
                Vector3.Lerp(seat,shoulder,.60f)+new Vector3(-.053f,0,-.145f),
                shoulder+new Vector3(-.101f,-.044f,-.126f),
                shoulder+new Vector3(-.132f,.021f,-.094f),
                shoulder+new Vector3(-.142f,.048f,-.046f),
                shoulder+new Vector3(-.143f,.057f,.004f),
                shoulder+new Vector3(-.132f,.036f,.094f),
                shoulder+new Vector3(-.092f,-.041f,.149f),
                Vector3.Lerp(seat,shoulder,.66f)+new Vector3(-.015f,0,.163f),
                seat +new Vector3(.116f,.165f,.12f),
                seat +new Vector3(.167f,.10f,.057f),
                seat +new Vector3(.187f,.065f,-.015f),
                seat +new Vector3(.185f,.044f,-.092f),At(.097f,-.012f,.009f)
            };
            float[] chest = {0,0,.32f,.73f,.95f,1,1,1,1,1,.77f,.34f,.14f,0,0,0};
            // The buckle sits on the straight front section with the same bones as the webbing.
            var loop = Vector3.Lerp(line[9],line[10],.46f) + Vector3.forward*.008f;
            var down = (line[10]-line[9]).normalized;
            var span = Vector3.Cross(Vector3.forward,down).normalized;
            var clasp = new BoneWeight { boneIndex0=spine, weight0=.9f, boneIndex1=hips, weight1=.1f };
            Vector3 Corner(float u,float v) => loop + span*(.021f*u) + down*(.013f*v);
            cut.Cord(Brass,clasp,Vector3.forward,new[]{ Corner(-1,-1),Corner(1,-1),
                Corner(1,1),Corner(-1,1),Corner(-1,-1) },new[]{.0022f,.0022f,.0022f,.0022f,.0022f},8);
            cut.Cord(Brass,clasp,Vector3.forward,new[]{Corner(0,-1),Corner(0,.42f)},
                new[]{.0016f,.0017f});
            cut.Button(Brass,Corner(0,1.96f),clasp,.0036f);

            var last = Vector3.right;
            for (int i = 0; i < line.Length; i++)
            {
                Vector3 tangent = (line[Mathf.Min(i+1,line.Length-1)]-line[Mathf.Max(0,i-1)]).normalized;
                var across = Vector3.ProjectOnPlane(last,tangent).normalized;
                last = across;
                var normal = Vector3.Cross(tangent,across);
                var weight = i < 2 || i == line.Length-1 ? bag : new BoneWeight
                    { boneIndex0 = hips, boneIndex1 = spine, weight0 = 1-chest[i], weight1 = chest[i] };
                // Sweep a flattened oval with a rolled edge along the curve.
                cut.Row(Grain,10,(float)i/(line.Length-1),t => {
                    float a = t*2*Mathf.PI;
                    return line[i]+across*(.019f*Mathf.Cos(a))+normal*(.0043f*Mathf.Sin(a));
                },_ => weight);
            }
        }
    }
}
