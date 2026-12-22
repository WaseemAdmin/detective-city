using UnityEngine;

namespace DetectiveCity
{
    // Fitted to the first idle frame, muzzle toward -Z.
    internal sealed partial class BellCarriageHarness
    {
        readonly BellCarriageFinish f;
        readonly Transform[] reins = new Transform[2];
        readonly Transform[] rings = new Transform[2];
        readonly Transform[] guides = new Transform[2];
        readonly Transform[] hames = new Transform[2], lines = new Transform[2];
        readonly Transform[] traces = new Transform[4];

        public BellCarriageHarness(BellStreet street, BellCarriageFinish finish, Transform frame,
            Transform head, Transform chest, Transform back, bool freight = false)
        {
            f = finish;
            var bridle = new BellCarriageMesh();
            var collar = new BellCarriageMesh();
            var saddle = new BellCarriageMesh();
            var shafts = new BellCarriageMesh();
            for (int i = 0; i < 2; i++)
            {
                int s = i == 0 ? -1 : 1;
                Vector3 bit = freight ? new(.115f * s, 1.709f, -1.115f) : new(.08f * s, 1.665f, -1.008f);
                Vector3 guide = freight ? new(.423f * s, 1.55f, .08f) : new(.305f * s, 1.44f, -.115f);
                if (freight)
                {
                    DraftBridle(bridle, s, bit);
                    DraftCollar(collar, s);
                    DraftSaddle(saddle, s, guide);
                    DraftShaft(shafts, s);
                    hames[i] = Anchor(frame, chest, new(.39f * s, 1.264f, -.55f), "Trace hook");
                    var line = new BellCarriageMesh();
                    line.Cord(f.Leather, .01f, Vector3.zero, new(.072f * s, -.069f, .4f), Vector3.forward);
                    lines[i] = line.Finish(street, frame, "Rein to box");
                    for (int j = 0; j < 2; j++)
                    {
                        var trace = new BellCarriageMesh();
                        trace.Beam(f.Leather, Vector3.zero, Vector3.forward, .024f, .048f);
                        traces[2 * i + j] = trace.Finish(street, frame, "Draw leather");
                    }
                }
                else
                {
                    Bridle(bridle, s, bit);
                    Collar(collar, s);
                    Saddle(saddle, s, guide);
                    Shaft(shafts, s, guide);
                }
                rings[i] = Anchor(frame, head, bit, "Bit ring");
                guides[i] = Anchor(frame, back, guide, "Rein guide");
                var rein = new BellCarriageMesh();
                rein.Cord(f.Leather, .009f, Vector3.zero, new(.045f * s, -.06f, .3f),
                    new(.06f * s, -.085f, .58f), Vector3.forward);
                reins[i] = rein.Finish(street, frame, "Driving rein");
            }
            bridle.Finish(street, frame, "Headstall and bit").SetParent(head, true);
            collar.Finish(street, frame, "Padded collar and hames").SetParent(chest, true);
            saddle.Finish(street, frame, "Saddle, girth and breeching").SetParent(back, true);
            shafts.Finish(street, frame, "Shafts and swingletree");
        }

        static Transform Anchor(Transform frame, Transform bone, Vector3 p, string name)
        {
            var t = new GameObject(name).transform;
            t.SetParent(frame, false);
            t.localPosition = p;
            t.SetParent(bone, true);
            return t;
        }

        public void Sample(float load = 0)
        {
            for (int i = 0; i < reins.Length; i++)
            {
                Span(reins[i], rings[i].position, guides[i].position);
                if (!hames[i]) continue;
                Transform frame = reins[i].parent;
                int s = i == 0 ? -1 : 1;
                Span(lines[i], guides[i].position, frame.TransformPoint(new Vector3(.312f * s, 1.231f, 2.051f)));
                Vector3 hook = hames[i].position;
                Vector3 end = frame.TransformPoint(new Vector3(.481f * s, .71f, 1.897f));
                Vector3 middle = Vector3.Lerp(hook, end, .37f) + frame.right * (.043f * s)
                    - frame.up * (.078f * (1 - load));
                Span(traces[2 * i], hook, middle);
                Span(traces[2 * i + 1], middle, end);
            }
        }

        static void Span(Transform part, Vector3 a, Vector3 b)
        {
            Vector3 span = b - a;
            part.SetPositionAndRotation(a, Quaternion.LookRotation(span, Vector3.up));
            part.localScale = new(1, 1, span.magnitude / part.parent.lossyScale.z);
        }

        void Bridle(BellCarriageMesh m, float s, Vector3 bit)
        {
            var buckle = new Vector3(.132f * s, 1.911f, -.79f);
            m.Cord(f.Leather, .013f, bit, new(.112f * s, 1.725f, -.947f),
                new(.128f * s, 1.79f, -.889f), buckle, new(.113f * s, 1.963f, -.735f),
                new(.083f * s, 2.009f, -.7f), new(0, 2.039f, -.682f));
            m.Cord(f.Leather, .014f, bit, new(.088f * s, 1.687f, -1.058f),
                new(.078f * s, 1.706f, -1.106f), new(.045f * s, 1.717f, -1.132f),
                new(0, 1.72f, -1.139f));
            m.Cord(f.Leather, .012f, buckle, new(.116f * s, 1.918f, -.84f),
                new(.089f * s, 1.925f, -.88f), new(.047f * s, 1.932f, -.905f),
                new(0, 1.934f, -.918f));
            m.Cord(f.Leather, .01f, bit, new(.066f * s, 1.627f, -.986f), new(0, 1.616f, -.981f));
            Ring(m, bit, .033f);
            m.Rod(f.Brass, buckle, buckle + Vector3.right * (.016f * s), .022f, 12);
        }

        void Collar(BellCarriageMesh m, float s)
        {
            m.Cord(f.Leather, .052f, new(-.015f * s, .98f, -.755f), new(.115f * s, .99f, -.75f),
                new(.194f * s, 1.025f, -.718f), new(.275f * s, 1.14f, -.642f),
                new(.257f * s, 1.255f, -.58f), new(.235f * s, 1.345f, -.518f),
                new(.204f * s, 1.53f, -.38f), new(.154f * s, 1.631f, -.299f), new(0, 1.658f, -.25f));
            var knob = new Vector3(.207f * s, 1.608f, -.375f);
            m.Cord(f.Iron, .022f, new(.168f * s, 1.01f, -.76f), new(.293f * s, 1.135f, -.682f),
                new(.275f * s, 1.35f, -.551f), knob);
            m.Rod(f.Brass, knob, knob + new Vector3(0, .047f, .012f), .031f, 12);
            Ring(m, new(.313f * s, 1.133f, -.65f), .041f);
        }

        void Saddle(BellCarriageMesh m, float s, Vector3 guide)
        {
            m.Cord(f.Leather, .036f, new(0, 1.514f, -.115f), new(.18f * s, 1.456f, -.115f),
                new(.281f * s, 1.28f, -.115f), new(.276f * s, 1.012f, -.115f),
                new(.19f * s, .89f, -.115f), new(0, .827f, -.115f));
            m.Rod(f.Brass, new(.22f * s, 1.395f, -.115f), guide, .014f);
            Ring(m, guide, .025f);
            m.Cord(f.Leather, .024f, new(.28f * s, 1.185f, -.115f), new(.293f * s, 1.151f, .25f),
                new(.329f * s, 1.11f, .544f), new(.319f * s, 1.11f, .668f),
                new(.268f * s, 1.12f, .76f), new(.162f * s, 1.144f, .82f), new(0, 1.17f, .845f));
            m.Cord(f.Leather, .019f, new(0, 1.502f, .52f), new(.11f * s, 1.476f, .528f),
                new(.194f * s, 1.422f, .531f), new(.254f * s, 1.351f, .535f),
                new(.298f * s, 1.224f, .54f), new(.329f * s, 1.11f, .544f));
            Ring(m, new(.344f * s, 1.11f, .544f), .027f);
        }

        void Shaft(BellCarriageMesh m, float s, Vector3 guide)
        {
            // The hitch shares the 1.04 scale of the horse. Ends meet the cart crossbeam.
            Vector3 tip = new(.435f * s, 1.028f, -.48f);
            Vector3 end = new(.545f * s, .8f, 1.87f);
            m.Beam(f.Oak, tip, end, .057f, .053f);
            m.Rod(f.Brass, tip, Vector3.Lerp(tip, end, .046f), .04f);
            m.Rod(f.Iron, end, Vector3.Lerp(tip, end, .89f), .041f);
            m.Cord(f.Leather, .021f, new(.28f * s, 1.24f, -.115f), new(.475f * s, 1.034f, -.115f),
                new(.475f * s, .95f, -.115f), new(.408f * s, .95f, -.115f), new(.28f * s, 1.05f, -.115f));
            m.Cord(f.Leather, .018f, new(.319f * s, 1.132f, -.653f),
                new(.378f * s, .928f, .308f), new(.446f * s, .683f, 1.824f));
            m.Rod(f.Iron, new(0, .683f, 1.824f), new(.49f * s, .683f, 1.824f), .032f);
            m.Cord(f.Leather, .009f, guide, new(.345f * s, 1.254f, .65f),
                new(.335f * s, 1.18f, 1.92f), new(.296f * s, 1.185f, 2.07f));
        }

        void Ring(BellCarriageMesh m, Vector3 p, float r)
        {
            m.Turn(f.Brass, p, Vector3.right, 16, new(r - .008f, -.005f), new(r, -.005f),
                new(r, .005f), new(r - .008f, .005f), new(r - .008f, -.005f));
        }
    }
}
