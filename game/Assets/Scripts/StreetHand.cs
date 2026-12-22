using System;
using UnityEngine;

namespace DetectiveCity
{
    // The imported rig uses local Y along the arm and negative X for finger flexion.
    internal sealed class StreetHand
    {
        readonly Transform forearm, wrist;
        readonly Transform[] fingers = new Transform[12];
        readonly Transform thumb;
        readonly float side;

        public StreetHand(string prefix, float sign, Func<string, Transform> joint)
        {
            forearm = joint(prefix + "ForeArm");
            wrist = joint(prefix + "Hand");
            side = sign;
            int index = 0;
            foreach (string digit in new[] { "Index", "Middle", "Ring", "Pinky" })
                for (int j = 1; j <= 3; j++)
                    fingers[index++] = joint(prefix + "Hand" + digit + j);
            thumb = joint(prefix + "HandThumb2");
        }

        public void Settle(float run)
        {
            // Distribute pronation between sleeve and wrist, leaving the arm swing intact.
            var axis = (wrist.position - forearm.position).normalized;
            float roll = side * Mathf.Lerp(51, 43, run);
            forearm.rotation = Quaternion.AngleAxis(roll * .68f, axis) * forearm.rotation;
            wrist.rotation = Quaternion.AngleAxis(roll * .32f, axis) * wrist.rotation;
            for (int i = 0; i < 4; i++)
            {
                Bend(fingers[3 * i], 24 + 3 * i + run * 16);
                Bend(fingers[3 * i + 1], 40 + 4 * i + run * 17);
                Bend(fingers[3 * i + 2], 17 + 2 * i + run * 9);
            }
            Bend(thumb, 16 + run * 7);
        }

        static void Bend(Transform joint, float degrees)
        {
            Vector3 angles = joint.localEulerAngles;
            joint.localRotation = Quaternion.Euler(-degrees, angles.y, angles.z);
        }
    }
}
