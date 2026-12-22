using UnityEngine;

namespace DetectiveCity
{
    internal sealed class StreetSatchel
    {
        readonly Transform[] links = new Transform[9];
        readonly Vector3[] path = new Vector3[10];
        readonly Transform bag, root, shoulder, spine;

        public StreetSatchel(Transform pelvis, Transform arm, Transform chest, Material leather, Material brass)
        {
            root = pelvis;
            shoulder = arm;
            spine = chest;
            bag = new GameObject("Case satchel").transform;
            bag.SetParent(pelvis, false);
            bag.localPosition = new Vector3(-.022f, -.015f, -.203f);
            bag.localRotation = Quaternion.Euler(4, 9, -6);
            bag.localScale = new Vector3(.81f, .9f, .85f);
            Panel(bag, leather, Vector3.zero, new(.335f, .255f, .11f));
            Panel(bag, leather, new(0, .053f, -.072f), new(.344f, .175f, .042f));
            foreach (float x in new[] { -.108f, .108f })
            {
                Panel(bag, leather, new(x, -.024f, -.102f), new(.034f, .155f, .014f));
                Panel(bag, brass, new(x, -.047f, -.115f), new(.042f, .038f, .011f));
                Panel(bag, leather, new(x, -.047f, -.123f), new(.028f, .022f, .006f));
                Panel(bag, brass, new(x, .033f, -.114f), new(.013f, .013f, .006f));
            }
            for (int i = 0; i < links.Length; i++)
                links[i] = Panel(pelvis, leather, Vector3.zero, Vector3.one);
        }

        public void Follow()
        {
            // Anchor the harness to the moving shoulder while the bag follows the pelvis.
            var chest = root.InverseTransformPoint(spine.position);
            var top = root.InverseTransformPoint(shoulder.position);
            top.x = .137f;
            path[0] = new Vector3(-.12f, .09f, -.20f);
            path[1] = Vector3.Lerp(path[0], chest, .45f) + new Vector3(0, 0, -.092f);
            path[2] = chest + new Vector3(.063f, -.04f, -.203f);
            path[3] = top + new Vector3(0, .042f, -.159f);
            path[4] = top + new Vector3(0, .097f, -.048f);
            path[5] = top + new Vector3(0, .077f, .074f);
            path[6] = chest + new Vector3(.088f, -.025f, .123f);
            path[7] = new Vector3(-.085f, .19f, .153f);
            path[8] = new Vector3(-.19f, .083f, .064f);
            path[9] = new Vector3(-.17f, .062f, -.179f);
            for (int i = 0; i < links.Length; i++)
            {
                Vector3 span = path[i + 1] - path[i];
                Vector3 width = Vector3.Cross(span.normalized, Vector3.forward);
                if (width.sqrMagnitude < .1f) width = Vector3.right;
                links[i].localPosition = (path[i + 1] + path[i]) * .5f;
                links[i].localScale = new Vector3(.049f, span.magnitude + .008f, .011f);
                links[i].localRotation = Quaternion.LookRotation(Vector3.Cross(width, span), span);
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
