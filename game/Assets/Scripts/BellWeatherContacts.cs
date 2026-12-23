using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace DetectiveCity
{
    // One transparent mesh under the runtime root. The detective has its own gait contacts.
    internal sealed class BellWeatherContacts
    {
        readonly Transform street;
        readonly BellStreet owner;
        readonly BellCarriageCart cart;
        readonly List<(Transform ankle, Transform toe, float scale)> boots = new();
        readonly Mesh mesh = new() { name = "Boot and hoof shadows" };
        readonly Vector3[] vertices;

        public BellWeatherContacts(BellStreet owner)
        {
            this.owner = owner;
            street = owner.transform;
            owner.Own(mesh);
            foreach (BellOutfit role in Enum.GetValues(typeof(BellOutfit)))
            {
                if (role == BellOutfit.Detective) continue;
                var root = street.Find(role.ToString());
                if (!root) continue;
                var bones = root.GetComponentsInChildren<Transform>();
                Transform Joint(string name) => Array.Find(bones, t => t.name == name);
                boots.Add((Joint("LeftFoot"), Joint("LeftToeBase"), root.localScale.y));
                boots.Add((Joint("RightFoot"), Joint("RightToeBase"), root.localScale.y));
            }

            cart = owner.GetComponent<BellCarriage>().Cart;
            int count = boots.Count + 4 + 4 + 1; // Hooves, wheel contacts and bed shade.
            vertices = new Vector3[count * 4];
            var uv = new Vector2[vertices.Length];
            var indices = new int[count * 6];
            for (int i = 0; i < count; i++)
            {
                int n = i * 4;
                uv[n] = Vector2.zero;
                uv[n+1] = Vector2.up;
                uv[n+2] = Vector2.one;
                uv[n+3] = Vector2.right;
                indices[i*6] = indices[i*6+3] = n;
                indices[i*6+1] = n+1;
                indices[i*6+2] = indices[i*6+4] = n+2;
                indices[i*6+5] = n+3;
            }
            if (!BellCarriage.TryGetHoofContact(owner, 0, out _, out _, out _))
                PlaceHooves(BellCarriage.HorseRenderer(owner) as SkinnedMeshRenderer);
            mesh.MarkDynamic();
            Sample();
            mesh.uv = uv;
            mesh.triangles = indices;
            var item = new GameObject(mesh.name);
            item.transform.SetParent(street, false);
            item.AddComponent<MeshFilter>().sharedMesh = mesh;
            var renderer = item.AddComponent<MeshRenderer>();
            renderer.sharedMaterial = Array.Find(owner.Wardrobe, m => m && m.name == "FootContact");
            renderer.shadowCastingMode = ShadowCastingMode.Off;
            renderer.receiveShadows = false;
            renderer.lightProbeUsage = LightProbeUsage.Off;
            renderer.reflectionProbeUsage = ReflectionProbeUsage.Off;
        }

        // The optional Arabian remains parked. Bake its four stance locations once.
        void PlaceHooves(SkinnedMeshRenderer skin)
        {
            if (!skin) return;
            Transform team = skin.transform;
            while (team.parent && team.parent != street) team = team.parent;
            var snapshot = new Mesh { indexFormat = IndexFormat.UInt32 };
            try
            {
                skin.BakeMesh(snapshot, false);
                var toTeam = team.worldToLocalMatrix * skin.localToWorldMatrix;
                var sum = new Vector3[4];
                var hits = new int[4];
                foreach (var vertex in snapshot.vertices)
                {
                    var p = toTeam.MultiplyPoint3x4(vertex);
                    if (p.y > .075f) continue;
                    int i = (p.x > 0 ? 1 : 0) + (p.z > .15f ? 2 : 0);
                    sum[i] += p;
                    hits[i]++;
                }
                for (int i = 0; i < 4; i++)
                {
                    if (hits[i] == 0) continue;
                    Vector3 p = street.InverseTransformPoint(team.TransformPoint(sum[i] / hits[i]));
                    Patch(boots.Count + i, p, team.localRotation * Vector3.forward, .19f, .22f, false);
                }
            }
            finally
            {
                if (Application.isPlaying) UnityEngine.Object.Destroy(snapshot);
                else UnityEngine.Object.DestroyImmediate(snapshot);
            }
        }

        public void Sample()
        {
            var local = street.worldToLocalMatrix;
            for (int i = 0; i < boots.Count; i++)
            {
                var (ankle, toe, scale) = boots[i];
                if (!ankle || !toe || !ankle.gameObject.activeInHierarchy)
                {
                    Array.Clear(vertices, 4*i, 4);
                    continue;
                }
                var a = local.MultiplyPoint3x4(ankle.position);
                var b = local.MultiplyPoint3x4(toe.position);
                float lift = Mathf.Min(a.y - .131f*scale - BellStreet.Height(a.z) - .12f,
                    b.y - .045f*scale - BellStreet.Height(b.z) - .12f);
                float size = scale * Mathf.Clamp01(1 - lift / .16f);
                Patch(i, Vector3.Lerp(a, b, .55f), b-a, .17f*size, .28f*size, true);
            }

            for (int i = 0; i < 4; i++)
            {
                if (!BellCarriage.TryGetHoofContact(owner, i, out Vector3 position, out Vector3 forward, out float strength))
                    continue;
                float size = Mathf.Clamp01(strength);
                Patch(boots.Count + i, local.MultiplyPoint3x4(position), local.MultiplyVector(forward),
                    .20f * size, .24f * size, false);
            }
            // Project actual hub locations, including the rotated alternate team.
            var front = local.MultiplyPoint3x4(cart.WheelCentre(0));
            var rear = local.MultiplyPoint3x4(cart.WheelCentre(2));
            Vector3 axis = rear - front;
            var bed = Vector3.zero;
            for (int i = 0; i < 4; i++)
            {
                var hub = local.MultiplyPoint3x4(cart.WheelCentre(i));
                Patch(boots.Count+4+i,hub,axis,.16f,.32f,false);
                bed += hub*.25f;
            }
            Patch(boots.Count+8,bed,axis,1.03f,1.47f,false);
            mesh.SetVertices(vertices);
            mesh.RecalculateBounds();
        }

        void Patch(int index, Vector3 centre, Vector3 forward, float width, float length, bool pavement)
        {
            forward.y = 0;
            if (forward.sqrMagnitude < .0001f) forward = Vector3.forward;
            forward.Normalize();
            var side = Vector3.Cross(Vector3.up, forward) * width;
            for (int k = 0; k < 4; k++)
            {
                var p = centre + (k < 2 ? -side : side) + forward * (k == 1 || k == 2 ? length : -length);
                p.y = BellStreet.Height(p.z) + (pavement ? .12f : 0) + .006f;
                vertices[index*4+k] = p;
            }
        }
    }
}
