using UnityEngine;

namespace DetectiveCity
{
    // One departure. Stance coordinates are distances along the road, independent of frame rate.
    internal sealed class BellCarriagePull
    {
        const float Wait = 1.25f, Period = 1.4f, Swing = .375f * Period;
        const float Duration = 2.75f * Period + Swing, Ramp = .975f;
        const float Speed = .8f;
        readonly Transform team, detective;
        readonly Vector3 start;
        readonly BellCarriageCart cart;
        readonly BellCarriageClyde horse;
        float clock, rate = 1;
        public bool Settled => clock >= Wait + Duration;

        public BellCarriagePull(BellStreet street, Transform hitch, BellCarriageCart cart, BellCarriageClyde horse)
        {
            team = hitch;
            start = team.localPosition;
            detective = street.Walker.transform;
            this.cart = cart;
            this.horse = horse;
        }

        public void Sample(float dt)
        {
            dt = Mathf.Max(0, dt);
            if (Settled)
            {
                horse.Idle(dt);
                return;
            }

            // Stop both traction and gait before a player can be swept by the muzzle or a hub.
            Vector3 p = team.InverseTransformPoint(detective.position);
            float lateral = Mathf.Abs(p.x) - 1.42f;
            float forward = -p.z - 2.25f - Speed * dt;
            float clearance = Mathf.Max(lateral, Mathf.Max(forward, p.z - 4.55f));
            float limit = Mathf.SmoothStep(0, 1, clearance / .42f);
            rate = Mathf.Min(limit, Mathf.MoveTowards(rate, 1, dt * 3));
            clock = Mathf.Min(Wait + Duration, clock + dt * rate);
            float t = Mathf.Max(0, clock - Wait);
            float distance = Distance(t);
            team.localPosition = start + Vector3.back * distance;
            cart.Roll(distance);
            float load = Mathf.Clamp01(Mathf.Min(t, Duration - t) / Ramp);
            horse.Step(dt, t, distance, load, 2 * Mathf.PI * t / Period);
            if (Settled)
                Debug.Log($"BELL delivery settled | travel={Vector3.Distance(start, team.localPosition):F3} m " +
                    $"front={cart.FrontDegrees:F2} deg rear={cart.RearDegrees:F2} deg {horse.Evidence}");
        }

        static float Distance(float t)
        {
            // Integral of a trapezoidal speed profile. Starts and finishes at zero speed.
            static float Area(float u) => u <= 0 ? 0 : u < Ramp ? .5f * u * u / Ramp : u - .5f * Ramp;
            return Speed * (Area(t) - Area(t - Duration + Ramp));
        }

        public static Vector3 FootOffset(int index, float t, float distance, out float pitch)
        {
            // Left hind, left fore, right hind, right fore. Each landing holds through
            // the following stance, centred under the moving body at mid-support.
            float first = index * Period * .25f;
            int cycle = Mathf.Clamp(Mathf.FloorToInt((t - first) / Period), 0, 2);
            float liftOff = first + cycle * Period;
            float phase = Mathf.Clamp01((t - liftOff) / Swing);
            float halfStance = .5f * (Period - Swing);
            float from = cycle == 0 ? 0 : Distance(liftOff - halfStance);
            float to = cycle == 2 ? Distance(Duration) : Distance(liftOff + Swing + halfStance);
            float amplitude = Mathf.Clamp01((to - from) / .85f);
            float arch = Mathf.Sin(phase * Mathf.PI);
            float height = arch * arch * amplitude;
            pitch = height * Mathf.Lerp(-28, 18, phase);
            return new Vector3(0, height * ((index & 1) == 0 ? .113f : .142f),
                distance - Mathf.SmoothStep(from, to, phase));
        }
    }
}
