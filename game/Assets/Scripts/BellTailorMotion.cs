using System;
using UnityEngine;

namespace DetectiveCity
{
    // Retarget the detective after the shared gait, then settle the cloth and contacts.
    internal sealed class BellTailorMotion
    {
        readonly Transform actor, hips, waist, spine, head, bag;
        readonly Leg left, right;
        readonly Quaternion bagRest;
        readonly BellRecordedStride recording;
        readonly StreetGait gait;
        Vector3 previous;
        float walk, run, lastYaw, inertia;
        internal readonly Transform[] Rig;

        internal BellTailorMotion(Transform model, Transform[] bones, BellCasting casting)
        {
            actor = model;
            if (casting && casting.Strides)
            {
                recording = new BellRecordedStride(actor,bones,casting.Strides);
                gait = actor.GetComponentInParent<StreetGait>();
            }
            previous = actor.position;
            lastYaw = actor.eulerAngles.y;
            Transform Joint(string id) => Array.Find(bones, b => b.name == id);
            hips = Joint("Hips");
            waist = Joint("Spine02");
            spine = Joint("Spine");
            head = Joint("Head");
            left = new Leg("Left", Joint, actor);
            right = new Leg("Right", Joint, actor);
            bag = new GameObject("Satchel swivel").transform;
            bag.SetParent(hips, false);
            bag.position = hips.position + actor.TransformVector(BellTailorBag.Pivot);
            bag.rotation = actor.rotation;
            bagRest = bag.localRotation;
            Rig = new Transform[bones.Length+3];
            Array.Copy(bones, Rig, bones.Length);
            Rig[^3] = left.Tail;
            Rig[^2] = right.Tail;
            Rig[^1] = bag;
        }

        internal void Sample(float dt)
        {
            var travel = actor.position - previous;
            previous = actor.position;
            travel.y = 0;
            if (dt <= 0 || !actor.gameObject.activeInHierarchy) return;
            float speed = travel.magnitude/dt;
            float yaw = actor.eulerAngles.y;
            float response = 1-Mathf.Exp(-12*dt);
            walk = Mathf.Lerp(walk, Mathf.Clamp01(speed/1.35f), response);
            run = Mathf.Lerp(run, Mathf.InverseLerp(1.9f,3.75f,speed), response);
            float spin = Mathf.Clamp(Mathf.DeltaAngle(lastYaw,yaw)/(dt*300),-1,1);
            inertia = Mathf.Lerp(inertia,spin,1-Mathf.Exp(-7*dt));
            lastYaw = yaw;

            recording?.Sample(travel.magnitude,walk,run);
            // Let the sampled soles drive the cloth rather than a second clock.
            var delta = left.Foot.position - right.Foot.position;
            float stride = Mathf.Clamp(Vector3.Dot(delta,actor.forward)/.52f,-1,1)*walk;
            float support = Mathf.Clamp(delta.y/.095f,-1,1)*walk;
            float extra = recording == null ? 1 : 0;
            hips.position += actor.right*(.014f*support*extra);
            var pitch = Quaternion.AngleAxis((walk*2.4f+run*6.2f)*extra,actor.right);
            var roll = Quaternion.AngleAxis(1.7f*support*extra-inertia*3.2f,actor.forward);
            var twist = Quaternion.AngleAxis(-stride*4.3f*extra,actor.up);
            waist.rotation = roll*pitch*waist.rotation;
            spine.rotation = twist*spine.rotation;
            head.rotation = Quaternion.Slerp(Quaternion.identity,
                Quaternion.Inverse(twist*roll*pitch),.74f)*head.rotation;

            left.Step(actor, stride, walk, run, inertia, dt,extra);
            right.Step(actor, -stride, walk, run, inertia, dt,extra);
            if (gait && walk > .001f) gait.RefreshContacts();
            bag.localRotation = bagRest*Quaternion.Euler(-3*walk-4*run+3*stride, -6*inertia, 3*support);
        }

        sealed class Leg
        {
            internal readonly Transform Foot, Tail;
            readonly Transform thigh, shin, toe, arm, forearm, hand;
            readonly Quaternion rest;
            readonly float sign;
            Vector3 plant;
            float follow;
            bool planted;

            internal Leg(string prefix, Func<string,Transform> joint, Transform actor)
            {
                sign = prefix == "Left" ? -1 : 1;
                thigh = joint(prefix+"UpLeg");
                shin = joint(prefix+"Leg");
                Foot = joint(prefix+"Foot");
                toe = joint(prefix+"ToeBase");
                arm = joint(prefix+"Arm");
                forearm = joint(prefix+"ForeArm");
                hand = joint(prefix+"Hand");
                Tail = new GameObject(prefix+" vent").transform;
                Tail.SetParent(thigh, false);
                Tail.rotation = actor.rotation;
                rest = Tail.localRotation;
            }

            internal void Step(Transform actor, float stride, float walk, float run, float turn, float dt,float extra)
            {
                // Positive stride means this leg is leading. Swing its arm back.
                arm.rotation = Quaternion.AngleAxis(sign*(2.2f+2*run),actor.forward) *
                    Quaternion.AngleAxis(stride*(4+3*run)*extra,actor.right)*arm.rotation;
                forearm.rotation = Quaternion.AngleAxis((-3*walk-10*run)*extra,actor.right)*forearm.rotation;
                if (sign > 0)
                {
                    var wrist = actor.InverseTransformPoint(hand.position);
                    float behind = Mathf.InverseLerp(-.05f,-.15f,wrist.z);
                    float clear = Mathf.Clamp((.296f-wrist.x)*110,0,10)*behind;
                    arm.rotation = Quaternion.AngleAxis(clear,actor.forward)*arm.rotation;
                }

                float sole = Mathf.Min(Foot.position.y-.131f, toe.position.y-.045f);
                float floor = actor.position.y-.017f;
                float lift = sole-floor;
                if (lift > .052f || walk < .08f || Mathf.Abs(turn) > .56f) planted = false;
                else if (!planted && lift < .023f)
                {
                    planted = true;
                    plant = Foot.position;
                }
                if (planted)
                {
                    var error = plant-Foot.position;
                    error.y = 0;
                    if (error.sqrMagnitude > .015f) planted = false;
                    else
                    {
                        float exit = 1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(.055f,.12f,error.magnitude));
                        error = Vector3.ClampMagnitude(error,.053f)*exit;
                        error.y = Mathf.Clamp(-lift,-.022f,.041f);
                        float blend = 1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(.018f,.052f,lift));
                        PlaceFoot(Foot.position+error*(blend*walk));
                    }
                }

                follow = Mathf.Lerp(follow,stride,1-Mathf.Exp(-10*dt));
                Tail.localRotation = rest*Quaternion.Euler(3*walk + 4*run + 10*(stride-follow),
                    -7*turn, sign*(1.2f*walk+1.8f*run) - 4*turn);
            }

            // Solve the knee in its sampled bend plane and preserve the ankle roll.
            void PlaceFoot(Vector3 target)
            {
                Vector3 a = shin.position-thigh.position, b = Foot.position-shin.position;
                Vector3 axis = (target-thigh.position).normalized;
                float length = Mathf.Clamp(Vector3.Distance(target,thigh.position),
                    Mathf.Abs(a.magnitude-b.magnitude)+.0001f,a.magnitude+b.magnitude-.0001f);
                float along = (a.sqrMagnitude-b.sqrMagnitude+length*length)/(2*length);
                var pole = Vector3.ProjectOnPlane(a,a+b);
                if (pole.sqrMagnitude < .000001f) return;
                var knee = axis*along + Vector3.ProjectOnPlane(pole,axis).normalized*
                    Mathf.Sqrt(Mathf.Max(0,a.sqrMagnitude-along*along));
                var rotation = Foot.rotation;
                thigh.rotation = Quaternion.FromToRotation(a,knee)*thigh.rotation;
                shin.rotation = Quaternion.FromToRotation(Foot.position-shin.position,axis*length-knee)*shin.rotation;
                Foot.rotation = rotation;
            }
        }
    }
}
