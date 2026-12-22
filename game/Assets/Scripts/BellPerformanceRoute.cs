using System;
using UnityEngine;

namespace DetectiveCity
{
    internal sealed class BellPerformanceRoute
    {
        private const float Lane = .35f;
        private static readonly Stop[] Stops =
        {
            new("approach", Lane, 2, 0),
            new("shop", 3.65f, 2, 73),
            new("street", Lane, 2, 0),
            new("uphill", Lane, 12, 0),
            new("crossing", Lane, 18, 0),
            new("corner", -6, 18, -90),
            new("return to street", Lane, 18, 180),
            new("spawn", Lane, -3, 0)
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
            var localPosition = street.transform.InverseTransformPoint(position);
            if (elapsed > 65)
                throw new InvalidOperationException($"Route stalled near {position:F2} on the way to {stop.Name}.");

            float step = Mathf.Min(delta, .1f);
            float yaw = street.View.transform.eulerAngles.y;
            float targetZ = stop.Position.y;
            var endpoint = MappedPosition(stop.Position.x, targetZ);
            bool reached = HorizontalGap(endpoint, position).sqrMagnitude < .0036f;
            // Pursue the next two metres on the curved centreline rather than cutting across the bend.
            float guideZ = stop.Position.x == Lane ? Mathf.MoveTowards(localPosition.z, targetZ, 2) : targetZ;
            Vector3 aim = MappedPosition(stop.Position.x, guideZ);
            float targetYaw = Heading(stop);
            float turn = reached ? Mathf.Clamp(Mathf.DeltaAngle(yaw, targetYaw), -120 * step, 120 * step) : 0;
            Vector3 local = Quaternion.Inverse(Quaternion.Euler(0, yaw, 0)) * HorizontalGap(aim, position);
            // Scale the final step to avoid overshooting the waypoint with variable frame times.
            var input = Vector2.ClampMagnitude(new Vector2(local.x, local.z) / Mathf.Max(.01f, 1.8f * step), 1);
            street.Drive(reached ? Vector2.zero : input, turn, step);

            landmark = null;
            if (!reached || Mathf.Abs(Mathf.DeltaAngle(yaw + turn, targetYaw)) > 1)
            {
                held = 0;
                return false;
            }

            held += step;
            if (held < .45f) return false;
            if (stop.Name == "uphill" && localPosition.y < BellStreet.Height(targetZ) - .12f)
                throw new InvalidOperationException($"No grade at {position:F2}.");

            landmark = stop.Name;
            held = 0;
            return ++next == Stops.Length;
        }

        private Vector3 MappedPosition(float x, float z) =>
            street.transform.TransformPoint(new Vector3(x + BellStreet.Offset(z), BellStreet.Height(z), z));

        private float Heading(Stop stop)
        {
            float heading = stop.Yaw;
            if (heading == 0 || heading == 180)
            {
                float z = stop.Position.y;
                heading += Mathf.Atan2(BellStreet.Offset(z + .5f) - BellStreet.Offset(z - .5f), 1) * Mathf.Rad2Deg;
            }
            Vector3 direction = street.transform.TransformDirection(Quaternion.Euler(0, heading, 0) * Vector3.forward);
            return Mathf.Atan2(direction.x, direction.z) * Mathf.Rad2Deg;
        }

        private static Vector3 HorizontalGap(Vector3 target, Vector3 position) =>
            new Vector3(target.x - position.x, 0, target.z - position.z);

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
