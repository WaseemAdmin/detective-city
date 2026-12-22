using UnityEngine;

namespace DetectiveCity
{
    internal sealed class BellCarriageLeg
    {
        public const int Start = 8, Count = 5;
        readonly int index;
        readonly bool hind;
        readonly Transform frame, shoulder, upper, cannon, pastern;
        readonly Vector3 hip, elbow, bend, ankle, coronet, sole;
        Vector3 lastPlant;
        bool planted;
        public bool Planted => planted;
        public Transform Foot { get; }
        public Vector3 Contact => Foot.TransformPoint(sole - coronet);
        public float Drift { get; private set; }
        public float Lift { get; private set; }
        public int Landings { get; private set; }

        public BellCarriageLeg(int i, Transform parent, Transform[] bones)
        {
            index = i;
            frame = parent;
            hind = i % 2 == 0;
            float x = i < 2 ? .218f : -.218f;
            hip = hind ? new(x, 1.39f, .88f) : new(x, 1.295f, -.38f);
            elbow = hind ? new(x, .98f, .656f) : new(x, .955f, -.095f);
            bend = hind ? new(x, .57f, 1.012f) : new(x, .59f, -.259f);
            ankle = hind ? new(x, .226f, 1.003f) : new(x, .226f, -.247f);
            sole = hind ? new(x, 0, .886f) : new(x, 0, -.363f);
            coronet = sole + new Vector3(0, .093f, .035f);
            int slot = Start + i * Count;
            shoulder = bones[slot] = Bone(hind ? "Thigh" : "Shoulder", hip);
            upper = bones[slot + 1] = Bone(hind ? "Stifle" : "Elbow", elbow);
            cannon = bones[slot + 2] = Bone(hind ? "Hock" : "Carpus", bend);
            pastern = bones[slot + 3] = Bone("Fetlock", ankle);
            Foot = bones[slot + 4] = Bone("Hoof", coronet);
        }

        Transform Bone(string name, Vector3 p)
        {
            var bone = new GameObject($"{name} {index}").transform;
            bone.SetParent(frame, false);
            bone.localPosition = p;
            return bone;
        }

        public void Pose(float t, float distance, Vector3 shift, float support)
        {
            Vector3 offset = BellCarriagePull.FootOffset(index, t, distance, out float pitch);
            Foot.localRotation = Quaternion.AngleAxis(pitch, Vector3.right);
            Foot.localPosition = sole + offset + Foot.localRotation * (coronet - sole);
            // A loaded fetlock sinks over a stationary hoof. It unfolds as the foot clears the road.
            float swing = Mathf.Clamp01(offset.y / (hind ? .108f : .138f));
            float spring = 7f * support * (1 - swing) + pitch * .64f;
            pastern.localRotation = Quaternion.AngleAxis(spring, Vector3.right);
            pastern.localPosition = Foot.localPosition + pastern.localRotation * (ankle - coronet);

            var root = hip + shift + Vector3.forward * (offset.z * (hind ? .08f : .23f));
            var aim = Quaternion.FromToRotation(hip - ankle, root - pastern.localPosition);
            var fold = Quaternion.AngleAxis((hind ? 19f : -28f) * swing, Vector3.right);
            cannon.localRotation = aim * fold;
            Vector3 knee = pastern.localPosition + cannon.localRotation * (bend - ankle);
            cannon.localPosition = knee;
            SolveUpper(root, knee);
            Measure(offset.y);
        }

        // Intersect the two bone-length spheres in the sagittal plane. The stifle points
        // forwards and the elbow backwards. This preserves the bind lengths through the swing.
        void SolveUpper(Vector3 root, Vector3 knee)
        {
            Vector3 axis = knee - root;
            float reach = axis.magnitude;
            axis /= reach;
            float proximal = (elbow - hip).sqrMagnitude;
            float distal = (bend - elbow).sqrMagnitude;
            float along = (proximal - distal + reach * reach) / (2 * reach);
            float arc = Mathf.Sqrt(Mathf.Max(0, proximal - along * along));
            Vector3 pole = Vector3.Cross(Vector3.right, axis).normalized;
            Vector3 joint = root + along * axis + (hind ? arc : -arc) * pole;
            shoulder.localPosition = root;
            shoulder.localRotation = Quaternion.FromToRotation(elbow - hip, joint - root);
            upper.localPosition = joint;
            upper.localRotation = Quaternion.FromToRotation(bend - elbow, knee - joint);
        }

        void Measure(float lift)
        {
            var point = Contact;
            Lift = Mathf.Max(Lift, frame.InverseTransformPoint(point).y);
            bool down = lift == 0;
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
            if (p.y < .44f) return Lower(first, p.y);
            float upper = Ramp(.47f, .71f, p.y);
            float shoulder = Ramp(.826f, 1.098f, p.y);
            float blend = Ramp(.82f, 1.34f, p.y);
            float joint = Ramp(.08f, .33f, Mathf.Abs(p.z - .2f)) * Ramp(.055f, .165f, Mathf.Abs(p.x));
            float leg = Mathf.Lerp(1, joint, Ramp(.74f, .9f, p.y)) * (1 - blend);
            return new BoneWeight {
                boneIndex0 = first + 2, weight0 = 1 - upper,
                boneIndex1 = first + 1, weight1 = upper * leg * (1 - shoulder),
                boneIndex2 = first, weight2 = shoulder * leg,
                boneIndex3 = 7, weight3 = upper * (1 - leg)
            };
        }

        internal static BoneWeight Lower(int first, float y)
        {
            float toe = 1 - Ramp(.093f, .168f, y);
            float shin = Ramp(.182f, .324f, y);
            return new BoneWeight {
                boneIndex0 = first + 4, weight0 = toe,
                boneIndex1 = first + 3, weight1 = 1 - toe - shin,
                boneIndex2 = first + 2, weight2 = shin
            };
        }

        static float Ramp(float a, float b, float v) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(a, b, v));
    }
}
