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
        readonly BellStreet street;
        int strikes;
        float clock, rate = 1;
        public bool Settled => clock >= Wait + Duration;

        public BellCarriagePull(BellStreet street, Transform hitch, BellCarriageCart cart, BellCarriageClyde horse)
        {
            this.street = street;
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
            float previous = clock;
            clock = Mathf.Min(Wait + Duration, previous + dt * rate);
            float remaining = dt;
            // Split a long frame at each actual touchdown. The audio position comes from the
            // same planted sole used for the shadow, before another stride can move that foot.
            while (strikes < 12 && clock > previous)
            {
                int hoof = strikes % 4;
                float touchdown = Touchdown(strikes);
                if (clock < Wait + touchdown) break;
                float slice = Mathf.Clamp((Wait + touchdown - previous) / rate, 0, remaining);
                Pose(slice, touchdown);
                horse.Contact(hoof, out var point, out _, out _);
                float impact = (hoof % 2 == 0 ? .83f : .96f) * Mathf.Lerp(.62f, 1, Load(touchdown)) * rate;
                BellAudio.HoofLanded(street, hoof, point, impact);
                strikes++;
                remaining -= slice;
                previous = Wait + touchdown;
            }
            Pose(remaining, clock - Wait);
            if (Settled)
                Debug.Log($"BELL delivery settled | travel={Vector3.Distance(start, team.localPosition):F3} m " +
                    $"front={cart.FrontDegrees:F2} deg rear={cart.RearDegrees:F2} deg {horse.Evidence} " +
                    $"hoof events={strikes}");
        }

        static float Touchdown(int beat) => beat == 11 ? Duration : beat * (.25f * Period) + Swing;

        static float Load(float t) => Mathf.SmoothStep(0, 1, Mathf.Min(t, Duration - t) / Ramp);

        void Pose(float dt, float t)
        {
            // Negative time is the stationary take-up of the traces before the first step.
            float distance = Distance(Mathf.Max(0, t));
            team.localPosition = start + Vector3.back * distance;
            cart.Roll(distance);
            horse.Step(dt, t, distance, Load(t), 2 * Mathf.PI * t / Period);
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
            float phase = t >= Touchdown(4 * cycle + index) ? 1 : Mathf.Clamp01((t - liftOff) / Swing);
            float halfStance = .5f * (Period - Swing);
            float from = cycle == 0 ? 0 : Distance(liftOff - halfStance);
            float to = cycle == 2 ? Distance(Duration) : Distance(liftOff + Swing + halfStance);
            float amplitude = Mathf.Clamp01((to - from) / .85f);
            // The toe trails a folding carpus, then extends and levels before taking weight.
            float arch = phase <= 0 || phase >= 1 ? 0 : Mathf.Sin(phase * Mathf.PI);
            float height = arch * arch * amplitude;
            float roll = Mathf.SmoothStep(0, 1, (phase - .19f) / .57f);
            pitch = height * Mathf.Lerp(-37, 14, roll);
            bool hind = (index & 1) == 0;
            float lead = phase + (hind ? .026f : -.042f) * height;
            float lift = height * (hind ? .108f : .138f) * (1.15f - .3f * phase);
            return new Vector3((index < 2 ? 1 : -1) * .014f * height, lift,
                distance - Mathf.SmoothStep(from, to, lead));
        }
    }
}
