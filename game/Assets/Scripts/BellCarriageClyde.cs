using System;
using UnityEngine;

namespace DetectiveCity
{
    // The freight FBX supplies the surface and UVs. Skin a private copy in metres
    // so the imported asset remains usable as an ordinary static mesh elsewhere.
    internal sealed class BellCarriageClyde
    {
        public SkinnedMeshRenderer Skin { get; }
        readonly Transform frame, ribs, neck, poll, tail, nearEar, farEar;
        readonly BellCarriageHarness harness;
        float phase;
        bool reported;

        public BellCarriageClyde(BellStreet street, Transform team, BellCarriageFinish finish)
        {
            var source = street.Horse.GetComponentInChildren<MeshFilter>(true).sharedMesh;
            if (!source || !source.isReadable)
                throw new InvalidOperationException("The BellClyde freight mesh must be readable.");
            var mesh = UnityEngine.Object.Instantiate(source);
            street.Own(mesh);
            mesh.name = "Clydesdale | weighted delivery idle";
            var points = Orient(mesh);
            frame = Joint(team, "Clydesdale", Vector3.zero);
            ribs = Joint(frame, "Barrel", new(0, 1.27f, .18f));
            neck = Joint(frame, "Neck", new(0, 1.71f, -.35f));
            poll = Joint(neck, "Poll", new(0, 2.035f, -.873f));
            tail = Joint(frame, "Dock", new(0, 1.45f, 1.15f));
            nearEar = Joint(poll, "Ear near", new(.095f, 2.18f, -.933f));
            farEar = Joint(poll, "Ear far", new(-.095f, 2.18f, -.933f));
            Transform[] bones = { frame, ribs, neck, poll, tail, nearEar, farEar };
            var bind = new Matrix4x4[bones.Length];
            for (int i = 0; i < bones.Length; i++)
                bind[i] = bones[i].worldToLocalMatrix * frame.localToWorldMatrix;
            mesh.bindposes = bind;
            mesh.boneWeights = Array.ConvertAll(points, Weight);
            Skin = frame.gameObject.AddComponent<SkinnedMeshRenderer>();
            Skin.rootBone = frame;
            Skin.bones = bones;
            Skin.sharedMesh = mesh;
            Skin.sharedMaterial = street.HorseCoat;
            Skin.quality = SkinQuality.Bone4;
            var bounds = mesh.bounds;
            bounds.Expand(new Vector3(.45f, .36f, .3f));
            Skin.localBounds = bounds;
            harness = new BellCarriageHarness(street, finish, frame, poll, frame, frame, true);
            new BellCarriageEyes().Fit(street, frame, poll);
        }

        Transform Joint(Transform parent, string name, Vector3 pivot)
        {
            var joint = new GameObject(name).transform;
            joint.SetParent(parent, false);
            if (frame) joint.position = frame.TransformPoint(pivot);
            return joint;
        }

        static Vector3[] Orient(Mesh mesh)
        {
            // Source Y is vertical. Its ears identify the front even if FBX import
            // flips the forward axis. Keep the original tangent handedness.
            var bounds = mesh.bounds;
            var origin = bounds.center;
            origin.y = bounds.min.y;
            var points = mesh.vertices;
            float scale = 2.337f / bounds.size.y;
            float ears = 0;
            foreach (var p in points)
                if ((p.y - origin.y) * scale > 2.24f) ears += p.z - origin.z;
            Quaternion facing = ears > 0 ? Quaternion.Euler(0, 180, 0) : Quaternion.identity;
            for (int i = 0; i < points.Length; i++)
                points[i] = facing * (points[i] - origin) * scale;
            mesh.vertices = points;
            var normals = mesh.normals;
            for (int i = 0; i < normals.Length; i++) normals[i] = facing * normals[i];
            mesh.normals = normals;
            var tangents = mesh.tangents;
            for (int i = 0; i < tangents.Length; i++)
            {
                Vector3 t = facing * (Vector3)tangents[i];
                tangents[i] = new(t.x, t.y, t.z, tangents[i].w);
            }
            mesh.tangents = tangents;
            mesh.RecalculateBounds();
            return points;
        }

        static float Ramp(float a, float b, float v) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(a, b, v));

        static BoneWeight Weight(Vector3 p)
        {
            float forward = -p.z;
            float lift = Ramp(1.42f, 1.82f, p.y);
            float bend = lift * Ramp(.3f, .76f, forward);
            float skull = Ramp(.734f, .903f, forward) * Ramp(1.45f, 1.63f, p.y);
            float ear = Ramp(2.18f, 2.30f, p.y);
            float dock = Ramp(1.074f, 1.192f, p.z) * (1 - Ramp(1.11f, 1.47f, p.y));
            float breath = Ramp(.87f, 1.16f, p.y) * (1 - Ramp(1.43f, 1.69f, p.y))
                * (1 - Ramp(.26f, .57f, Mathf.Abs(p.z - .166f)));
            if (skull > 0 || bend > 0)
            {
                float fixedPart = (1 - bend) * (1 - skull);
                var w = new BoneWeight {
                    boneIndex0 = 3, weight0 = skull * (1 - ear),
                    boneIndex1 = 2, weight1 = bend * (1 - skull),
                    boneIndex2 = p.x > 0 ? 5 : 6, weight2 = skull * ear,
                    boneIndex3 = 0, weight3 = fixedPart
                };
                return Ordered(w);
            }
            float moving = Mathf.Max(dock, breath);
            return Ordered(new BoneWeight { boneIndex0 = dock > breath ? 4 : 1, weight0 = moving,
                boneIndex1 = 0, weight1 = 1 - moving });
        }

        // Unity expects descending influences, including vertices at blend boundaries.
        static BoneWeight Ordered(BoneWeight w)
        {
            var a = (w.weight0, w.boneIndex0);
            var b = (w.weight1, w.boneIndex1);
            var c = (w.weight2, w.boneIndex2);
            var d = (w.weight3, w.boneIndex3);
            if (a.Item1 < b.Item1) (a, b) = (b, a);
            if (c.Item1 < d.Item1) (c, d) = (d, c);
            if (a.Item1 < c.Item1) (a, c) = (c, a);
            if (b.Item1 < d.Item1) (b, d) = (d, b);
            if (b.Item1 < c.Item1) (b, c) = (c, b);
            return new BoneWeight {
                weight0 = a.Item1, boneIndex0 = a.Item2, weight1 = b.Item1, boneIndex1 = b.Item2,
                weight2 = c.Item1, boneIndex2 = c.Item2, weight3 = d.Item1, boneIndex3 = d.Item2
            };
        }

        public void Sample(float dt)
        {
            phase = Mathf.Repeat(phase + Mathf.Max(0, dt), 12f);
            float breath = Mathf.Sin(phase * Mathf.PI * .5f);
            float dip = Pulse(phase, 0, 2.25f) + .62f * Pulse(phase, 6.25f, 9f);
            float turn = Mathf.Sin(phase * Mathf.PI / 3f);
            ribs.localScale = new(1 + .019f * breath, 1 + .009f * breath, 1);
            neck.localRotation = Quaternion.Euler(-6.2f * dip + .7f * breath, -3.1f * turn, 0);
            poll.localRotation = Quaternion.Euler(-5f * dip, -2f * turn, 1.5f * turn);
            nearEar.localRotation = Quaternion.Euler(0, 0, -17f * Pulse(phase, .75f, 1.36f));
            farEar.localRotation = Quaternion.Euler(11f * Pulse(phase, 5f, 5.7f), 0, 0);
            float swish = Pulse(phase, 2.4f, 3.6f) - .7f * Pulse(phase, 3.2f, 4.5f);
            tail.localRotation = Quaternion.Euler(-3f * Mathf.Abs(swish), 0, 11f * swish + 1.4f * turn);
            harness.Sample();
            if (!reported && phase >= .18f)
            {
                reported = true;
                float travel = Vector3.Distance(frame.InverseTransformPoint(poll.position), new Vector3(0, 2.035f, -.873f));
                Debug.Log($"BELL Clydesdale procedural idle | poll travel {travel * 1000:F2} mm over {phase:F3} s");
            }
        }

        static float Pulse(float t, float a, float b)
        {
            float v = Mathf.Sin(Mathf.PI * Mathf.InverseLerp(a, b, t));
            return v * v;
        }
    }
}
