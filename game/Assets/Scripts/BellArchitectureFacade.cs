using UnityEngine;

namespace DetectiveCity
{
    internal sealed partial class BellBlock
    {
        // Preserve the kit's window-to-opening proportions in a common three-metre bay.
        // Use the imported meshes directly. The FBX doesn't need a readable runtime copy.
        void CarvedFronts(Transform root, MeshFilter[] facade)
        {
            const float span = 8f / 3;
            foreach (int side in new[] { -1, 1 })
            {
                // The kit's trim_01 is a 40 mm facing. Seat it on a projecting stone bed.
                g.Box(sandstone, new(side*5.01f,4.287f,2), new(.33f,.298f,8));
                g.Box(ashlar, new(side*4.879f,4.153f,2), new(.47f,.089f,8));
                for (int i = -1; i <= 1; i++)
                {
                    float z = 2 + i * span;
                    var bay = new GameObject("Carved upper bay").transform;
                    bay.SetParent(root, false);
                    bay.localPosition = new Vector3(side * 5.08f, 4.32f, z);
                    bay.localRotation = Quaternion.Euler(0, -90 * side, 0);
                    string cut = side > 0 ? "double_01" : "large_02";
                    Module(bay, "wall_window_centered_" + cut, new(0, 1.5f, 0));
                    Module(bay, "window_centered_" + cut, new(0, side > 0 ? 1.15f : 1.3f, .04f));
                    Module(bay, "cornice_standard_standard_01", new(0, .014f, .249f));
                    Module(bay, "crown_standard_standard_01", new(0, 3.02f, .17f));
                    bay.localScale = new Vector3(span / 3, 2.9f / 3, 1);
                }
            }

            var end = new GameObject("Terrace stringcourse").transform;
            g.Box(sandstone, new(8, Height(26)+10.12f, 22.01f), new(6,.26f,.19f));
            end.SetParent(root, false);
            end.localPosition = new Vector3(8 + BellGeometry.Front(22), Height(26) + 10.12f, 21.9f);
            end.localRotation = Quaternion.Euler(0, 180, 0);
            for (int s = -1; s <= 1; s += 2)
                Module(end, "cornice_standard_standard_01", new(s * 1.5f, 0, 0));

            void Module(Transform bay, string id, Vector3 centre)
            {
                var source = System.Array.Find(facade, part => part && part.name == id);
                if (!source || !source.sharedMesh)
                    throw new System.InvalidOperationException("Missing Bell facade module " + id);
                var item = new GameObject(id);
                var t = item.transform;
                t.SetParent(bay, false);
                t.localRotation = source.transform.rotation;
                t.localScale = source.transform.lossyScale;
                item.AddComponent<MeshFilter>().sharedMesh = source.sharedMesh;
                var renderer = item.AddComponent<MeshRenderer>();
                var slots = source.GetComponent<MeshRenderer>().sharedMaterials;
                for (int j = 0; j < slots.Length; j++)
                {
                    string key = slots[j] ? slots[j].name : "";
                    slots[j] = key.EndsWith("glass") ? glass : key.EndsWith("plaster") ? ashlar :
                        key.EndsWith("trim_02") ? stone : key.Contains("wood") ? pine :
                        key.Contains("metal") ? iron : sandstone;
                }
                renderer.sharedMaterials = slots;
                t.position += bay.TransformPoint(centre) - renderer.bounds.center;
            }
        }

        void CrowSteps(int side, float z, float eaves)
        {
            // Offset the ridge towards the stair tower. Each cap projects past its riser.
            for (int i = -4; i <= 4; i++)
            {
                float h = .37f + (i < 0 ? 4 + i : 4 - i) * .44f;
                if (i == 0) h += .34f;
                float at = z + i * .54f;
                g.Box(sandstone, new(side * 5.12f, eaves + h/2, at), new(.65f, h, .54f));
                g.Box(ashlar, new(side * 5.09f, eaves + h, at), new(.81f, .11f, .61f));
            }
            g.Rod(iron, new(side*5, eaves+1.1f, z), new(side*4.75f, eaves+1.1f, z), .36f, sides:20);
            g.Rod(frame, new(side*4.75f, eaves+1.1f, z), new(side*4.72f, eaves+1.1f, z), .25f, sides:20);
        }

        void StairTurret(int side, float z, float roof)
        {
            Vector3 P(float h) => new(side * 5.31f, h, z);
            float low = Height(z) + 4.04f;
            g.Rod(sandstone, P(low-.75f), P(low), .36f, 1.14f, 16);
            g.Rod(stone, P(low), P(roof), 1.06f, sides:16);
            for (float at = low; at < roof - 2.1f; at += 2.9f)
            {
                g.Rod(ashlar, P(at), P(at+.17f), 1.17f, 1.11f, 16);
                for (int i = -1; i <= 1; i++)
                {
                    float yaw = i * 45 + 11.25f;
                    var radial = Quaternion.Euler(0,yaw,0) * Vector3.left * side;
                    var p = P(at + 1.39f) + radial * 1.054f;
                    g.Box(iron, p, new(.09f, 1.6f, .395f), yaw:yaw);
                    g.Box(glass, p + radial * .05f, new(.024f, 1.48f, .306f), yaw:yaw);
                    g.Box(sandstone, p - Vector3.up * .79f, new(.31f, .12f, .47f), yaw:yaw);
                }
            }
            g.Rod(sandstone, P(roof-.25f), P(roof+.08f), 1.07f, 1.28f, 16);
            for (int i = 0; i < 7; i++)
            {
                float Radius(float t) => .045f + 1.27f * Mathf.Pow(1 - t / 7, 1.47f);
                g.Rod(slate, P(roof+.08f+.43f*i), P(roof+.51f+.43f*i), Radius(i)+.031f, Radius(i+1), 16);
            }
            g.Rod(brass, P(roof+3), P(roof+3.71f), .102f, .014f);
        }
    }
}
