#if UNITY_EDITOR
using System.Collections.Generic;
using UnityEngine;

namespace DetectiveCity
{
    // Capture only. Compare actual skinned sole vertices to their first planted world position.
    internal sealed class BellCarriageContactCheck
    {
        readonly Mesh snapshot = new() { name = "Clydesdale | sole check" };
        readonly List<Vector3> baked;
        readonly List<(int vertex, int leg)> soles = new();
        readonly Vector3[] anchors;
        readonly bool[] held = new bool[4];
        float drift;
        int samples;

        public BellCarriageContactCheck(BellStreet street, Vector3[] points)
        {
            street.Own(snapshot);
            baked = new List<Vector3>(points.Length);
            for (int i = 0; i < points.Length; i++)
            {
                Vector3 p = points[i];
                if (p.y > .018f) continue;
                int leg = (p.x > 0 ? 0 : 2) + (p.z > .2f ? 0 : 1);
                soles.Add((i, leg));
            }
            anchors = new Vector3[soles.Count];
        }

        public void Sample(SkinnedMeshRenderer horse, BellCarriageLeg[] legs)
        {
            horse.BakeMesh(snapshot, false);
            snapshot.GetVertices(baked);
            Matrix4x4 world = horse.transform.localToWorldMatrix;
            for (int i = 0; i < soles.Count; i++)
            {
                var (vertex, leg) = soles[i];
                if (!legs[leg].Planted) continue;
                var p = world.MultiplyPoint3x4(baked[vertex]);
                if (!held[leg]) anchors[i] = p;
                else drift = Mathf.Max(drift, Vector3.Distance(p, anchors[i]));
            }
            for (int i = 0; i < legs.Length; i++) held[i] = legs[i].Planted;
            samples++;
        }

        public string Result => $" skinned sole vertices={soles.Count} poses={samples} max planted mesh drift={drift * 1000:F3} mm";
    }
}
#endif
