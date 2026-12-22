using UnityEngine;

namespace DetectiveCity
{
    internal static class StreetGallery
    {
        const string Timber = "weathered_brown_planks";
        const string Stone = "sandstone_blocks_05";

        // Mount in place of an open balcony and its shutters. Wall x = 4, street toward -X.
        // sill is the floor surface. width includes the crown. Typical call: Mount(s, -1.5f, 4.12f, 2.52f).
        // Vertical envelope: sill - 0.40 m through sill + 2.34 m. All parts are decorative.
        public static void Mount(StreetScene s, float z, float sill, float width, bool across = false)
        {
            if (!(width >= 1.2f) || float.IsInfinity(width))
                throw new System.ArgumentOutOfRangeException(nameof(width));

            const float front = 3.08f, back = 4.04f, stile = .075f;
            float span = width - .16f - stile;
            float half = span * .5f;
            int bays = Mathf.Max(2, Mathf.RoundToInt(span / .59f));
            float pitch = span / bays;
            int address = Mathf.FloorToInt(z / 3f) + Mathf.FloorToInt(sill / 3f);
            string paint = Mathf.Abs(address) % 4 == 2 ? "GalleryRed" : "GalleryGreen";

            void Part(string finish, float x, float y, float offset, float depth, float height, float length)
            {
                float px = across ? -13f - x : x;
                s.Box(finish, new Vector3(px, sill + y, z + offset), new Vector3(depth, height, length));
            }

            void Slab(string finish, float nose, float y, float height, float length)
            {
                Part(finish, (nose + back) * .5f, y, 0, back - nose, height, length);
            }

            void Corbel(float offset)
            {
                Part(Stone, 3.61f, -.165f, offset, .86f, .11f, .23f);
                Part(Stone, 3.74f, -.265f, offset, .60f, .09f, .19f);
                Part(Stone, 3.88f, -.355f, offset, .32f, .09f, .15f);
            }

            Slab(Stone, 2.99f, -.055f, .11f, width - .04f);
            Corbel(.16f - half);
            Corbel(half - .16f);
            if (width > 3.1f) Corbel(0);

            // Recessed glazing and raised painted panels over a weathered timber backing.
            Part(Timber, front + .052f, .325f, 0, .065f, .65f, span);
            Part("Window", front + .031f, 1.42f, 0, .028f, 1.34f, span);
            for (int i = 0; i <= bays; i++)
            {
                float line = i * pitch - half;
                Part(paint, front, 1.045f, line, .112f, 2.09f, stile);
                if (i == bays) break;
                float center = line + pitch * .5f;
                Part(paint, front + .013f, .35f, center, .061f, .53f, pitch - .105f);
                Part(paint, front - .022f, .35f, center, .024f, .414f, pitch - .16f);
            }
            Part(paint, front - .012f, 1.72f, 0, .07f, .053f, span);
            Part("Brass", front - .064f, .865f, -half + (bays / 2) * pitch, .025f, .13f, .036f);

            // Glazed returns make the projecting gallery readable along the street.
            for (int side = -1; side <= 1; side += 2)
            {
                float edge = side * half;
                Part(paint, 3.99f, 1.045f, edge, .10f, 2.09f, stile);
                Part(paint, 3.54f, .325f, edge, .82f, .65f, .068f);
                Part(paint, 3.54f, .35f, edge + side * .039f, .68f, .45f, .027f);
                Part("Window", 3.54f, 1.42f, edge - side * .018f, .82f, 1.34f, .028f);
                Part(paint, 3.54f, 1.72f, edge, .82f, .053f, .066f);
                Part(paint, 3.54f, 1.42f, edge, .047f, 1.34f, .071f);
            }

            Slab(paint, 3.01f, .045f, .09f, width - .12f);
            Slab(paint, 2.99f, .70f, .10f, width - .08f);
            Slab(paint, 3.01f, 2.14f, .10f, width - .12f);
            Slab(Timber, 3.04f, 2.205f, .03f, width - .14f);
            Slab(paint, 2.96f, 2.265f, .09f, width - .035f);
            Slab("Iron", 2.94f, 2.325f, .03f, width);
        }
    }
}
