using UnityEngine;

namespace DetectiveCity
{
    // The Clydesdale has a broader barrel and lower shaft loops than the Arabian.
    internal sealed partial class BellCarriageHarness
    {
        void DraftBridle(BellCarriageMesh m, float s, Vector3 bit)
        {
            var buckle = new Vector3(.158f * s, 2.027f, -.922f);
            m.Cord(f.Leather, .016f, bit, new(.151f * s, 1.799f, -1.025f),
                new(.164f * s, 1.905f, -.968f), buckle, new(.148f * s, 2.129f, -.858f),
                new(.108f * s, 2.21f, -.821f), new(0, 2.226f, -.815f));
            m.Cord(f.Leather, .016f, bit, new(.111f * s, 1.775f, -1.186f),
                new(.098f * s, 1.805f, -1.239f), new(.058f * s, 1.832f, -1.268f),
                new(0, 1.84f, -1.286f));
            m.Cord(f.Leather, .015f, new(.15f * s, 2.107f, -.872f), new(.151f * s, 2.136f, -.942f),
                new(.117f * s, 2.15f, -.997f), new(.066f * s, 2.158f, -1.028f), new(0, 2.16f, -1.043f));
            m.Cord(f.Leather, .012f, bit, new(.078f * s, 1.649f, -1.121f), new(0, 1.612f, -1.124f));
            Ring(m, bit, .04f);
            m.Rod(f.Brass, buckle, buckle + Vector3.right * (.024f * s), .025f, 12);
        }

        void DraftCollar(BellCarriageMesh m, float s)
        {
            m.Cord(f.Leather, .066f, new(-.012f * s, 1.028f, -.621f),
                new(.164f * s, 1.066f, -.6f), new(.278f * s, 1.153f, -.556f),
                new(.342f * s, 1.292f, -.514f), new(.332f * s, 1.445f, -.45f),
                new(.303f * s, 1.61f, -.345f), new(.228f * s, 1.74f, -.265f),
                new(.116f * s, 1.813f, -.19f), new(0, 1.827f, -.147f));
            Vector3 knob = new(.26f * s, 1.749f, -.305f);
            m.Cord(f.Iron, .026f, new(.126f * s, 1.035f, -.658f), new(.292f * s, 1.159f, -.606f),
                new(.376f * s, 1.3f, -.555f), new(.36f * s, 1.475f, -.48f), knob);
            m.Rod(f.Brass, knob, knob + new Vector3(0, .056f, .025f), .036f, 12);
            Ring(m, new(.382f * s, 1.265f, -.55f), .048f);
        }

        void DraftSaddle(BellCarriageMesh m, float s, Vector3 guide)
        {
            m.Cord(f.Leather, .039f, new(0, 1.676f, .08f), new(.18f * s, 1.627f, .08f),
                new(.297f * s, 1.532f, .08f), new(.39f * s, 1.38f, .08f),
                new(.412f * s, 1.21f, .08f), new(.344f * s, 1.026f, .08f),
                new(.214f * s, .914f, .08f), new(0, .866f, .08f));
            m.Rod(f.Brass, new(.331f * s, 1.476f, .08f), guide, .016f);
            Ring(m, guide, .03f);
            m.Cord(f.Leather, .028f, new(.408f * s, 1.241f, .08f), new(.425f * s, 1.211f, .3f),
                new(.387f * s, 1.181f, .66f), new(.396f * s, 1.175f, .86f),
                new(.344f * s, 1.178f, 1.01f), new(.222f * s, 1.194f, 1.12f), new(0, 1.203f, 1.159f));
            m.Cord(f.Leather, .021f, new(0, 1.697f, .807f), new(.19f * s, 1.664f, .81f),
                new(.287f * s, 1.597f, .82f), new(.35f * s, 1.469f, .836f),
                new(.369f * s, 1.312f, .844f), new(.396f * s, 1.175f, .86f));
            Ring(m, new(.414f * s, 1.175f, .86f), .029f);
        }

        void DraftShaft(BellCarriageMesh m, float s, Vector3 guide)
        {
            Vector3 tip = new(.494f * s, 1.108f, -.381f);
            Vector3 end = new(.561f * s, .795f, 1.941f);
            m.Beam(f.Oak, tip, end, .067f, .058f);
            m.Rod(f.Brass, tip, Vector3.Lerp(tip, end, .045f), .045f);
            m.Rod(f.Iron, end, Vector3.Lerp(tip, end, .89f), .047f);
            m.Cord(f.Leather, .024f, new(.402f * s, 1.294f, .08f), new(.553f * s, 1.09f, .08f),
                new(.553f * s, .993f, .08f), new(.46f * s, .993f, .08f), new(.381f * s, 1.11f, .08f));
            m.Cord(f.Leather, .021f, new(.39f * s, 1.264f, -.55f),
                new(.459f * s, .985f, .34f), new(.481f * s, .71f, 1.897f));
            m.Rod(f.Iron, new(0, .71f, 1.897f), new(.506f * s, .71f, 1.897f), .035f);
            m.Cord(f.Leather, .01f, guide, new(.452f * s, 1.358f, .78f),
                new(.403f * s, 1.237f, 1.751f), new(.312f * s, 1.231f, 2.051f));
        }
    }
}
