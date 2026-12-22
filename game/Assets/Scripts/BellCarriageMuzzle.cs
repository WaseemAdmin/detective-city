using System.Collections.Generic;
using UnityEngine;

namespace DetectiveCity
{
    // Project once onto the existing nostril cavities and jaw. Both sides of the FBX
    // have slightly different contours. All the projected vertices follow the poll.
    internal sealed class BellCarriageMuzzle
    {
        readonly List<(Vector3 a, Vector3 ab, Vector3 ac)> faces = new();

        public BellCarriageMuzzle(Vector3[] points, int[] triangles)
        {
            for (int i = 0; i < triangles.Length; i += 3)
            {
                Vector3 a = points[triangles[i]];
                if (a.z > -1.05f || a.y < 1.55f || a.y > 1.86f) continue;
                faces.Add((a, points[triangles[i + 1]] - a, points[triangles[i + 2]] - a));
            }
        }

        Vector3 Surface(int side, float angle, float y, float across, float height)
        {
            float sin = Mathf.Sin(angle), cos = Mathf.Cos(angle);
            Vector3 ray = new(side * sin, 0, -cos);
            Vector3 origin = new(side * cos * across, y, -1.2f + sin * across);
            float farthest = 0;
            foreach (var (a, ab, ac) in faces)
            {
                var h = Vector3.Cross(ray, ac);
                float det = Vector3.Dot(ab, h);
                if (Mathf.Abs(det) < 1e-9f) continue;
                Vector3 diff = origin - a;
                float u = Vector3.Dot(diff, h) / det;
                if (u < 0 || u > 1) continue;
                var q = Vector3.Cross(diff, ab);
                float v = Vector3.Dot(ray, q) / det;
                if (v < 0 || u + v > 1) continue;
                farthest = Mathf.Max(farthest, Vector3.Dot(ac, q) / det);
            }
            return origin + ray * (farthest + height);
        }

        public Vector3 Nostril(int side, float u, float v, float depth)
        {
            float y = 1.73f + .032f * v;
            float across = -.018f + .022f * u * (1 - .19f * v) + .002f * v;
            return Surface(side, .895f, y, across, depth);
        }

        public void Lip(int side, List<Vector3> vertices, List<int> seam)
        {
            for (int i = 0; i <= 28; i++)
            {
                float t = i / 28f, angle = 2.31f * t;
                float y = 1.646f + .051f * t * t * t;
                float width = .0028f + .0013f * Mathf.Sin(Mathf.PI * t);
                int start = vertices.Count;
                vertices.Add(Surface(side, angle, y - side * width, 0, .0018f));
                vertices.Add(Surface(side, angle, y + side * width, 0, .0018f));
                if (i == 0) continue;
                seam.Add(start - 2); seam.Add(start - 1); seam.Add(start);
                seam.Add(start); seam.Add(start - 1); seam.Add(start + 1);
            }
        }
    }
}
