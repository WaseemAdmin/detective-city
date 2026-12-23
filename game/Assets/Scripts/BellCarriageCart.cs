using UnityEngine;

namespace DetectiveCity
{
    internal sealed class BellCarriageCart
    {
        readonly BellCarriageMesh mesh = new();
        readonly BellCarriageFinish f;
        const float BedCentre = 2.94f;
        readonly Transform[] wheels = new Transform[4];
        const float Front = .49f, Rear = .58f;
        int count;

        public BellCarriageCart(BellCarriageFinish finish) => f = finish;

        public void Build(BellStreet street, Transform team)
        {
            Bed();
            Axle(street, team, -.68f, Front);
            Axle(street, team, .68f, Rear);
            Crate(new Vector3(.31f, .87f, -.36f), .59f, .65f, true);
            Crate(new Vector3(-.31f, .87f, -.24f), .56f, .48f, false);
            Crate(new Vector3(0, .87f, .43f), 1.13f, .72f, false);
            Hood();
            var cart = mesh.Finish(street, team, "No. 17 | Market carrier");
            cart.localPosition = Vector3.forward * BedCentre;
            BellCarriage.Obstacle(cart, new(0, .71f, 0), new(1.84f, 1.4f, 2.22f));
            BellCarriage.Obstacle(cart, new(0, 1.75f, .42f), new(1.37f, .87f, 1.24f));
        }

        // Both axles stay on the level delivery apron throughout the pull.
        public void Roll(float metres)
        {
            for (int i = 0; i < wheels.Length; i++)
                wheels[i].localRotation = Quaternion.AngleAxis(-metres * Mathf.Rad2Deg /
                    (i < 2 ? Front : Rear), Vector3.right);
        }

        internal Vector3 WheelCentre(int index) => wheels[index].position;

        public float FrontDegrees => Rotation(wheels[0]);
        public float RearDegrees => Rotation(wheels[2]);

        static float Rotation(Transform wheel)
        {
            // Read the spoke direction directly. Unity may express a pitch past 90° as yaw and roll.
            Vector3 radial = wheel.localRotation * Vector3.up;
            return Mathf.Repeat(Mathf.Atan2(-radial.z, radial.y) * Mathf.Rad2Deg, 360);
        }

        void Bed()
        {
            for (int i = -4; i <= 4; i++)
                mesh.Box(f.Oak, new(i * .152f, .84f, 0), new(.149f, .06f, 2.1f));
            foreach (int s in new[] { -1, 1 })
            {
                mesh.Box(f.Oak, new(.49f * s, .76f, 0), new(.1f, .11f, 2.14f));
                mesh.Box(f.Iron, new(.685f * s, .84f, 0), new(.018f, .06f, 2.1f));
                for (int i = 0; i < 3; i++)
                    mesh.Box(f.Oak, new(.663f * s, .935f + .132f * i, .39f), new(.044f, .126f, 1.3f));
                foreach (float z in new[] { -.23f, .41f, 1.01f })
                {
                    mesh.Box(f.Iron, new(.692f * s, 1.044f, z), new(.021f, .45f, .05f));
                    for (int i = 0; i < 3; i++)
                        mesh.Rod(f.Brass, new(.7f * s, .93f + .13f * i, z), new(.711f * s, .93f + .13f * i, z), .012f);
                }
                mesh.Box(f.Oak, new(.55f * s, 1.02f, -.93f), new(.08f, .39f, .17f));
                mesh.Box(f.Iron, new(.55f * s, .65f, -.99f), new(.045f, .29f, .06f));
            }
            mesh.Box(f.Leather, new(0, 1.235f, -.9f), new(1.34f, .088f, .29f));
            mesh.Box(f.Oak, new(0, .52f, -1.07f), new(1.22f, .05f, .2f));
            mesh.Box(f.Oak, new(0, .77f, -1.032f), new(1.29f, .096f, .096f));
            mesh.Rod(f.Iron, new(0, .655f, -1.043f), new(0, .824f, -1.043f), .031f);
            mesh.Rod(f.Brass, new(0, .649f, -1.043f), new(0, .68f, -1.043f), .047f, 6);
            for (int i = 0; i < 3; i++)
                mesh.Box(f.Oak, new(0, .934f + i * .132f, 1.02f), new(1.29f, .127f, .045f));
        }

        void Axle(BellStreet street, Transform team, float z, float radius)
        {
            Vector3 Hub(float x) => new(x, radius, z);
            mesh.Rod(f.Iron, Hub(-.82f), Hub(.82f), .044f, 12);
            foreach (int s in new[] { -1, 1 })
            {
                Vector3 middle = Hub(.49f * s);
                for (int leaf = 0; leaf < 3; leaf++)
                {
                    Vector3 p = middle + Vector3.up * (.043f + .017f * leaf);
                    Vector3 span = Vector3.forward * (.24f + .058f * leaf);
                    Vector3 rise = Vector3.up * (.71f - p.y);
                    mesh.Beam(f.Iron, p - span + rise, p, .066f, .016f);
                    mesh.Beam(f.Iron, p, p + span + rise, .066f, .016f);
                }
                var wheel = Wheel(street, team, Vector3.right * s, radius);
                wheel.localPosition = Hub(.79f * s) + Vector3.forward * BedCentre;
                wheels[count++] = wheel;
            }
        }

        Transform Wheel(BellStreet street, Transform team, Vector3 axis, float r)
        {
            var mesh = new BellCarriageMesh();
            var hub = Vector3.zero;
            Ring(f.Oak, r - .074f, r - .014f, .034f);
            Ring(f.Iron, r - .014f, r, .039f);
            mesh.Turn(f.Oak, hub, axis, 20, new(0, -.09f), new(.083f, -.09f),
                new(.103f, 0), new(.078f, .082f), new(0, .082f));
            mesh.Turn(f.Iron, hub, axis, 20, new(.077f, .055f), new(.09f, .055f),
                new(.09f, .09f), new(.056f, .09f), new(.052f, .11f), new(0, .11f));
            mesh.Rod(f.Brass, hub + axis * .105f, hub + axis * .12f, .031f, 6);
            for (int i = 0; i < 12; i++)
            {
                float a = i * Mathf.PI / 6 + .12f;
                Vector3 radial = new(0, Mathf.Cos(a), Mathf.Sin(a));
                Vector3 start = hub + axis * .022f + radial * .075f;
                Vector3 spoke = hub + radial * (r - .062f) - start;
                mesh.Turn(f.Oak, start, spoke, 8, new(.029f, 0), new(.022f, .065f), new(.015f, spoke.magnitude));
                var rivet = hub + radial * (r - .043f) + axis * .033f;
                mesh.Rod(f.Iron, rivet, rivet + axis * .007f, .009f);
            }

            return mesh.Finish(street, team, "Iron-tyred wheel");

            void Ring(Material m, float inside, float outside, float half) =>
                mesh.Turn(m, hub, axis, 48, new(inside, -half), new(outside, -half),
                    new(outside, half), new(inside, half), new(inside, -half));
        }

        void Crate(Vector3 p, float width, float height, bool marked)
        {
            for (int i = 0; i < 4; i++)
                mesh.Box(f.Deal, p + Vector3.up * ((i + .5f) * height / 4), new(width, height / 4 - .004f, .61f));
            foreach (int s in new[] { -1, 1 })
            {
                float x = s * (width / 2 - .055f);
                mesh.Box(f.Oak, p + new Vector3(x, height / 2, 0), new(.065f, height + .016f, .646f));
                mesh.Cord(f.Leather, .011f, p + new Vector3(x, 0, -.33f),
                    p + new Vector3(x, height + .02f, -.33f), p + new Vector3(x, height + .02f, .33f),
                    p + new Vector3(x, 0, .33f));
            }
            if (!marked) return;
            // The inspection number faces the street, above the front wheel.
            Vector3 mark = p + new Vector3(width / 2 + .003f, .45f, 0);
            void Stroke(float a, float b, float c, float d) =>
                mesh.Rod(f.Iron, mark + new Vector3(0, b, -a), mark + new Vector3(0, d, -c), .011f);
            Stroke(.12f, .056f, .075f, .09f);
            Stroke(.075f, .09f, .075f, -.09f);
            Stroke(.12f, -.09f, .035f, -.09f);
            Stroke(.005f, .09f, -.113f, .09f);
            Stroke(-.113f, .09f, -.038f, -.09f);
        }

        void Hood()
        {
            Vector3 Arch(int i, float z)
            {
                float angle = i * Mathf.PI / 20;
                return new Vector3(.675f * Mathf.Cos(angle), 1.78f + .46f * Mathf.Sin(angle), z);
            }
            const float front = -.18f, rear = 1.045f;
            foreach (int s in new[] { -1, 1 })
            {
                mesh.Box(f.Canvas, new(.669f * s, 1.52f, .4325f), new(.015f, .53f, 1.225f));
                mesh.Rod(f.Leather, new(.68f * s, 1.25f, front), new(.68f * s, 1.25f, rear), .021f);
            }
            foreach (float z in new[] { front, .43f, rear })
            {
                var bow = new Vector3[23];
                bow[0] = new(.675f, 1.19f, z);
                for (int i = 0; i <= 20; i++) bow[i + 1] = Arch(i, z);
                bow[22] = new(-.675f, 1.19f, z);
                mesh.Cord(f.Oak, .021f, bow);
            }
            for (int i = 0; i < 20; i++)
            {
                Vector3 a = Arch(i, front), b = Arch(i + 1, front);
                Vector3 c = Arch(i + 1, rear), d = Arch(i, rear);
                mesh.Panel(f.Canvas, a, b, c, d);
                mesh.Panel(f.Canvas, d, c, b, a);
            }
        }
    }
}
