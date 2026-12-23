using UnityEngine;
using static DetectiveCity.BellTailorCloth;

namespace DetectiveCity
{
    // Match the front of each double-breasted panel to its underlying coat
    // courses. A flat facing would disappear into the chest as the torso bends.
    internal sealed class BellTailorFront
    {
        readonly BellTailorCloth cut;
        readonly Vector3 seat, shoulder, neck;
        readonly int hips, spine;

        internal BellTailorFront(BellTailorCloth mesh, Vector3 waist, Vector3 upper, Vector3 throat,
            int pelvis, int chest, BoneWeight collar)
        {
            cut = mesh;
            seat = waist;
            shoulder = upper;
            neck = throat;
            hips = pelvis;
            spine = chest;
            Stand(collar);
            Cravat(collar);
            ShirtPoints(collar);
            for (int s = -1; s <= 1; s += 2)
            {
                FacingPanel(s);
                Welt(s);
                for (int i = 0; i < 4; i++)
                {
                    float f = .07f + i*.145f;
                    var centre = Vector3.Lerp(seat,shoulder,f);
                    float u = f < .26f ? 1-f/.26f : (f-.26f)/.35f;
                    float width = Mathf.Lerp(.151f,f < .26f ? .184f : .178f,u);
                    float depth = Mathf.Lerp(.126f,f < .26f ? .137f : .133f,u);
                    float x = s*(.041f+.023f*f);
                    var p = Surface(centre,width,depth,x,-.002f);
                    var bind = Bind(f < .26f ? .24f*(1-u) : Mathf.Lerp(.24f,.73f,u));
                    Horn(cut,p,new Vector3(x/width,0,1),bind,.0105f);
                }
            }
        }

        internal static void Horn(BellTailorCloth cloth,Vector3 centre,Vector3 normal,BoneWeight bind,float radius)
        {
            normal.Normalize();
            var across = Vector3.Cross(Vector3.up,normal).normalized;
            var up = Vector3.Cross(normal,across);
            void Rim(float v,float r,float h) =>
                cloth.Row(Band,14,v,t => {
                    float a = t*Mathf.PI*2;
                    return centre + normal*h + (across*Mathf.Cos(a)+up*Mathf.Sin(a))*(r*radius);
                },_ => bind);
            Rim(0,.72f,-.004f);
            Rim(.42f,1,.002f);
            Rim(.65f,.96f,.0045f);
            Rim(.78f,.74f,.0051f);
            Rim(.86f,.61f,.004f);
            Rim(1,.04f,.0038f);
        }

        BoneWeight Bind(float f) => new()
            { boneIndex0 = hips, boneIndex1 = spine, weight0 = 1-f, weight1 = f };

        static Vector3 Surface(Vector3 centre, float width, float depth, float x, float lift) =>
            centre + new Vector3(x,0,depth*Mathf.Sqrt(Mathf.Max(0,1-x*x/(width*width)))+lift);

        void FacingPanel(int s)
        {
            void Roll(float v, Vector3 origin, float w, float d, float inner, float outer, float fall, float weight)
            {
                cut.Row(Facing,12,v,u => {
                    float t = s < 0 ? 1-u : u;
                    float x = s*Mathf.Lerp(inner,outer,t);
                    float ridge = .008f + .006f*Mathf.Sin(t*Mathf.PI);
                    return Surface(origin,w,d,x,ridge) + Vector3.up*(fall*t);
                }, _ => Bind(weight));
            }
            Roll(0,Vector3.Lerp(seat,shoulder,.52f),.171f,.132f,.002f,.008f,0,.61f);
            Roll(.22f,Vector3.Lerp(seat,shoulder,.61f),.178f,.133f,.011f,.050f,.017f,.73f);
            Roll(.45f,shoulder-Vector3.up*.084f,.189f,.132f,.027f,.105f,.018f,1);
            Roll(.55f,shoulder-Vector3.up*.060f,.193f,.132f,.033f,.128f,.030f,1);
            Roll(.63f,shoulder-Vector3.up*.047f,.195f,.130f,.037f,.097f,.015f,1);
            Roll(.72f,shoulder-Vector3.up*.034f,.198f,.126f,.040f,.116f,.028f,1);
            Roll(.83f,shoulder,.203f,.117f,.042f,.113f,.011f,1);
            Roll(.91f,shoulder+Vector3.up*.024f,.207f,.106f,.043f,.103f,.006f,1);
            Roll(1,Vector3.Lerp(shoulder,neck,.74f),.139f,.090f,.046f,.077f,0,1);
        }

        void Welt(int side)
        {
            var centre = Vector3.Lerp(seat,shoulder,.12f);
            var bind = Bind(.11f);
            void Strip(int tile,float v,float h,float lift)
            {
                cut.Row(tile,14,v,u => {
                    float t = side < 0 ? 1-u : u;
                    float a = .48f + .82f*t;
                    return centre + new Vector3(side*(.178f+lift)*Mathf.Sin(a),
                        h + .042f*t, (.143f+lift)*Mathf.Cos(a));
                },_ => bind);
            }
            Strip(Band,0,-.022f,.001f);
            Strip(Band,1,.023f,.002f);
            Strip(Facing,0,-.016f,.004f);
            Strip(Facing,.15f,-.012f,.006f);
            Strip(Facing,.92f,.021f,.006f);
            Strip(Facing,1,.025f,.001f);
        }

        void Stand(BoneWeight collar)
        {
            void BandRow(float v, float y, float w, float d, float gap) =>
                cut.Row((int)BellOutfit.Detective,48,v,t => {
                    float a = Mathf.Lerp(gap,2*Mathf.PI-gap,t);
                    float front = Mathf.Cos(a);
                    // Turn the leading edges under the lapels. The old level
                    // lower edge crossed both facings, leaving square tabs.
                    float turn = Mathf.SmoothStep(0,1,Mathf.InverseLerp(.38f,.98f,front));
                    float tuck = turn*(1-v)*(1-v);
                    return neck + new Vector3(w*Mathf.Sin(a), y-.016f*front+.031f*tuck,
                        d*front-.021f*tuck);
                }, _ => collar);
            BandRow(0,-.039f,.121f,.095f,.56f);
            BandRow(.22f,-.025f,.117f,.099f,.47f);
            BandRow(.48f,-.003f,.108f,.102f,.35f);
            BandRow(.73f,.022f,.094f,.095f,.28f);
            BandRow(.91f,.036f,.084f,.088f,.26f);
            BandRow(1,.038f,.071f,.074f,.25f);
        }

        void ShirtPoints(BoneWeight collar)
        {
            for (int s = -1; s <= 1; s += 2)
            {
                Vector3 At(float x,float y,float z) => neck+new Vector3(s*x,y,z);
                // Mirror the pattern, keeping both outward normals facing the light.
                void Edge(float v,Vector3 inside,Vector3 outside) =>
                    cut.Row(Collar,6,v,u => Vector3.Lerp(inside,outside,s < 0 ? 1-u : u)
                        + Vector3.forward*(.002f*Mathf.Sin(Mathf.PI*u)),_ => collar);
                Edge(0,At(.029f,-.027f,.111f),At(.031f,-.028f,.111f));
                Edge(.52f,At(.020f,-.009f,.110f),At(.047f,-.002f,.099f));
                Edge(1,At(.012f,.018f,.082f),At(.052f,.018f,.079f));
            }
        }

        void Cravat(BoneWeight collar)
        {
            void Fold(float v,Vector3 p,float w,BoneWeight weight) =>
                cut.Row(Wine,12,v,t => p + new Vector3(w*(2*t-1),0,
                    .004f*Mathf.Sin(t*Mathf.PI)+.0016f*Mathf.Cos(t*4*Mathf.PI)), _ => weight);
            Fold(0,Vector3.Lerp(seat,shoulder,.55f)+Vector3.forward*.135f,.004f,Bind(.65f));
            Fold(.3f,shoulder+new Vector3(0,-.065f,.140f),.034f,Bind(1));
            Fold(.58f,shoulder+new Vector3(0,.021f,.12f),.021f,Bind(1));
            Fold(.70f,neck+new Vector3(0,-.029f,.102f),.014f,collar);
            Fold(.80f,neck+new Vector3(0,-.025f,.107f),.019f,collar);
            Fold(.95f,neck+new Vector3(0,.009f,.102f),.026f,collar);
            Fold(1,neck+new Vector3(0,.015f,.070f),.021f,collar);
            cut.Button(Brass,neck+new Vector3(0,-.016f,.111f),collar,.0042f);
        }
    }
}
