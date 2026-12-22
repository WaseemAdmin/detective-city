using UnityEngine;

namespace DetectiveCity
{
    internal sealed class BellCarriageLeg
    {
        public const int Start = 8, Count = 3;
        readonly int index;
        readonly Transform frame, upper, cannon;
        readonly Vector3 hip, bend, ankle, sole;
        Vector3 lastPlant;
        bool planted;
        public Transform Foot { get; }
        public Vector3 Contact => Foot.TransformPoint(sole - ankle);
        public float Drift { get; private set; }
        public float Lift { get; private set; }
        public int Landings { get; private set; }

        public BellCarriageLeg(int i, Transform parent, Transform[] bones)
        {
            index = i;
            frame = parent;
            bool hind = i % 2 == 0;
            float x = i < 2 ? .218f : -.218f;
            hip = hind ? new(x, 1.32f, .78f) : new(x, 1.28f, -.235f);
            bend = hind ? new(x, .57f, 1.012f) : new(x, .59f, -.259f);
            ankle = hind ? new(x, .226f, 1.003f) : new(x, .226f, -.247f);
            sole = hind ? new(x, 0, .886f) : new(x, 0, -.363f);
            int slot = Start + i * Count;
            upper = bones[slot] = Bone(hind ? "Thigh" : "Forearm", hip);
            cannon = bones[slot + 1] = Bone(hind ? "Hock" : "Carpus", bend);
            Foot = bones[slot + 2] = Bone("Fetlock", ankle);
        }

        Transform Bone(string name, Vector3 p)
        {
            var bone = new GameObject($"{name} {index}").transform;
            bone.SetParent(frame, false);
            bone.localPosition = p;
            return bone;
        }

        public void Pose(float t, float distance, Vector3 shift)
        {
            Vector3 offset = BellCarriagePull.FootOffset(index, t, distance, out float pitch);
            Foot.localRotation = Quaternion.AngleAxis(pitch, Vector3.right);
            Foot.localPosition = sole + offset - Foot.localRotation * (sole - ankle);

            // A flexing carpus leads the forefoot, the hock folds in the opposite direction.
            // Follow the planted foot even at full extension. Skin blends across both joints.
            Vector3 root = hip + shift;
            float flex = Mathf.Sqrt(Mathf.Max(0, offset.y));
            Vector3 knee = bend + Vector3.Lerp(shift, Foot.localPosition - ankle, .64f)
                + Vector3.forward * (flex * (index % 2 == 0 ? .39f : -.49f));
            upper.localPosition = root;
            upper.localRotation = Quaternion.FromToRotation(bend - hip, knee - root);
            cannon.localPosition = knee;
            cannon.localRotation = Quaternion.FromToRotation(ankle - bend, Foot.localPosition - knee);
            Measure(offset.y);
        }

        void Measure(float lift)
        {
            var point = Contact;
            Lift = Mathf.Max(Lift, frame.InverseTransformPoint(point).y);
            bool down = lift < .000001f;
            if (down && planted) Drift = Mathf.Max(Drift, Vector3.Distance(point, lastPlant));
            if (down && !planted)
            {
                if (Lift > .01f) Landings++;
                lastPlant = point;
            }
            planted = down;
        }

        public static BoneWeight Weights(Vector3 p)
        {
            bool hind = p.z > .2f;
            int i = (p.x > 0 ? 0 : 2) + (hind ? 0 : 1);
            int first = Start + i * Count;
            float foot = 1 - Ramp(.18f, .33f, p.y);
            float upper = Ramp(.46f, .72f, p.y);
            float blend = Ramp(.75f, 1.34f, p.y);
            float joint = Ramp(.08f, .33f, Mathf.Abs(p.z - .2f)) * Ramp(.055f, .165f, Mathf.Abs(p.x));
            float leg = Mathf.Lerp(1, joint, Ramp(.74f, .9f, p.y)) * (1 - blend);
            return new BoneWeight {
                boneIndex0 = first + 2, weight0 = foot,
                boneIndex1 = first + 1, weight1 = 1 - foot - upper,
                boneIndex2 = first, weight2 = upper * leg,
                boneIndex3 = 7, weight3 = upper * (1 - leg)
            };
        }

        static float Ramp(float a, float b, float v) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(a, b, v));
    }
}
