using System;
using UnityEngine;

namespace DetectiveCity
{
    // Adjust each freshly sampled pose in the actor's frame. No correction accumulates across frames.
    internal sealed class StreetPosture
    {
        readonly Transform arm, hand, thigh, foot, toe;
        readonly float side;
        readonly StreetHand palm;

        public StreetPosture(string prefix, float sign, Func<string, Transform> joint)
        {
            side = sign;
            palm = new StreetHand(prefix, sign, joint);
            arm = joint(prefix + "Arm");
            hand = joint(prefix + "Hand");
            thigh = joint(prefix + "UpLeg");
            foot = joint(prefix + "Foot");
            toe = joint(prefix + "ToeBase");
        }

        public void Relax(Transform actor, Vector3 pelvis, float effort, float run)
        {
            Vector3 right = actor.right;
            float reach = Vector3.Dot(hand.position - pelvis, right) * side;
            // Keep the wrist clear of the jacket. Allow the elbow room during a sprint.
            float desired = Mathf.Lerp(.237f, .265f, run);
            float roll = Mathf.Clamp((desired - reach) * 105, -15, 6);
            arm.rotation = Quaternion.AngleAxis(side * roll, actor.forward) * arm.rotation;
            palm.Settle(run);

            // Narrow the broad rest pose. Retain the recorded weight transfer during a stride.
            float width = Vector3.Dot(foot.position - pelvis, right) * side;
            float inward = Mathf.Lerp(width - .098f, Mathf.Max(0, width - .05f) * .72f, effort);
            Quaternion tilt = Quaternion.AngleAxis(-side * Mathf.Clamp(inward * 76, -5, 10), actor.forward);
            Quaternion shoe = foot.rotation;
            thigh.rotation = tilt * thigh.rotation;
            foot.rotation = shoe;
            Vector3 pointing = toe.position - foot.position;
            float angle = Vector3.SignedAngle(actor.forward, Vector3.ProjectOnPlane(pointing, Vector3.up), Vector3.up);
            float correction = Mathf.Clamp(-angle, -18, 18) * (1 - effort * .64f);
            foot.rotation = Quaternion.AngleAxis(correction, Vector3.up) * foot.rotation;
        }
    }
}
