using System;
using UnityEngine;

namespace DetectiveCity
{
    internal sealed class BellPerformanceRoute
    {
        private static readonly Stop[] Stops =
        {
            new("approach", .35f, 2, 0),
            new("shop", 3.65f, 2, 73),
            new("street", .35f, 2, 0),
            new("uphill", .35f, 12, 0),
            new("crossing", .35f, 18, 0),
            new("corner", -6, 18, -90),
            new("return to street", .35f, 18, 180),
            new("spawn", .35f, -3, 0)
        };

        private readonly BellStreet street;
        private int next;
        private float held;
        private double elapsed;

        internal BellPerformanceRoute(BellStreet street) => this.street = street;

        // One simulation step per displayed frame. Slow frames still count in the timing report.
        internal bool Tick(float delta, out string landmark)
        {
            elapsed += delta;
            Stop stop = Stops[next];
            var position = street.Walker.transform.position;
            if (elapsed > 65)
                throw new InvalidOperationException($"Route stalled near {position:F2} on the way to {stop.Name}.");

            float step = Mathf.Min(delta, .1f);
            float yaw = street.View.transform.eulerAngles.y;
            Vector2 gap = stop.Position - new Vector2(position.x, position.z);
            bool reached = gap.sqrMagnitude < .0036f;
            float turn = reached ? Mathf.Clamp(Mathf.DeltaAngle(yaw, stop.Yaw), -120 * step, 120 * step) : 0;
            Vector3 local = Quaternion.Inverse(Quaternion.Euler(0, yaw, 0))
                * new Vector3(gap.x, 0, gap.y);
            // Scale the final step to avoid overshooting the waypoint with variable frame times.
            var input = Vector2.ClampMagnitude(new Vector2(local.x, local.z) / Mathf.Max(.01f, 1.8f * step), 1);
            street.Drive(reached ? Vector2.zero : input, turn, step);

            landmark = null;
            if (!reached || Mathf.Abs(Mathf.DeltaAngle(yaw + turn, stop.Yaw)) > 1)
            {
                held = 0;
                return false;
            }

            held += step;
            if (held < .45f) return false;
            if (stop.Name == "uphill" && position.y < .32f)
                throw new InvalidOperationException($"No grade at {position:F2}.");

            landmark = stop.Name;
            held = 0;
            return ++next == Stops.Length;
        }

        private readonly struct Stop
        {
            internal readonly string Name;
            internal readonly Vector2 Position;
            internal readonly float Yaw;

            internal Stop(string name, float x, float z, float yaw)
            {
                Name = name;
                Position = new Vector2(x, z);
                Yaw = yaw;
            }
        }
    }
}
