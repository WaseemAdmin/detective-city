using System.Linq;
using UnityEngine;

namespace DetectiveCity
{
    public sealed class StreetGait : MonoBehaviour
    {
        GameObject actor;
        Transform[] bones;
        Transform hips, spine, bag;
        StreetPosture leftSide, rightSide;
        StreetSatchel satchel;
        AnimationClip walk, run;
        Quaternion[] rest, walkingPose;
        Vector3 lastPosition, idleHips;
        float phase, effort, running, breath;
        StreetFootContact left, right;

        public void Bind(GameObject model, AnimationClip stroll, AnimationClip sprint, StreetScene stage) =>
            Bind(model, stroll, sprint, stage.Finish);

        internal void Bind(GameObject model, AnimationClip stroll, AnimationClip sprint,
            System.Func<string, Material> finish)
        {
            actor = model;
            walk = stroll;
            run = sprint;
            lastPosition = transform.position;
            // Standalone players need a live Animator for generic clip sampling.
            if (!model.TryGetComponent<Animator>(out var animator))
                animator = model.AddComponent<Animator>();
            animator.enabled = true;
            animator.applyRootMotion = false;
            animator.cullingMode = AnimatorCullingMode.AlwaysAnimate;
            var skin = model.GetComponentInChildren<SkinnedMeshRenderer>();
            skin.updateWhenOffscreen = true;
            skin.sharedMaterial = finish("Investigator");
            bones = skin.bones;
            hips = Joint("Hips");
            spine = Joint("Spine");
            bag = new GameObject("Bag harness").transform;
            bag.SetParent(actor.transform, false);
            leftSide = new StreetPosture("Left", -1, Joint);
            rightSide = new StreetPosture("Right", 1, Joint);
            satchel = new StreetSatchel(bag, Joint("RightArm"), spine, finish("Leather"), finish("Brass"));
            Material contact = finish("FootContact");
            left = new StreetFootContact(Joint("LeftFoot"), Joint("LeftToeBase"), contact);
            right = new StreetFootContact(Joint("RightFoot"), Joint("RightToeBase"), contact);
            PrepareRest();
            Pose(0, 0);
        }

        internal float FootSeparation()
        {
            return Vector3.Dot(left.AnklePosition - right.AnklePosition, actor.transform.forward);
        }

        internal Vector2 Stance()
        {
            float Across(string joint) => Vector3.Dot(Joint("Right" + joint).position -
                Joint("Left" + joint).position, actor.transform.right);
            return new Vector2(Across("Foot"), Across("Hand"));
        }

        Transform Joint(string id) => bones.First(t => t.name == id);

        // The rig supplies two moving clips. Blend opposite heel strikes to make
        // a symmetric standing pose, retaining the model's natural shoulder angle.
        void PrepareRest()
        {
            walkingPose = new Quaternion[bones.Length];
            walk.SampleAnimation(actor, walk.length * .25f);
            rest = bones.Select(t => t.localRotation).ToArray();
            idleHips = hips.localPosition;
            walk.SampleAnimation(actor, walk.length * .75f);
            for (int i = 0; i < bones.Length; i++)
                rest[i] = Quaternion.Slerp(rest[i], bones[i].localRotation, .5f);
            idleHips = (idleHips + hips.localPosition) * .5f;
        }

        void LateUpdate() => SampleTravel(Time.deltaTime);

        internal void SampleTravel(float seconds)
        {
            Vector3 travel = transform.position - lastPosition;
            lastPosition = transform.position;
            travel.y = 0;
            Pose(travel.magnitude, seconds);
        }

        void Pose(float distance, float dt)
        {
            float speed = distance / Mathf.Max(dt, .0001f);
            effort = Mathf.MoveTowards(effort, Mathf.Clamp01(speed / 1.25f), dt * 6);
            running = Mathf.MoveTowards(running, Mathf.InverseLerp(1.95f, 3.65f, speed), dt * 5);
            // Advance in metres per full stride. Pushing into a wall no longer cycles the feet.
            phase = Mathf.Repeat(phase + distance / Mathf.Lerp(1.56f, 2.42f, running), 1);
            SampleStride();
            if (effort < 1)
            {
                for (int i = 0; i < bones.Length; i++)
                    bones[i].localRotation = Quaternion.Slerp(rest[i], bones[i].localRotation, effort);
                hips.localPosition = Vector3.Lerp(idleHips, hips.localPosition, effort);
            }
            breath += dt;
            spine.localRotation *= Quaternion.Euler(.85f * Mathf.Sin(2.3f * breath) * (1 - effort), 0, 0);
            leftSide.Relax(actor.transform, hips.position, effort, running);
            rightSide.Relax(actor.transform, hips.position, effort, running);
            AlignBody();
        }

        void SampleStride()
        {
            if (running < 1) walk.SampleAnimation(actor, walk.length * phase);
            if (running <= 0) return;
            Vector3 walkingHips = hips.localPosition;
            if (running < 1)
                for (int i = 0; i < bones.Length; i++) walkingPose[i] = bones[i].localRotation;
            run.SampleAnimation(actor, run.length * phase);
            if (running >= 1) return;
            hips.localPosition = Vector3.Lerp(walkingHips, hips.localPosition, running);
            for (int i = 0; i < bones.Length; i++)
                bones[i].localRotation = Quaternion.Slerp(walkingPose[i], bones[i].localRotation, running);
        }

        void AlignBody()
        {
            // Settle the rest pose and give the running shoe clearance without cancelling flight.
            float sole = Mathf.Min(left.SoleHeight, right.SoleHeight);
            float offset = transform.position.y - .029f - sole;
            hips.position += Vector3.up * Mathf.Clamp(offset, -.09f, .1f) * (1 - effort);
            hips.position += Vector3.up * (.016f * running);
            bag.position = hips.position;
            bag.localRotation = Quaternion.Euler(4 * running, 4 * effort * Mathf.Sin(phase * Mathf.PI * 2), 0);

            satchel.Follow();
            RefreshContacts();
        }

        internal void RefreshContacts()
        {
            left.Place();
            right.Place();
        }
    }
}
