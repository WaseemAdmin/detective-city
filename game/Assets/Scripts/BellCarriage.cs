using System;
using UnityEngine;

namespace DetectiveCity
{
    // BellStreet is the single clock for both interactive play and frame-stepped captures.
    public sealed class BellCarriage : MonoBehaviour
    {
        GameObject horse;
        Renderer horseSkin;
        BellCarriageClyde freight;
        BellCarriagePull pull;
        internal BellCarriageCart Cart { get; private set; }
        AnimationClip idle;
        Transform mount;
        BellCarriageHarness harness;
        BellCarriageHooves hooves;
        Transform head, neck, tail;
        Quaternion neckPose, tailPose;
        Vector3 initialHead;
        float elapsed, activity, maxTravel;
        bool reported;

        public static void Build(BellStreet street)
        {
            if (street.TryGetComponent<BellCarriage>(out _)) return;
            if (!street.Horse || !street.HorseCoat)
                throw new InvalidOperationException("Clockmaker Street requires the horse and coat.");

            var team = Child(street.transform, "Castle Market delivery");
            team.localPosition = new(-2.02f, 0, 1.2f);
            var finish = new BellCarriageFinish(street);
            var carriage = street.gameObject.AddComponent<BellCarriage>();
            if (street.Horse.GetComponentInChildren<MeshFilter>(true) && !street.HorseIdle)
            {
                carriage.freight = new BellCarriageClyde(street, team, finish);
                carriage.horseSkin = carriage.freight.Skin;
            }
            else
            {
                team.localPosition = new(-2.32f, 0, 1.2f);
                team.localRotation = Quaternion.Euler(0, 7, 0);
                carriage.Bind(street, team, finish);
            }
            var cart = new BellCarriageCart(finish);
            cart.Build(street, team);
            carriage.Cart = cart;
            if (carriage.freight != null)
            {
                var body = team.gameObject.AddComponent<Rigidbody>();
                body.isKinematic = true;
                body.useGravity = false;
                carriage.pull = new BellCarriagePull(street, team, cart, carriage.freight);
            }

            // The horse and cart share one draw line between the left kerb and the centreline.
            Obstacle(team, new(0, .85f, .28f), new(1.08f, 1.68f, 2.38f));
            Obstacle(team, new(0, 1.72f, -.96f), new(.54f, 1.18f, .84f));
            Obstacle(team, new(0, .82f, 1.59f), new(1.18f, .49f, .75f));
            carriage.Pose(0);
        }

        public static void Sample(BellStreet street, float dt)
        {
            if (street.TryGetComponent<BellCarriage>(out var carriage) && carriage.horseSkin)
                carriage.Pose(dt);
        }

        public static Renderer HorseRenderer(BellStreet street) =>
            street.TryGetComponent<BellCarriage>(out var carriage) ? carriage.horseSkin : null;

        public static bool IsSettled(BellStreet street) =>
            street.TryGetComponent<BellCarriage>(out var carriage) &&
            (carriage.pull == null || carriage.pull.Settled);

        public static bool TryGetHoofContact(BellStreet street, int index, out Vector3 position,
            out Vector3 forward, out float strength)
        {
            position = forward = default;
            strength = 0;
            if ((uint)index >= 4 || !street || !street.TryGetComponent<BellCarriage>(out var carriage)
                || carriage.pull == null) return false;
            carriage.freight.Contact(index, out position, out forward, out strength);
            return true;
        }

        internal static void Obstacle(Transform parent, Vector3 centre, Vector3 size)
        {
            var box = parent.gameObject.AddComponent<BoxCollider>();
            box.center = centre;
            box.size = size;
        }

        static Transform Child(Transform parent, string name)
        {
            var child = new GameObject(name).transform;
            child.SetParent(parent, false);
            return child;
        }

        void Bind(BellStreet street, Transform team, BellCarriageFinish finish)
        {
            if (!street.HorseIdle || street.HorseIdle.length <= 0)
                throw new InvalidOperationException("A rigged horse requires its idle clip.");
            var frame = Child(team, "Horse and hitch");
            frame.localScale = Vector3.one * 1.04f;
            mount = Child(frame, "Hoof alignment");
            horse = Instantiate(street.Horse, mount, false);
            idle = street.HorseIdle;
            // Generic clips need a live Animator in the Windows player, as in StreetGait.
            if (!horse.TryGetComponent<Animator>(out var animator))
                animator = horse.AddComponent<Animator>();
            animator.enabled = true;
            animator.applyRootMotion = false;
            animator.cullingMode = AnimatorCullingMode.AlwaysAnimate;
            var skins = horse.GetComponentsInChildren<SkinnedMeshRenderer>(true);
            if (skins.Length == 0) throw new InvalidOperationException("Horse FBX has no skinned renderer.");
            horseSkin = skins[0];
            foreach (var skin in skins)
            {
                var slots = new Material[skin.sharedMesh.subMeshCount];
                for (int i = 0; i < slots.Length; i++) slots[i] = street.HorseCoat;
                skin.sharedMaterials = slots;
            }

            var bones = horse.GetComponentsInChildren<Transform>(true);
            Transform Bone(string name) => Array.Find(bones, t => t.name == name)
                ?? throw new InvalidOperationException("Horse FBX missing joint " + name);
            idle.SampleAnimation(horse, 0);
            Align(frame, Bone("hips"), Bone("chest"));
            head = Bone("head");
            neck = Bone("neck1");
            tail = Bone("tail2");
            initialHead = frame.InverseTransformPoint(head.position);
            neckPose = neck.localRotation;
            tailPose = tail.localRotation;
            hooves = new BellCarriageHooves(frame, skins, Bone);
            harness = new BellCarriageHarness(street, finish, frame, head, Bone("chest"), Bone("spine_05"));
        }

        void Align(Transform frame, Transform hips, Transform chest)
        {
            // Source frame zero differs from the bind pose. The projected hip-to-chest
            // span is 0.929 m at idle start, independent of the importer's unit scale.
            Vector3 axis = frame.InverseTransformVector(chest.position - hips.position);
            axis.y = 0;
            if (axis.sqrMagnitude < 1e-10f) throw new InvalidOperationException("Invalid horse idle pose.");
            mount.localRotation = Quaternion.LookRotation(Vector3.back) * Quaternion.Inverse(Quaternion.LookRotation(axis));
            mount.localScale = Vector3.one * (.929f / axis.magnitude);
            mount.localPosition = new Vector3(0, 1.149f, -.356f) - frame.InverseTransformPoint(chest.position);
        }

        void Pose(float dt)
        {
            if (freight != null)
            {
                pull.Sample(dt);
                return;
            }
            elapsed = Mathf.Repeat(elapsed + Mathf.Max(0, dt), idle.length);
            activity = Mathf.Repeat(activity + Mathf.Max(0, dt), 7.5f);
            hooves.Restore();
            neck.localRotation = neckPose;
            tail.localRotation = tailPose;
            idle.SampleAnimation(horse, elapsed);
            if (!reported) CheckClipMotion();
            Activity();
            hooves.Plant();
            harness.Sample();
        }

        void CheckClipMotion()
        {
            // Measure the imported animation before any secondary movement is applied.
            Vector3 point = mount.parent.InverseTransformPoint(head.position);
            maxTravel = Mathf.Max(maxTravel, Vector3.Distance(initialHead, point) * mount.parent.lossyScale.y);
            // BellStudy takes its opening stills after twelve 60 Hz steps.
            if (activity < .18f) return;
            reported = true;
            string result = $"BELL horse {idle.name} sampled head travel={maxTravel * 1000:F2} mm over {activity:F3} s";
            if (maxTravel < .0005f) Debug.LogWarning(result + " | check Generic clip binding.");
            else Debug.Log(result);
        }

        void Activity()
        {
            // A short nod and a later fly-flick break up the two-second breathing loop.
            neckPose = neck.localRotation;
            tailPose = tail.localRotation;
            float nod = Mathf.Sin(Mathf.PI * Mathf.Clamp01(activity / 1.95f));
            float flick = Mathf.Clamp01((activity - 3.6f) / 1.4f);
            neck.rotation = Quaternion.AngleAxis(-7f * nod * nod, mount.parent.right) * neck.rotation;
            float swing = 19f * Mathf.Sin(2 * Mathf.PI * flick) * Mathf.Sin(Mathf.PI * flick);
            tail.rotation = Quaternion.AngleAxis(swing, mount.parent.forward) * tail.rotation;
        }
    }
}
