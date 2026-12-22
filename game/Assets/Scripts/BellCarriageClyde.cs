using System;
using UnityEngine;

namespace DetectiveCity
{
    // The freight FBX supplies the surface and UVs. Skin a private copy in metres
    // so the imported asset remains usable as an ordinary static mesh elsewhere.
    internal sealed class BellCarriageClyde
    {
        public SkinnedMeshRenderer Skin { get; }
        readonly Transform frame, body, ribs, neck, poll, tail, nearEar, farEar;
        readonly BellCarriageLeg[] legs = new BellCarriageLeg[4];
        readonly BellCarriageHarness harness;
#if UNITY_EDITOR
        readonly BellCarriageContactCheck contacts;
#endif
        float phase;
        bool reported;

        public BellCarriageClyde(BellStreet street, Transform team, BellCarriageFinish finish)
        {
            var source = street.Horse.GetComponentInChildren<MeshFilter>(true).sharedMesh;
            if (!source || !source.isReadable)
                throw new InvalidOperationException("The BellClyde freight mesh must be readable.");
            var mesh = UnityEngine.Object.Instantiate(source);
            street.Own(mesh);
            mesh.name = "Clydesdale | working draft";
            var points = Orient(mesh);
            frame = Joint(team, "Clydesdale", Vector3.zero);
            body = Joint(frame, "Weight transfer", Vector3.zero);
            ribs = Joint(body, "Barrel", new(0, 1.27f, .18f));
            neck = Joint(body, "Neck", new(0, 1.71f, -.35f));
            poll = Joint(neck, "Poll", new(0, 2.035f, -.873f));
            tail = Joint(body, "Dock", new(0, 1.45f, 1.15f));
            nearEar = Joint(poll, "Ear near", new(.095f, 2.18f, -.933f));
            farEar = Joint(poll, "Ear far", new(-.095f, 2.18f, -.933f));
            Transform[] torso = { frame, ribs, neck, poll, tail, nearEar, farEar, body };
            var bones = new Transform[BellCarriageLeg.Start + legs.Length * BellCarriageLeg.Count];
            torso.CopyTo(bones, 0);
            for (int i = 0; i < legs.Length; i++) legs[i] = new BellCarriageLeg(i, frame, bones);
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
            bounds.Expand(new Vector3(.5f, .36f, .94f));
            Skin.localBounds = bounds;
#if UNITY_EDITOR
            if (!Application.isPlaying && Application.isBatchMode)
                contacts = new BellCarriageContactCheck(street, points);
#endif
            harness = new BellCarriageHarness(street, finish, frame, poll, body, body, true);
            new BellCarriageEyes().Fit(street, frame, poll, new BellCarriageMuzzle(points, mesh.triangles));
            new BellCarriageHair().Fit(street, Skin, bones, bind);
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
            var normals = mesh.normals;
            for (int i = 0; i < points.Length; i++)
            {
                var p = points[i];
                float bulge = Muscle(p);
                points[i].x += bulge;
                if (i >= normals.Length) continue;
                var n = facing * normals[i];
                // Preserve the supplier's smooth normals across UV seams.
                if (bulge != 0)
                {
                    var slope = new Vector3(Muscle(p + Vector3.right * .002f) - bulge,
                        Muscle(p + Vector3.up * .002f) - bulge, Muscle(p + Vector3.forward * .002f) - bulge);
                    n = (n - slope * (n.x / (.002f + slope.x))).normalized;
                }
                normals[i] = n;
            }
            mesh.vertices = points;
            mesh.normals = normals;
            var tangents = mesh.tangents;
            for (int i = 0; i < tangents.Length; i++)
            {
                Vector3 t = facing * (Vector3)tangents[i];
                if (i < normals.Length) t = Vector3.ProjectOnPlane(t, normals[i]).normalized;
                tangents[i] = new(t.x, t.y, t.z, tangents[i].w);
            }
            mesh.tangents = tangents;
            mesh.RecalculateBounds();
            return points;
        }

        static float Ramp(float a, float b, float v) => Mathf.SmoothStep(0, 1, Mathf.InverseLerp(a, b, v));

        static float Muscle(Vector3 p)
        {
            if (p.y < .57f || p.y > 1.75f || Mathf.Abs(p.x) < .11f) return 0;
            float Mass(float z, float y, float width, float height, float lean)
            {
                float v = (p.y - y) / height, u = (p.z - z - lean * v) / width;
                float falloff = Mathf.Max(0, 1 - u * u - v * v);
                return falloff * falloff;
            }
            // Separate the sloping scapula from the triceps and the haunch from the gaskin.
            float shoulder = .047f * Mass(-.326f, 1.31f, .196f, .43f, .137f)
                - .011f * Mass(-.185f, 1.29f, .071f, .29f, .091f)
                + .031f * Mass(-.116f, 1.172f, .14f, .30f, .005f)
                + .023f * Mass(-.215f, .86f, .12f, .29f, .032f);
            float quarters = .048f * Mass(.798f, 1.355f, .265f, .39f, .094f)
                + .021f * Mass(1.047f, 1.29f, .129f, .344f, .048f)
                - .01f * Mass(.94f, 1.21f, .049f, .24f, .068f)
                + .029f * Mass(.813f, .98f, .166f, .36f, -.13f);
            return Mathf.Sign(p.x) * Ramp(.11f, .275f, Mathf.Abs(p.x)) * (shoulder + quarters);
        }

        internal static BoneWeight Weight(Vector3 p)
        {
            float forward = -p.z;
            float lift = Ramp(1.42f, 1.82f, p.y);
            float bend = lift * Ramp(.3f, .76f, forward);
            float skull = Ramp(.734f, .903f, forward) * Ramp(1.45f, 1.63f, p.y);
            float ear = Ramp(2.18f, 2.30f, p.y);
            // Below the breeching the tail passes between, and very close to, both hocks.
            bool switchHair = p.z > 1.08f && Mathf.Abs(p.x) < .129f;
            if (p.y < 1.34f && !switchHair) return Ordered(BellCarriageLeg.Weights(p));
            float dock = (switchHair ? 1 : Ramp(1.09f, 1.19f, p.z)) * (1 - Ramp(1.11f, 1.47f, p.y));
            float breath = Ramp(1.34f, 1.42f, p.y) * (1 - Ramp(1.43f, 1.69f, p.y))
                * (1 - Ramp(.26f, .57f, Mathf.Abs(p.z - .166f)));
            if (skull > 0 || bend > 0)
            {
                float fixedPart = (1 - bend) * (1 - skull);
                var w = new BoneWeight {
                    boneIndex0 = 3, weight0 = skull * (1 - ear),
                    boneIndex1 = 2, weight1 = bend * (1 - skull),
                    boneIndex2 = p.x > 0 ? 5 : 6, weight2 = skull * ear,
                    boneIndex3 = 7, weight3 = fixedPart
                };
                return Ordered(w);
            }
            float moving = Mathf.Max(dock, breath);
            return Ordered(new BoneWeight { boneIndex0 = dock > breath ? 4 : 1, weight0 = moving,
                boneIndex1 = 7, weight1 = 1 - moving });
        }

        // Unity expects descending influences, including vertices at blend boundaries.
        internal static BoneWeight Ordered(BoneWeight w)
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

        public string Evidence
        {
            get
            {
                float drift = 0, lift = 0;
                int landings = 0;
                foreach (var leg in legs)
                {
                    drift = Mathf.Max(drift, leg.Drift);
                    lift = Mathf.Max(lift, leg.Lift);
                    landings += leg.Landings;
                }
                string result = $"landings={landings} peak sole lift={lift * 1000:F1} mm max stance drift={drift * 1000:F3} mm";
#if UNITY_EDITOR
                if (contacts != null) result += contacts.Result;
#endif
                return result;
            }
        }

        public void Contact(int index, out Vector3 position, out Vector3 forward, out float strength)
        {
            var local = frame.InverseTransformPoint(legs[index].Contact);
            strength = 1 - Ramp(.005f, .15f, local.y);
            local.y = 0;
            position = frame.TransformPoint(local);
            forward = -frame.forward;
        }

        public void Step(float dt, float t, float distance, float load, float angle)
        {
            float brace = Ramp(-.45f, .08f, t) * (1 - Ramp(.08f, .87f, t));
            float sway = -.028f * Mathf.Sin(angle + .35f) * load;
            float pulse = Mathf.Cos(2 * angle - .3f) * load;
            float brake = Pulse(t, 3.46f, 4.375f);
            body.localPosition = new(sway, .017f * pulse - .013f * load - .012f * brake - .014f * brace,
                -.026f * load + .024f * brake - .03f * brace);
            for (int i = 0; i < legs.Length; i++)
            {
                float stride = angle - i * Mathf.PI * .5f;
                float support = load * (.5f + .5f * Mathf.Cos(stride - 4.32f));
                var shift = body.localPosition;
                shift.y += load * .013f * Mathf.Sin(stride + .32f);
                legs[i].Pose(t, distance, shift, support);
            }
            Idle(dt, Mathf.Clamp01(load + .84f * brace), pulse, brake);
#if UNITY_EDITOR
            contacts?.Sample(Skin, legs);
#endif
        }

        public void Idle(float dt, float load = 0, float pulse = 0, float brake = 0)
        {
            phase = Mathf.Repeat(phase + Mathf.Max(0, dt), 12f);
            float breath = Mathf.Sin(phase * Mathf.PI * .5f);
            float dip = Pulse(phase, 0, 2.25f) + .62f * Pulse(phase, 6.25f, 9f);
            float turn = Mathf.Sin(phase * Mathf.PI / 3f);
            ribs.localScale = new(1 + .019f * breath, 1 + .009f * breath, 1);
            neck.localRotation = Quaternion.Euler(-6.2f * dip + .7f * breath - 5 * load - 3.2f * pulse + 3 * brake,
                -3.1f * turn + body.localPosition.x * 72, 0);
            poll.localRotation = Quaternion.Euler(-5f * dip + 1.7f * pulse - 4 * brake, -2f * turn, 1.5f * turn);
            nearEar.localRotation = Quaternion.Euler(0, 0, -17f * Pulse(phase, .75f, 1.36f));
            farEar.localRotation = Quaternion.Euler(11f * Pulse(phase, 5f, 5.7f), 0, 0);
            float swish = Pulse(phase, 2.4f, 3.6f) - .7f * Pulse(phase, 3.2f, 4.5f);
            tail.localRotation = Quaternion.Euler(-3f * Mathf.Abs(swish) - 10 * load, 0,
                11f * swish * (1 - .8f * load) + 1.4f * turn - body.localPosition.x * 56);
            harness.Sample(load);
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
