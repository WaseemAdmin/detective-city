using System;
using UnityEngine;
using static DetectiveCity.BellTailorCloth;

namespace DetectiveCity
{
    internal sealed class BellTailorPattern
    {
        readonly Transform root;
        readonly Transform[] bones;
        readonly BellOutfit role;
        readonly BellTailorCloth cut = new();
        readonly int coat, hips, spine, head, neck;
        readonly Vector3 seat, shoulder, throat;
        readonly float floor;
        bool Officer => role == BellOutfit.Constable;
        bool Shop => role == BellOutfit.Bookseller || role == BellOutfit.Seller;
        bool Lead => role == BellOutfit.Detective;

        internal BellTailorPattern(Transform actor, Transform[] rig, BellOutfit outfit)
        {
            root = actor;
            bones = rig;
            role = outfit;
            coat = role switch {
                BellOutfit.Seller => Moss, BellOutfit.Customer => Tweed, _ => (int)role
            };
            hips = Joint("Hips");
            spine = Joint("Spine");
            head = Joint("Head");
            neck = Joint("neck");
            seat = At(hips);
            shoulder = (At(Joint("LeftArm")) + At(Joint("RightArm"))) * .5f;
            throat = At(neck);
            floor = Mathf.Min(Sole("Left"), Sole("Right"));
        }

        int Joint(string name) => Array.FindIndex(bones, b => b.name == name);
        Vector3 At(int i) => root.InverseTransformPoint(bones[i].position);
        float Sole(string side) => Mathf.Min(At(Joint(side + "Foot")).y - .131f,
            At(Joint(side + "ToeBase")).y - .045f);
        static BoneWeight Pin(int a) => new() { boneIndex0 = a, weight0 = 1 };
        static BoneWeight Mix(int a, int b, float f) => new()
            { boneIndex0 = a, boneIndex1 = b, weight0 = 1-f, weight1 = f };

        internal Mesh Cut(BellTailorPortrait face)
        {
            foreach (int side in new[] { -1, 1 })
            {
                string prefix = side < 0 ? "Left" : "Right";
                Leg(prefix);
                Sleeve(prefix);
                Panel(side, Joint(prefix + "UpLeg"));
            }
            Trimmings();
            Hat();
            face?.Trim(cut);
            if (Lead) new BellTailorBag(cut,seat,shoulder,hips,spine,Joint("Satchel swivel"));
            if (role == BellOutfit.Customer) Shawl();
            if (role == BellOutfit.Seller) WorkApron();
            return cut.Finish(bones, root, role + " tailored suit");
        }

        void Panel(int side, int thigh)
        {
            int steps = Lead ? 36 : 16;
            int vent = Lead ? Joint(side < 0 ? "Left vent" : "Right vent") : thigh;
            float length = role switch {
                BellOutfit.Courier => .21f, BellOutfit.Clerk => .32f,
                BellOutfit.Constable => .34f, BellOutfit.Seller => .24f,
                BellOutfit.Detective => .51f, BellOutfit.Customer => .56f, _ => .445f
            };
            void Course(Vector3 centre, float width, float deep, float v, float swing, float chest)
            {
                // Two independently weighted halves meet above the centre vent.
                cut.Row(coat, steps, v, t => {
                    float a = Mathf.PI * (side < 0 ? t-1 : t);
                    float crease = Mathf.Cos(11*a+v*2);
                    float fold = (.012f*crease-.005f*Mathf.Cos(22*a+v*4))*swing
                        + .003f*Mathf.Sin(12*a+v*4) - .005f*Mathf.Pow(Mathf.Abs(Mathf.Sin(3*a)),12);
                    // Room over the advancing knee in the detective's long coat.
                    float clearance = Lead ? .048f*swing*Mathf.Max(0,Mathf.Cos(a)) : 0;
                    float split = side * swing * (Mathf.Cos(a) < 0 ? .018f : .005f);
                    return centre + new Vector3(Mathf.Sin(a)*(width + fold) + split,
                        -Mathf.Cos(a)*swing*.011f, Mathf.Cos(a)*(deep + fold + clearance));
                }, t => {
                    if (swing <= 0) return Mix(hips,spine,chest);
                    float back = side < 0 ? 1-t : t;
                    float drag = Lead ? Mathf.SmoothStep(0,.55f,back) : 0;
                    float leg = Lead ? Mathf.Lerp(swing,Mathf.Sqrt(swing),Mathf.Max(0,Mathf.Cos(back*Mathf.PI))) : swing;
                    return new BoneWeight { boneIndex0 = hips, boneIndex1 = thigh, boneIndex2 = vent,
                        weight0 = 1-leg, weight1 = leg*(1-drag), weight2 = leg*drag };
                });
            }
            Course(seat - Vector3.up * length, .25f, .203f, 0, .91f, 0);
            Course(seat - Vector3.up * (length-.012f), .249f, .202f, .022f, .90f, 0);
            Course(seat - Vector3.up * (length*.82f), .237f, .198f, .10f, .84f, 0);
            Course(seat - Vector3.up * (length*.61f), .218f, .182f, .18f, .69f, 0);
            Course(seat - Vector3.up * .095f, .195f, .148f, .33f, .22f, 0);
            Course(seat, .184f, .137f, .43f, 0, 0);
            Course(Vector3.Lerp(seat, shoulder, .26f), .151f, .126f, .53f, 0, .24f);
            Course(Vector3.Lerp(seat, shoulder, .61f), .178f, .133f, .69f, 0, .73f);
            Course(shoulder - Vector3.up*.06f, .193f, .132f, .78f, 0, 1);
            Course(shoulder + Vector3.up*.024f, .207f, .106f, .88f, 0, 1);
            Course(Vector3.Lerp(shoulder, throat, .74f), .139f, .09f, .94f, 0, 1);
            Course(throat + Vector3.up*.008f, .073f, .075f, 1, 0, 1);
        }

        void Sleeve(string prefix)
        {
            int arm = Joint(prefix+"Arm"), fore = Joint(prefix+"ForeArm"), hand = Joint(prefix+"Hand");
            Vector3 a = At(arm), b = At(fore), c = At(hand);
            const int n = 14;
            cut.Oval(coat, Lead ? Vector3.Lerp(c,b,.055f) : c + Vector3.down*.018f, Pin(fore), n, 0, .052f, .057f);
            cut.Oval(coat, Vector3.Lerp(c,b,.14f), Pin(fore), n, .1f, .055f, .06f);
            cut.Oval(coat, Vector3.Lerp(c,b,.49f), Pin(fore), n, .25f, .058f, .064f);
            cut.Oval(coat, Vector3.Lerp(c,b,.58f), Pin(fore), n, .29f, .064f, .069f);
            cut.Oval(coat, Vector3.Lerp(c,b,.61f), Pin(fore), n, .30f, .061f, .065f);
            cut.Oval(coat, Vector3.Lerp(c,b,.69f), Pin(fore), n, .32f, .062f, .068f);
            cut.Oval(coat, Vector3.Lerp(c,b,.86f), Mix(fore,arm,.13f), n, .42f, .059f, .066f);
            cut.Oval(coat, Vector3.Lerp(c,b,.93f), Mix(fore,arm,.31f), n, .45f, .068f, .074f);
            cut.Oval(coat, Vector3.Lerp(c,b,.96f), Mix(fore,arm,.38f), n, .46f, .062f, .068f);
            cut.Oval(coat, b, Mix(fore,arm,.48f), n, .48f, .069f, .074f);
            cut.Oval(coat, Vector3.Lerp(b,a,.18f), Pin(arm), n, .57f, .066f, .072f);
            cut.Oval(coat, Vector3.Lerp(b,a,.72f), Pin(arm), n, .77f, .078f, .086f);
            cut.Oval(coat, a, Mix(arm,spine,.23f), n, .89f, .077f, .085f);
            cut.Oval(coat, a + Vector3.up*.04f, Mix(arm,spine,.5f), n, .96f, .052f, .063f);
            cut.Oval(coat, a + Vector3.up*.053f, Mix(arm,spine,.62f), n, 1, .002f, .002f);
            if (Lead)
            {
                Cuff(prefix == "Left" ? -1 : 1, c, b, Pin(fore));
                return;
            }
            cut.Oval(Collar, c - Vector3.up*.03f, Pin(fore), n, 0, .044f, .047f);
            cut.Oval(Collar, c, Pin(fore), n, 1, .046f, .05f);
            if (role == BellOutfit.Seller)
            {
                void Roll(float f, float v, float r) =>
                    cut.Oval(Apron, Vector3.Lerp(c,b,f), Pin(fore), n, v, r, r+.005f);
                Roll(0,0,.053f);
                Roll(.025f,.14f,.063f);
                Roll(.12f,.60f,.062f);
                Roll(.16f,.84f,.067f);
                Roll(.20f,1,.055f);
                return;
            }
            cut.Oval(Felt, c, Pin(fore), n, 0, .055f, .061f);
            cut.Oval(Felt, c + Vector3.up*.014f, Pin(fore), n, 1, .055f, .061f);
        }

        void Cuff(int side, Vector3 wrist, Vector3 elbow, BoneWeight bind)
        {
            var up = (elbow-wrist).normalized;
            var front = Vector3.ProjectOnPlane(Vector3.forward,up).normalized;
            var right = Vector3.Cross(up,front);
            void Fold(int fabric, float h, float radius, float v) =>
                cut.Row(fabric,24,v,t => {
                    float a = 2*Mathf.PI*t;
                    return wrist + up*h + right*(radius*Mathf.Sin(a)) +
                        front*((radius+.005f)*Mathf.Cos(a));
                },_ => bind);
            Fold(Hide,-.046f,.034f,0);
            Fold(Hide,-.042f,.039f,.1f);
            Fold(Hide,-.039f,.040f,.23f);
            Fold(Hide,-.035f,.037f,.35f);
            Fold(Hide,-.021f,.039f,.86f);
            Fold(Hide,.002f,.038f,1);
            Fold(Collar,-.029f,.034f,0);
            Fold(Collar,-.028f,.044f,.08f);
            Fold(Collar,.016f,.046f,1);
            Fold(coat,-.014f,.044f,0);
            Fold(coat,-.014f,.055f,.08f);
            Fold(coat,-.010f,.057f,.14f);
            Fold(coat,.054f,.061f,.90f);
            Fold(coat,.057f,.056f,1);
            Fold(Band,.037f,.061f,0);
            Fold(Band,.039f,.062f,1);
            Fold(Facing,.039f,.061f,0);
            Fold(Facing,.043f,.063f,.3f);
            Fold(Facing,.046f,.063f,.7f);
            Fold(Facing,.048f,.061f,1);
            for (int i=0; i<3; i++)
                BellTailorFront.Horn(cut,wrist + up*(.001f+i*.016f) + right*(side*.056f) - front*.015f,
                    right*side-front*.22f,bind,.0058f);
        }

        void Leg(string prefix)
        {
            int thigh = Joint(prefix+"UpLeg"), shin = Joint(prefix+"Leg"), foot = Joint(prefix+"Foot");
            Vector3 a = At(foot), k = At(shin), h = At(thigh);
            const int n = 14;
            cut.Oval(Trouser, a - Vector3.up*.015f, Pin(shin), n, 0, .063f, .076f);
            cut.Oval(Trouser, a - Vector3.up*.009f, Pin(shin), n, .025f, .068f, .079f);
            cut.Oval(Trouser, Vector3.Lerp(a,k,.07f), Pin(shin), n, .09f, .073f, .082f);
            cut.Oval(Trouser, Vector3.Lerp(a,k,.17f), Pin(shin), n, .14f, .068f, .074f);
            cut.Oval(Trouser, Vector3.Lerp(a,k,.69f), Pin(shin), n, .39f, .077f, .082f);
            cut.Oval(Trouser, k, Mix(shin,thigh,.5f), n, .54f, .074f, .08f);
            cut.Oval(Trouser, Vector3.Lerp(k,h,.23f), Pin(thigh), n, .67f, Lead ? .065f : .08f, Lead ? .068f : .089f);
            cut.Oval(Trouser, h, Pin(thigh), n, .94f, .092f, .108f);
            cut.Oval(Trouser, seat + (h-seat)*.78f, Pin(hips), n, 1, .091f, .096f);

            AnkleBoot(foot, Joint(prefix+"ToeBase"), shin, prefix == "Left" ? -1 : 1);
        }

        void AnkleBoot(int foot, int toe, int shin, int side)
        {
            var ankle = At(foot);
            var origin = new Vector3(ankle.x, floor, ankle.z);
            var axis = Vector3.ProjectOnPlane(At(toe) - ankle, Vector3.up);
            var forward = axis.normalized;
            var lateral = Vector3.Cross(Vector3.up, forward);
            int sides = role == BellOutfit.Detective ? 28 : 16;

            // Both leather and sole flex at the same metatarsal line. Keep the
            // heel and ball on the existing gait contact plane, lifting the toe.
            void Last(int tile, float v, float rear, float tip, float width, float y,
                float arch = 0, float spring = 0, float shinWeight = 0)
            {
                float Along(float t) => Mathf.Lerp(rear, tip, .5f + .5f*Mathf.Cos((2*t-1)*Mathf.PI));
                cut.Row(tile, sides, v, t => {
                    float z = Along(t);
                    float ball = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.035f, .146f, z));
                    float waist = Mathf.Clamp01(1 - Mathf.Abs(z-.045f)/.062f);
                    float x = Mathf.Sin((2*t-1)*Mathf.PI);
                    x *= width * (1 + .21f*ball - .14f*waist + .17f*Mathf.Max(0, -z/.07f));
                    x -= side*.008f*ball;
                    float rise = arch*(1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(.016f,.113f,z)));
                    rise += spring*Mathf.SmoothStep(0,1,Mathf.InverseLerp(.157f,.215f,z));
                    return origin + lateral*x + forward*z + Vector3.up*(y+rise);
                }, t => shinWeight > 0 ? Mix(foot, shin, shinWeight) :
                    Mix(foot, toe, Mathf.SmoothStep(0, .92f,
                        Mathf.InverseLerp(axis.magnitude-.048f, axis.magnitude+.055f, Along(t)))));
            }

            // Stacked heel, waisted outsole and a narrow projecting welt.
            Last(Band, 0, -.068f, .025f, .039f, .002f);
            cut.CloseSole(sides);
            Last(Band, 1, -.069f, .026f, .040f, .009f);
            Last(Boot, 0, -.069f, .026f, .040f, .009f);
            Last(Boot, .75f, -.071f, .028f, .041f, .024f);
            Last(Boot, 1, -.070f, .029f, .041f, .028f);
            Last(Band, 0, -.075f, .212f, .056f, .002f, .021f, .012f);
            cut.CloseSole(sides);
            Last(Band, 1, -.077f, .215f, .058f, .014f, .021f, .012f);
            Last(Hide, 0, -.077f, .215f, .058f, .014f, .021f, .012f);
            Last(Hide, .6f, -.077f, .215f, .058f, .018f, .021f, .012f);
            Last(Hide, 1, -.073f, .211f, .055f, .020f, .021f, .012f);
            Last(Boot, 0, -.073f, .211f, .055f, .020f, .021f, .012f);
            Last(Boot, 1, -.071f, .209f, .054f, .023f, .021f, .012f);

            // Rounded toe, sloping vamp and a hollow behind the ankle bone.
            Last(Boot, 0, -.071f, .209f, .054f, .023f, .021f, .012f);
            Last(Boot, .13f, -.072f, .206f, .055f, .045f, .015f, .007f);
            Last(Boot, .26f, -.070f, .189f, .054f, .064f, .011f);
            Last(Boot, .41f, -.061f, .122f, .052f, .084f);
            Last(Boot, .55f, -.056f, .087f, .048f, .112f, shinWeight:.12f);
            Last(Boot, .72f, -.050f, .063f, .046f, .137f, shinWeight:.48f);
            Last(Boot, 1, -.054f, .055f, .050f, .191f, shinWeight:.92f);

            // Raised backstay over the stitched join of the two leather quarters.
            void Stay(float v, float z, float y, float halfWidth, float blend)
            {
                cut.Row(Hide, 2, v, t => origin + lateral*((1-2*t)*halfWidth)
                    + forward*(z + .003f*Mathf.Abs(2*t-1)) + Vector3.up*y,
                    _ => Mix(foot, shin, blend));
            }
            Stay(0, -.074f, .043f, .009f, 0);
            Stay(.23f, -.075f, .060f, .008f, 0);
            Stay(.42f, -.073f, .075f, .007f, 0);
            Stay(.56f, -.064f, .084f, .007f, 0);
            Stay(.78f, -.059f, .112f, .008f, .12f);
            Stay(1, -.053f, .137f, .010f, .48f);
        }

        void Trimmings()
        {
            var chest = Pin(spine);
            var collar = Mix(neck, spine, .48f);
            if (Lead) new BellTailorFront(cut,seat,shoulder,throat,hips,spine,collar);
            else
            {
                cut.Oval(Felt, throat - Vector3.up*.041f, collar, 26, 0, .132f, .109f);
                cut.Oval(Felt, throat + Vector3.up*.018f, collar, 26, .6f, .102f, .091f);
                cut.Oval(Felt, throat + Vector3.up*.022f, collar, 26, 1, .071f, .073f);
            }
            Neckcloth(collar);
            if (Lead) BackBelt();
            foreach (int s in new[] { -1, 1 })
            {
                if (role != BellOutfit.Seller) Lapel(s, chest);
                if (Lead || Shop) continue;
                var waist = seat + new Vector3(.093f*s, .006f, -.124f);
                cut.Flap(Felt, Pin(hips), Pin(hips), waist + new Vector3(-.042f,0,-.023f*s),
                    waist + new Vector3(.042f,0,.023f*s), waist + new Vector3(-.042f,.037f,-.023f*s),
                    waist + new Vector3(.042f,.037f,.023f*s));
            }
            for (int i = 0; !Lead && role != BellOutfit.Seller && i < 5; i++)
            {
                float f = .16f + i*.174f;
                var at = Vector3.Lerp(seat,shoulder,f) + Vector3.forward*.135f;
                var weight = Mix(hips,spine,f);
                if (Officer)
                {
                    cut.Button(Officer ? Brass : Boot,at - Vector3.right*.038f,weight,.010f);
                    cut.Button(Officer ? Brass : Boot,at + Vector3.right*.038f,weight,.010f);
                }
                else cut.Button(Band,at,weight,.011f);
            }
            if (Officer || Shop)
            {
                int belt = Shop ? Apron : Boot;
                cut.Oval(belt, seat + Vector3.up*.052f, Pin(hips), 26, 0, .182f, .142f);
                cut.Oval(belt, seat + Vector3.up*.10f, Pin(hips), 26, 1, .173f, .14f);
                if (Shop)
                {
                    for (int k = 0; k <= 4; k++)
                    {
                        float f = k*.25f;
                        cut.Row(Apron,18,f,t => {
                            float a = (t-.5f)*1.99f;
                            float d = Mathf.Lerp(.216f,.148f,f)+.004f*Mathf.Sin(26*a);
                            return seat + new Vector3((d+.03f)*Mathf.Sin(a),-.38f+.46f*f,d*Mathf.Cos(a));
                        }, _ => Pin(hips));
                    }
                }
            }
        }

        void Lapel(int side, BoneWeight chest)
        {
            Vector3 Point(float x,float y,float z) => shoulder + new Vector3(side*x,y,z);
            int tile = Officer ? coat : Facing;
            void Edge(float v, Vector3 inner, Vector3 outer)
            {
                cut.Row(tile,6,v,t => Vector3.Lerp(inner,outer,side > 0 ? t : 1-t)
                    + Vector3.forward*(.007f*Mathf.Sin(t*Mathf.PI)), _ => chest);
            }
            if (Lead)
            {
                cut.Cord(Felt,chest,Vector3.forward,new[] { Point(.09f,.032f,-.076f),
                    Point(.124f,-.042f,-.102f),Point(.119f,-.115f,-.107f),
                    Point(.091f,-.225f,-.117f) },new[] {.002f,.003f,.0025f,.001f});
                return;
            }
            Edge(0, Point(.004f,-.212f,.139f),Point(.012f,-.212f,.139f));
            Edge(.44f,Point(.032f,-.103f,.134f),Point(.107f,-.067f,.113f));
            Edge(.62f,Point(.046f,-.051f,.134f),Point(.134f,-.019f,.095f));
            Edge(.71f,Point(.050f,-.041f,.132f),Point(.091f,-.019f,.116f));
            Edge(.81f,Point(.055f,-.031f,.123f),Point(.124f,.004f,.095f));
            Edge(1,Point(.065f,.041f,.085f),Point(.096f,.036f,.077f));
        }

        void BackBelt()
        {
            var bind = Mix(hips,spine,.14f);
            Vector3 AtBelt(float t,float f)
            {
                float a = (t-.5f)*1.93f;
                return Vector3.Lerp(seat,shoulder,.14f)+new Vector3(
                    -.175f*Mathf.Sin(a),.039f*f-.017f*Mathf.Cos(a),-.143f*Mathf.Cos(a));
            }
            cut.Row(Facing,18,0,t => AtBelt(t,0),_ => bind);
            cut.Row(Facing,18,1,t => AtBelt(t,1),_ => bind);
            foreach (float t in new[] {.12f,.88f})
                cut.Button(Band,AtBelt(t,.5f)-Vector3.forward*.003f,bind,.010f);
        }

        void WorkApron()
        {
            // Follow the jacket courses so the bib bends with the torso during the handoff.
            void Bib(float v, float h, float width, float depth, float weight)
            {
                var p = Vector3.Lerp(seat,shoulder,h);
                cut.Row(Apron,24,v,t => {
                    float x = 2*t-1;
                    float pleat = .003f*Mathf.Cos(18*x+v*3);
                    return p + new Vector3(x*width, .009f*x*x, depth-.028f*x*x+pleat);
                }, _ => Mix(hips,spine,weight));
            }
            Bib(0,.16f,.141f,.147f,.14f);
            Bib(.23f,.30f,.135f,.142f,.29f);
            Bib(.61f,.58f,.111f,.154f,.69f);
            Bib(.93f,.81f,.091f,.158f,1);
            Bib(.97f,.82f,.092f,.160f,1);
            Bib(1,.83f,.091f,.153f,1);
            var bind = Pin(spine);
            foreach (int side in new[]{-1,1})
            {
                var p = Vector3.Lerp(seat,shoulder,.80f)+new Vector3(.075f*side,.004f,.142f);
                var q = shoulder+new Vector3(.121f*side,.032f,.076f);
                var strap = Vector3.right*.014f;
                var m = Vector3.Lerp(p,q,.58f)+Vector3.forward*.032f;
                cut.Flap(Hide,bind,bind,p-strap,p+strap,m-strap,m+strap);
                cut.Flap(Hide,bind,bind,m-strap,m+strap,q-strap,q+strap);
                cut.Button(Brass,p+Vector3.forward*.004f,bind,.007f);
            }
        }

        void Shawl()
        {
            for (int j = 0; j < 6; j++)
            {
                float f = j*.2f;
                cut.Row(Plaid,32,f,t => {
                    float a = (2*t-1)*Mathf.PI;
                    float turn = .009f*Mathf.Cos(9*a+3*f)*(1-f);
                    return Vector3.Lerp(shoulder,throat,f)+new Vector3(
                        Mathf.Lerp(.286f,.104f,f)*Mathf.Sin(a),-(1-f)*(.19f+.066f*Mathf.Cos(a*2)),
                        (Mathf.Lerp(.175f,.105f,f)+turn)*Mathf.Cos(a));
                }, _ => Pin(spine));
            }
        }

        // The original jacket stops below the nape. Bridge the cropped portrait
        // with a turned neckcloth that follows the head at the upper fold.
        void Neckcloth(BoneWeight collar)
        {
            int wool = Lead ? Collar : Shop ? Wine : Facing;
            var crown = Pin(head);
            var fold = Mix(neck, head, .62f);
            void Ring(float y, float back, float w, float d, float tilt, float v, BoneWeight weight)
            {
                cut.Row(wool, 26, v, t => {
                    float angle = (2*t-1)*Mathf.PI;
                    float front = Mathf.Cos(angle);
                    return throat + new Vector3(w*Mathf.Sin(angle), y-tilt*front, d*front-back);
                }, _ => weight);
            }
            if (Lead)
            {
                // A thin linen edge under the jaw, with a higher back to keep
                // the nape covered when the head turns independently of the coat.
                Ring(-.011f, .008f, .075f, .074f, 0, 0, collar);
                Ring(.024f, .011f, .074f, .077f, .006f, .36f, collar);
                Ring(.043f, .012f, .070f, .075f, .012f, .72f, fold);
                Ring(.049f, .012f, .068f, .074f, .014f, .87f, crown);
                Ring(.051f, .012f, .066f, .072f, .014f, .94f, crown);
                Ring(.052f, .012f, .031f, .035f, .014f, 1, crown);
                return;
            }
            Ring(-.011f, .008f, .086f, .080f, 0, 0, collar);
            Ring(.029f, .014f, .085f, .087f, .005f, .3f, collar);
            Ring(.043f, .022f, .081f, .085f, .008f, .48f, fold);
            Ring(.048f, .023f, .078f, .081f, .009f, .58f, fold);
            Ring(.055f, .023f, .080f, .083f, .012f, .7f, crown);
            Ring(.063f, .023f, .074f, .076f, .014f, .86f, crown);
            Ring(.066f, .021f, .036f, .037f, .012f, 1, crown);
        }

        void Hat()
        {
            var centre = At(head) + new Vector3(0, .073f, -.01f);
            var pin = Pin(head);
            bool cap = Shop || role == BellOutfit.Courier;
            float brim = cap ? .113f : Officer ? .131f : role == BellOutfit.Customer ? .167f : .142f;
            float height = Officer ? .179f : cap ? .081f : role == BellOutfit.Clerk ? .164f : .119f;
            int n = role == BellOutfit.Detective ? 36 : 24;
            int felt = Officer || cap ? coat : Felt;
            void Ring(int tile, float y, float w, float d, float v, float bend = 0) =>
                cut.Oval(tile, centre + Vector3.up*y, pin, n, v, w, d, bend);
            Ring(felt,-.006f,.084f,.098f,0);
            Ring(felt,-.011f,brim*.95f,.155f,.08f,.016f);
            Ring(felt,-.008f,brim,.164f,.11f,.021f);
            Ring(felt,.003f,brim,.164f,.19f,.021f);
            Ring(felt,.005f,.105f,.124f,.27f);
            Ring(felt,height*.54f,cap ? .119f : .102f,.12f,.56f);
            Ring(felt,height*.80f,.089f,.106f,.75f);
            Ring(felt,height*.95f,.061f,.074f,.9f);
            Ring(felt,height,.002f,.002f,1);
            Ring(Band,.007f,.109f,.127f,0);
            Ring(Band,.031f,.107f,.126f,1);
            Ring(Band,-.006f,brim+.001f,.165f,0,.021f);
            Ring(Band,-.002f,brim+.002f,.166f,.5f,.021f);
            Ring(Band,.002f,brim+.001f,.165f,1,.021f);
            if (Lead)
            {
                Ring(Facing,.009f,.110f,.128f,0);
                Ring(Facing,.011f,.110f,.128f,1);
                Ring(Facing,.027f,.109f,.127f,0);
                Ring(Facing,.029f,.109f,.127f,1);
                var knot = centre + new Vector3(.108f,.019f,.003f);
                for (int s = -1; s <= 1; s += 2)
                {
                    var end = knot + new Vector3(-.004f,0,s*.043f);
                    cut.Flap(Band,pin,pin,knot-Vector3.up*.006f,end-Vector3.up*.014f,
                        knot+Vector3.up*.006f,end+Vector3.up*.014f);
                }
                cut.Button(Band,knot,pin,.009f);
            }
            if (Officer) cut.Button(Brass, centre + new Vector3(0,.066f,.12f), pin, .024f);
        }
    }
}
