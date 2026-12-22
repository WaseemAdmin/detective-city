using System;
using System.Collections.Generic;
using UnityEngine;

namespace DetectiveCity
{
    // The idle is stationary, but the source soles sit at four different heights.
    // Measure each tread once. Never read the FBX vertex buffer or bake per frame.
    internal sealed class BellCarriageHooves
    {
        readonly Leg[] legs;
        readonly float road;

        internal BellCarriageHooves(Transform frame, SkinnedMeshRenderer[] skins, Func<string, Transform> bone)
        {
            road = frame.position.y;
            legs = new[] { new Leg(bone, "front", ".L"), new Leg(bone, "front", ".R"),
                new Leg(bone, "rear", ".L"), new Leg(bone, "rear", ".R") };
            var snapshot = new Mesh { name = "Hoof calibration", indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 };
            try
            {
                var points = new List<Vector3>();
                foreach (var skin in skins)
                {
                    skin.BakeMesh(snapshot, false);
                    snapshot.GetVertices(points);
                    var matrix = skin.transform.localToWorldMatrix;
                    foreach (var vertex in points)
                    {
                        var point = matrix.MultiplyPoint3x4(vertex);
                        if (point.y > road + .19f) continue;
                        foreach (var leg in legs) leg.Measure(point);
                    }
                }
                foreach (var leg in legs) leg.SetContact(road);
            }
            finally
            {
                if (Application.isPlaying) UnityEngine.Object.Destroy(snapshot);
                else UnityEngine.Object.DestroyImmediate(snapshot);
            }
        }

        public void Restore()
        {
            foreach (var leg in legs) leg.Restore();
        }

        public void Plant()
        {
            foreach (var leg in legs) leg.Plant();
        }

        sealed class Leg
        {
            readonly Transform foot, lower, link;
            readonly Vector3 origin;
            Vector3 lowest = Vector3.positiveInfinity;
            Vector3 sole, contact, lowerPose, linkPose;

            public Leg(Func<string, Transform> bone, string end, string side)
            {
                foot = bone(end + "Foot" + side);
                lower = bone(end + "Lwr" + side);
                link = bone(end + "Horselink" + side);
                origin = foot.position;
                lowerPose = lower.localPosition;
                linkPose = link.localPosition;
            }

            public void Measure(Vector3 point)
            {
                if (point.y < lowest.y && (point - origin).sqrMagnitude < .23f * .23f)
                    lowest = point;
            }

            public void SetContact(float height)
            {
                if (float.IsInfinity(lowest.y)) throw new InvalidOperationException("No tread near " + foot.name);
                sole = foot.InverseTransformPoint(lowest);
                contact = new Vector3(lowest.x, height, lowest.z);
            }

            public void Restore()
            {
                lower.localPosition = lowerPose;
                link.localPosition = linkPose;
            }

            public void Plant()
            {
                lowerPose = lower.localPosition;
                linkPose = link.localPosition;
                Vector3 shift = contact - foot.TransformPoint(sole);
                lower.position += shift * .5f;
                link.position += shift * .5f;
            }
        }
    }
}
