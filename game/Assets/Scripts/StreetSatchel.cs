using UnityEngine;

namespace DetectiveCity
{
    internal static class StreetSatchel
    {
        public static void Fit(Transform pelvis, Material leather, Material brass)
        {
            var bag = new GameObject("Case satchel").transform;
            bag.SetParent(pelvis, false);
            bag.localPosition = new Vector3(-.136f, .015f, -.2f);
            bag.localRotation = Quaternion.Euler(5, 19, -8);
            Panel(bag, leather, Vector3.zero, new(.345f, .266f, .117f));
            Panel(bag, leather, new(0, .053f, -.072f), new(.36f, .18f, .052f));
            foreach (float x in new[] { -.108f, .108f })
            {
                Panel(bag, leather, new(x, -.024f, -.102f), new(.034f, .155f, .014f));
                Panel(bag, brass, new(x, -.047f, -.115f), new(.042f, .038f, .011f));
                Panel(bag, leather, new(x, -.047f, -.123f), new(.028f, .022f, .006f));
                Panel(bag, brass, new(x, .033f, -.114f), new(.013f, .013f, .006f));
            }
            Vector3[] strap = {
                new(-.15f, .1f, -.22f), new(-.07f, .237f, -.21f), new(.05f, .435f, -.221f),
                new(.146f, .555f, -.168f), new(.17f, .576f, -.075f), new(.17f, .572f, .020f),
                new(.12f, .5f, .093f), new(-.10f, .20f, .135f), new(-.253f, .065f, .054f),
                new(-.282f, .065f, -.14f)
            };
            for (int i = 1; i < strap.Length; i++)
            {
                var a = strap[i - 1];
                var b = strap[i];
                Vector3 width = Vector3.Cross((b - a).normalized, Vector3.forward);
                if (width.sqrMagnitude < .1f) width = Vector3.right;
                var section = Panel(pelvis, leather, (a + b) * .5f, new(.052f, Vector3.Distance(a,b) + .012f, .012f));
                section.localRotation = Quaternion.LookRotation(Vector3.Cross(width, b - a), b - a);
            }
        }

        static Transform Panel(Transform parent, Material mat, Vector3 position, Vector3 size)
        {
            var panel = GameObject.CreatePrimitive(PrimitiveType.Cube);
            panel.GetComponent<BoxCollider>().enabled = false;
            panel.transform.SetParent(parent, false);
            panel.transform.localPosition = position;
            panel.transform.localScale = size;
            panel.GetComponent<MeshRenderer>().sharedMaterial = mat;
            return panel.transform;
        }
    }
}
