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
        bool Shop => role == BellOutfit.Bookseller;

        internal BellTailorPattern(Transform actor, Transform[] rig, BellOutfit outfit)
        {
            root = actor;
            bones = rig;
            role = outfit;
            coat = (int)role;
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

        internal Mesh Cut()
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
            return cut.Finish(bones, root, role + " tailored suit");
        }

        void Panel(int side, int thigh)
        {
            int steps = role == BellOutfit.Detective ? 24 : 14;
            float length = role switch {
                BellOutfit.Courier => .21f, BellOutfit.Clerk => .32f,
                BellOutfit.Constable => .28f, _ => .445f
            };
            void Course(Vector3 centre, float width, float deep, float v, float swing, float chest)
            {
                // Two independently weighted halves meet above the centre vent.
                cut.Row(coat, steps, v, t => {
                    float a = Mathf.PI * (side < 0 ? t-1 : t);
                    float fold = Mathf.Sin(9*a + .7f) * .009f * swing + .003f*Mathf.Sin(12*a);
                    float split = side * swing * .013f;
                    return centre + new Vector3(Mathf.Sin(a)*(width + fold) + split,
                        -Mathf.Cos(a)*swing*.011f, Mathf.Cos(a)*(deep + fold));
                }, _ => swing > 0 ? Mix(hips, thigh, swing) : Mix(hips, spine, chest));
            }
            Course(seat - Vector3.up * length, .239f, .19f, 0, .88f, 0);
            Course(seat - Vector3.up * (length-.014f), .237f, .189f, .022f, .86f, 0);
            Course(seat - Vector3.up * (length*.61f), .216f, .173f, .18f, .63f, 0);
            Course(seat - Vector3.up * .095f, .195f, .148f, .33f, .22f, 0);
            Course(seat, .184f, .137f, .43f, 0, 0);
            Course(Vector3.Lerp(seat, shoulder, .26f), .157f, .129f, .53f, 0, .24f);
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
            cut.Oval(coat, c + Vector3.down*.018f, Pin(fore), n, 0, .052f, .057f);
            cut.Oval(coat, Vector3.Lerp(c,b,.14f), Pin(fore), n, .1f, .055f, .06f);
            cut.Oval(coat, Vector3.Lerp(c,b,.69f), Pin(fore), n, .32f, .062f, .068f);
            cut.Oval(coat, Vector3.Lerp(c,b,.86f), Mix(fore,arm,.13f), n, .42f, .059f, .066f);
            cut.Oval(coat, b, Mix(fore,arm,.48f), n, .48f, .069f, .074f);
            cut.Oval(coat, Vector3.Lerp(b,a,.18f), Pin(arm), n, .57f, .066f, .072f);
            cut.Oval(coat, Vector3.Lerp(b,a,.72f), Pin(arm), n, .77f, .078f, .086f);
            cut.Oval(coat, a, Mix(arm,spine,.23f), n, .89f, .077f, .085f);
            cut.Oval(coat, a + Vector3.up*.04f, Mix(arm,spine,.5f), n, .96f, .052f, .063f);
            cut.Oval(coat, a + Vector3.up*.053f, Mix(arm,spine,.62f), n, 1, .002f, .002f);
            cut.Oval(Collar, c - Vector3.up*.03f, Pin(fore), n, 0, .044f, .047f);
            cut.Oval(Collar, c, Pin(fore), n, 1, .046f, .05f);
            cut.Oval(Felt, c, Pin(fore), n, 0, .055f, .061f);
            cut.Oval(Felt, c + Vector3.up*.014f, Pin(fore), n, 1, .055f, .061f);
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
            cut.Oval(Trouser, Vector3.Lerp(k,h,.23f), Pin(thigh), n, .67f, .08f, .089f);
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
            cut.Oval(Felt, throat - Vector3.up*.041f, collar, 26, 0, .132f, .109f);
            cut.Oval(Felt, throat + Vector3.up*.018f, collar, 26, .6f, .102f, .091f);
            cut.Oval(Felt, throat + Vector3.up*.022f, collar, 26, 1, .071f, .073f);
            Neckcloth(collar);
            foreach (int s in new[] { -1, 1 })
            {
                var point = shoulder + new Vector3(.025f*s, -.193f, .149f);
                cut.Flap(Officer ? coat : Facing, chest, chest, point,
                    point + Vector3.right*(.014f*s), throat + new Vector3(.049f*s,-.027f,.094f),
                    shoulder + new Vector3(.138f*s,-.007f,.103f));
                var waist = seat + new Vector3(.093f*s, .006f, -.124f);
                cut.Flap(Felt, Pin(hips), Pin(hips), waist + new Vector3(-.042f,0,-.023f*s),
                    waist + new Vector3(.042f,0,.023f*s), waist + new Vector3(-.042f,.037f,-.023f*s),
                    waist + new Vector3(.042f,.037f,.023f*s));
            }
            for (int i = 0; i < 5; i++)
            {
                float f = .16f + i*.174f;
                cut.Button(Officer ? Brass : Band, Vector3.Lerp(seat,shoulder,f) + Vector3.forward*.137f,
                    Mix(hips,spine,f), .011f);
            }
            if (Officer || Shop)
            {
                int belt = Shop ? Apron : Boot;
                cut.Oval(belt, seat + Vector3.up*.052f, Pin(hips), 26, 0, .182f, .142f);
                cut.Oval(belt, seat + Vector3.up*.10f, Pin(hips), 26, 1, .173f, .14f);
                if (Shop)
                {
                    cut.Flap(Apron, Pin(hips), Pin(hips), seat + new Vector3(-.166f,-.39f,.204f),
                        seat + new Vector3(.166f,-.39f,.204f), seat + new Vector3(-.117f,.067f,.142f),
                        seat + new Vector3(.117f,.067f,.142f));
                }
            }
        }

        // The original jacket stops below the nape. Bridge the cropped portrait
        // with a turned neckcloth that follows the head at the upper fold.
        void Neckcloth(BoneWeight collar)
        {
            int wool = Shop ? Wine : Facing;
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
            float brim = cap ? .113f : Officer ? .137f : .149f;
            float height = Officer ? .189f : cap ? .085f : .128f;
            int n = role == BellOutfit.Detective ? 36 : 24;
            int felt = Officer || cap ? coat : Felt;
            void Ring(int tile, float y, float w, float d, float v, float bend = 0) =>
                cut.Oval(tile, centre + Vector3.up*y, pin, n, v, w, d, bend);
            Ring(felt,-.006f,.084f,.098f,0);
            Ring(felt,-.008f,brim,.164f,.11f,.021f);
            Ring(felt,.003f,brim,.164f,.19f,.021f);
            Ring(felt,.005f,.105f,.124f,.27f);
            Ring(felt,height*.54f,cap ? .119f : .102f,.12f,.56f);
            Ring(felt,height*.80f,.089f,.106f,.75f);
            Ring(felt,height*.95f,.061f,.074f,.9f);
            Ring(felt,height,.002f,.002f,1);
            Ring(Band,.007f,.109f,.127f,0);
            Ring(Band,.031f,.107f,.126f,1);
            if (Officer) cut.Button(Brass, centre + new Vector3(0,.066f,.12f), pin, .024f);
        }
    }
}
