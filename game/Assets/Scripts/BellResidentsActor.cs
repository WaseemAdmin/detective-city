using System;
using UnityEngine;

namespace DetectiveCity
{
    // Author gestures in world space over a fresh pose. Idle actors restore
    // only the joints that move, without sampling the full walk clip.
    internal sealed class BellResidentsActor
    {
        readonly Transform root, hips, spine, head, footL, footR, toeL, toeR;
        readonly GameObject actor;
        readonly Transform[] bones;
        readonly Quaternion[] neutral;
        readonly Quaternion restingHead;
        readonly Vector3 pelvis;
        readonly int[] moving;
        readonly AnimationClip walk;
        readonly Arm arm;
        readonly float scale;
        bool walking;
        float phase;

        internal BellResidentsActor(BellStreet street, BellTailor tailor, BellOutfit role,
            float heightScale, bool leftHand = false)
        {
            root = new GameObject(role.ToString()).transform;
            root.SetParent(street.transform, false);
            actor = UnityEngine.Object.Instantiate(street.Lead, root, false);
            actor.transform.localPosition = Vector3.zero;
            if (!actor.TryGetComponent<Animator>(out var animator)) animator = actor.AddComponent<Animator>();
            animator.applyRootMotion = false;
            animator.cullingMode = AnimatorCullingMode.AlwaysAnimate;
            animator.enabled = true;
            bones = tailor.Outfit(actor, role);
            Transform Joint(string id) => Array.Find(bones, b => b.name == id);
            hips = Joint("Hips");
            // Spine is at shoulder level on this rig. Hinge forward above the belt.
            spine = Joint("Spine02");
            head = Joint("Head");
            restingHead = Quaternion.Inverse(root.rotation) * head.rotation;
            footL = Joint("LeftFoot");
            footR = Joint("RightFoot");
            toeL = Joint("LeftToeBase");
            toeR = Joint("RightToeBase");
            string side = leftHand ? "Left" : "Right";
            arm = new Arm(Joint(side+"Arm"), Joint(side+"ForeArm"), Joint(side+"Hand"),
                Joint(side+"HandMiddle1"), Joint(side+"HandMiddle3"), leftHand ? -1 : 1);
            moving = Array.ConvertAll(new[] { spine, head, Joint(side+"Arm"), Joint(side+"ForeArm"),
                Joint(side+"Hand") }, t => Array.IndexOf(bones, t));
            pelvis = hips.localPosition;
            neutral = Array.ConvertAll(bones, b => b.localRotation);
            scale = heightScale;
            root.localScale = Vector3.one * scale;
            walk = street.Walk;
        }

        internal Vector3 Palm => arm.Palm;
        internal Vector3 EyeLevel => head.position + Vector3.up * (.03f * scale);
        internal Quaternion Grip => arm.Grip;
        internal void Reach(Vector3 target, float amount) => arm.Reach(target, root, amount);

        internal void CupPalm(float amount) => arm.Cup(amount);

        internal void Pose(Vector3 at, float yaw, float delta, float breath, float glance, float lean)
        {
            float distance = delta > 0 ? Vector3.Distance(at, root.localPosition) : 0;
            root.localPosition = at;
            root.localRotation = Quaternion.Euler(0, yaw, 0);
            if (distance > .00001f)
            {
                phase = Mathf.Repeat(phase + distance / (1.56f * scale), 1);
                walk.SampleAnimation(actor, phase * walk.length);
                float effort = Mathf.Clamp01(distance / (delta * 1.05f));
                for (int i = 0; i < bones.Length; i++)
                    bones[i].localRotation = Quaternion.Slerp(neutral[i], bones[i].localRotation, effort);
                hips.localPosition = Vector3.Lerp(pelvis, hips.localPosition, effort);
                walking = true;
            }
            else
            {
                if (walking)
                    for (int i = 0; i < bones.Length; i++) bones[i].localRotation = neutral[i];
                else
                    foreach (int i in moving) bones[i].localRotation = neutral[i];
                walking = false;
                hips.localPosition = pelvis;
            }
            spine.rotation = Quaternion.AngleAxis(lean + .86f * Mathf.Sin(breath), root.right) * spine.rotation;
            head.rotation = Quaternion.AngleAxis(glance, root.up) * head.rotation;
            // Match the actual boot sole on the graded flags, including shorter residents.
            float Lift(Transform t, float drop) => BellResidents.Paving(t.position.z)
                - (t.position.y - scale * drop);
            float correction = Mathf.Max(Mathf.Max(Lift(footL,.131f), Lift(footR,.131f)),
                Mathf.Max(Lift(toeL,.045f), Lift(toeR,.045f)));
            hips.position += Vector3.up * correction;
        }

        internal void LookAt(Vector3 focus, float intensity)
        {
            var to = root.InverseTransformDirection(focus-head.position);
            float pitch = -Mathf.Atan2(to.y,new Vector2(to.x,to.z).magnitude)*Mathf.Rad2Deg;
            float yaw = Mathf.Atan2(to.x,to.z)*Mathf.Rad2Deg;
            // Keep the brim above the eyes when the torso leans across the counter.
            // Measure the nod from the resting pose so the spine pitch isn't added twice.
            var glance = Quaternion.Euler(Mathf.Clamp(pitch * intensity, -10, 12),
                Mathf.Clamp(yaw * intensity, -43, 43), 0);
            head.rotation = root.rotation * glance * restingHead;
        }

        sealed class Arm
        {
            readonly Transform upper, elbow, wrist, finger, tip;
            readonly int side;
            internal Vector3 Palm => Vector3.Lerp(wrist.position, finger.position, .86f);
            internal Quaternion Grip => Quaternion.LookRotation(finger.position - wrist.position, wrist.right);

            internal Arm(Transform a, Transform b, Transform c, Transform d, Transform end, int sign)
            {
                upper = a; elbow = b; wrist = c; finger = d;
                tip = end;
                side = sign;
            }

            internal void Cup(float amount)
            {
                if (!tip || amount <= 0) return;
                // The relaxed fingers curl toward the palm. Roll around the grip axis
                // so the knuckles still reach their target as the hand turns upward.
                var axis = (finger.position-wrist.position).normalized;
                var curl = Vector3.ProjectOnPlane(tip.position-finger.position,axis);
                var up = Vector3.ProjectOnPlane(Vector3.up,axis);
                if (curl.sqrMagnitude < .000001f || up.sqrMagnitude < .01f) return;
                float turn = Mathf.Clamp(Vector3.SignedAngle(curl,up,axis),-118,118);
                wrist.rotation = Quaternion.AngleAxis(turn*amount,axis)*wrist.rotation;
            }

            internal void Reach(Vector3 target, Transform frame, float amount)
            {
                if (amount <= 0) return;
                Vector3 axis = (target - upper.position).normalized;
                target -= axis * Vector3.Distance(Palm, wrist.position);
                float a = Vector3.Distance(upper.position, elbow.position);
                float b = Vector3.Distance(elbow.position, wrist.position);
                float d = Mathf.Clamp(Vector3.Distance(upper.position, target),
                    Mathf.Abs(a-b) + .001f, a+b-.001f);
                float x = (a*a - b*b + d*d) / (2*d);
                var pole = Vector3.ProjectOnPlane(frame.right * (.46f * side) - Vector3.up, axis).normalized;
                var bend = axis*x + pole*Mathf.Sqrt(Mathf.Max(0, a*a-x*x));
                Quaternion fromArm = upper.rotation, fromElbow = elbow.localRotation, fromHand = wrist.localRotation;
                upper.rotation = Quaternion.FromToRotation(elbow.position - upper.position, bend) * upper.rotation;
                elbow.rotation = Quaternion.FromToRotation(wrist.position - elbow.position,
                    axis*d - bend) * elbow.rotation;
                wrist.rotation = Quaternion.FromToRotation(finger.position - wrist.position, axis) * wrist.rotation;
                upper.rotation = Quaternion.Slerp(fromArm, upper.rotation, amount);
                elbow.localRotation = Quaternion.Slerp(fromElbow, elbow.localRotation, amount);
                wrist.localRotation = Quaternion.Slerp(fromHand, wrist.localRotation, amount);
            }
        }
    }
}
