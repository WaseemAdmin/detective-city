using UnityEngine;
using Block = UnityEngine.MaterialPropertyBlock;

namespace DetectiveCity
{
    public static class StreetCafe
    {
        const PrimitiveType Round = PrimitiveType.Cylinder, Box = PrimitiveType.Cube;

        public static void Build(Transform parent, Material stone, Material metal, Material wood, Material fabric, Material glass)
        {
            var cafe = Group(parent, "Street cafe", Vector3.zero);
            var cream = Tint(new Color32(246, 225, 187, 255));
            Canopy(cafe, metal, fabric, cream);
            foreach (float z in new[] { -3.65f, -1.7f, 1.7f, 3.65f })
            {
                var set = Group(cafe, "Bistro set", new(-1.65f, 0, z));
                var table = Group(set, "Pedestal table", Vector3.zero);
                table.localRotation = Quaternion.Euler(0, z * 51f, 0);
                Table(table, stone, metal, glass);
                Chair(set, wood, fabric, cream, -1);
                Chair(set, wood, fabric, cream, 1);

                // One simple obstacle keeps the controller clear of the thin chair legs.
                var bounds = set.gameObject.AddComponent<BoxCollider>();
                bounds.center = new(0, .45f, 0);
                bounds.size = new(.8f, .9f, 1.76f);
            }
        }

        static void Canopy(Transform root, Material metal, Material fabric, Block cream)
        {
            var red = Tint(new Color32(166, 50, 44, 255));
            Vector3 rear = new(-.055f, 3.52f, 0);
            Vector3 front = new(-2.65f, 2.74f, 0);
            var slope = rear - front;
            var pitch = Quaternion.FromToRotation(Vector3.right, slope.normalized);
            var roof = Group(root, "Canopy collision", (front + rear) * .5f);
            roof.localRotation = pitch;
            roof.gameObject.AddComponent<BoxCollider>().size =
                new Vector3(slope.magnitude, .03f, 9.2f);
            var hem = Group(root, "Valance collision", front + Vector3.down * .15f);
            hem.gameObject.AddComponent<BoxCollider>().size =
                new Vector3(.05f, .31f, 9.2f);
            for (int i = -11; i <= 11; i++)
            {
                var offset = Vector3.forward * (i * .4f);
                var color = i % 2 == 0 ? cream : red;
                var lip = front + offset;
                Part(root, Box, fabric, (front + rear) * .5f + offset,
                    new(slope.magnitude, .025f, .4f), color).localRotation = pitch;
                Part(root, Box, fabric, lip + Vector3.down * .12f,
                    new(.026f, .25f, .4f), color);
                Part(root, Round, fabric, lip + Vector3.down * .235f,
                    new(.14f, .0125f, .4f), color).localRotation = Quaternion.Euler(0, 0, 90);
            }

            var end = Vector3.forward * 4.59f;
            Rod(root, metal, rear - end, rear + end, .07f);
            Rod(root, metal, front - end, front + end, .05f);
            foreach (float z in new[] { -4.5f, 0f, 4.5f })
            {
                var wall = rear + Vector3.forward * z;
                var tip = front + Vector3.forward * z;
                Part(root, Box, metal, wall + Vector3.down * .495f,
                    new(.11f, 1.05f, .066f));
                Rod(root, metal, wall, tip, .045f);
                Rod(root, metal, wall + Vector3.down * .99f, tip, .035f);
            }
        }

        static void Table(Transform set, Material stone, Material metal, Material glass)
        {
            Disc(set, metal, .025f, .43f, .05f);
            Disc(set, metal, .079f, .18f, .06f);
            Disc(set, metal, .41f, .075f, .62f);
            Disc(set, metal, .72f, .76f, .04f);
            Disc(set, stone, .75f, .74f, .024f);
            var place = Group(set, "Place setting", new(.085f, .762f, -.14f));
            Disc(place, stone, .006f, .155f, .012f);
            Disc(place, stone, .051f, .09f, .078f);
            Disc(place, metal, .091f, .077f, .003f);
            Vector3 handle = new(.069f, .053f, 0);
            Rod(place, stone, new(.039f, .08f, 0), handle, .011f);
            Rod(place, stone, handle, new(.039f, .027f, 0), .011f);
            var water = Group(set, "Water glass", new(-.13f, .762f, .09f));
            Disc(water, glass, .06f, .068f, .12f);
        }

        static void Chair(Transform set, Material wood, Material fabric, Block cream, int side)
        {
            var seat = Group(set, "Bentwood chair", new(.045f * side, 0, .6f * side));
            seat.localRotation = Quaternion.Euler(0, side > 0 ? 187 : 5, 0);
            Disc(seat, wood, .435f, .445f, .045f);
            Disc(seat, fabric, .465f, .412f, .022f, cream);
            for (int s = -1; s <= 1; s += 2)
            {
                Vector3 foot = new(s * .177f, .003f, .175f);
                Rod(seat, wood, foot, new(s * .137f, .43f, .125f), .031f);
                Rod(seat, wood, new(foot.x, foot.y, -.175f), new(s * .15f, .43f, -.12f), .031f);
                Rod(seat, wood, new(s * .15f, .43f, -.12f), new(s * .19f, .705f, -.20f), .03f);
                Rod(seat, wood, new(s * .165f, .18f, -.153f), new(s * .165f, .18f, .155f), .019f);
            }

            Vector3 back = new(0, .705f, -.2f);
            Part(seat, Round, fabric, back, new(.36f, .012f, .365f), cream)
                .localRotation = Quaternion.Euler(90, 0, 0);
            var last = back + Vector3.right * .19f;
            for (int i = 1; i <= 8; i++)
            {
                float angle = i * Mathf.PI / 8;
                var next = back + new Vector3(Mathf.Cos(angle), Mathf.Sin(angle), 0) * .19f;
                Rod(seat, wood, last, next, .03f);
                last = next;
            }
        }

        static Transform Group(Transform parent, string name, Vector3 point)
        {
            var t = new GameObject(name).transform;
            t.SetParent(parent, false);
            t.localPosition = point;
            return t;
        }

        static Block Tint(Color color)
        {
            var block = new Block();
            block.SetColor("_BaseColor", color);
            block.SetColor("_Color", color);
            return block;
        }

        static void Disc(Transform parent, Material material, float y, float diameter, float height,
            Block tint = null)
        {
            Part(parent, Round, material, Vector3.up * y,
                new(diameter, height * .5f, diameter), tint);
        }

        static void Rod(Transform parent, Material material, Vector3 a, Vector3 b, float diameter)
        {
            var axis = b - a;
            Part(parent, Round, material, (a + b) * .5f,
                new(diameter, axis.magnitude * .5f, diameter)).localRotation =
                Quaternion.FromToRotation(Vector3.up, axis.normalized);
        }

        static Transform Part(Transform parent, PrimitiveType shape, Material material,
            Vector3 point, Vector3 scale, Block tint = null)
        {
            var part = GameObject.CreatePrimitive(shape);
            if (part.TryGetComponent<Collider>(out var hit)) hit.enabled = false;
            part.transform.SetParent(parent, false);
            part.transform.localPosition = point;
            part.transform.localScale = scale;
            var renderer = part.GetComponent<MeshRenderer>();
            renderer.sharedMaterial = material;
            if (tint != null) renderer.SetPropertyBlock(tint);
            return part.transform;
        }
    }
}
