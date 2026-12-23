using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace DetectiveCity
{
    internal enum BellOutfit { Detective, Constable, Bookseller, Clerk, Courier, Seller, Customer }

    // StreetGait samples first. Bell-only corrections use the resulting pose.
    [DefaultExecutionOrder(160)]
    public sealed class BellTailor : MonoBehaviour
    {
        BellStreet owner;
        Material skinFinish, cloth;
        internal Material Fabric => cloth;
        Mesh exposed;
        Quaternion[] rest;
        Vector3[] offsets;
        string[] names;
        BellTailorMotion motion;

        public static void AfterGait(BellStreet street, float dt)
        {
            if (street.TryGetComponent<BellTailor>(out var tailor)) tailor.motion?.Sample(dt);
        }

        void LateUpdate()
        {
            if (Application.isPlaying) motion?.Sample(Time.deltaTime);
        }

        public static void Dress(BellStreet street, GameObject model)
        {
            if (street.TryGetComponent<BellTailor>(out _)) return;
            var tailor = street.gameObject.AddComponent<BellTailor>();
            tailor.owner = street;
            var skin = model.GetComponentInChildren<SkinnedMeshRenderer>();
            var bones = skin.bones;
            tailor.names = Array.ConvertAll(bones, joint => joint.name);
            tailor.rest = Array.ConvertAll(bones, joint => joint.localRotation);
            tailor.offsets = Array.ConvertAll(bones, joint => joint.localPosition);
            tailor.skinFinish = skin.sharedMaterial;
            street.TryGetComponent<BellCasting>(out var casting);
            tailor.exposed = CutPortrait(skin, model.transform, bones, casting, out var hands);
            street.Own(tailor.exposed);
            tailor.cloth = BellTailorCloth.Create(street);
            var originalBag = model.transform.Find("Bag harness");
            if (originalBag) originalBag.gameObject.SetActive(false);
            tailor.motion = new BellTailorMotion(model.transform, bones, casting);
            tailor.Fit(model, skin, bones, BellOutfit.Detective, hands);
        }

        internal Transform[] Outfit(GameObject actor, BellOutfit role)
        {
            var skin = actor.GetComponentInChildren<SkinnedMeshRenderer>();
            var bones = skin.bones;
            for (int i = 0; i < bones.Length; i++)
            {
                if (names[i] != bones[i].name) throw new InvalidOperationException("Unexpected resident rig.");
                bones[i].localPosition = offsets[i];
                bones[i].localRotation = rest[i];
            }
            Fit(actor, skin, bones, role);
            return bones;
        }

        void Fit(GameObject actor, SkinnedMeshRenderer skin, Transform[] bones, BellOutfit role,
            BoneWeight[] hands = null)
        {
            int head = Array.IndexOf(names, "Head");
            bool replace = role == BellOutfit.Detective && owner.GetComponent<BellCasting>();
            var portrait = replace ? BellTailorHead.Hands(exposed, hands, head) : Instantiate(exposed);
            owner.Own(portrait);
            portrait.name = role + " portrait";
            BellTailorPortrait face = null;
            if (replace) motion.Complexion = BellTailorHead.Fit(owner, actor.transform, bones[head]);
            else face = new BellTailorPortrait(portrait, actor.transform.InverseTransformPoint(bones[head].position), head, role);
            var rig = role == BellOutfit.Detective ? motion.Rig : bones;
            var pattern = new BellTailorPattern(actor.transform, rig, role);
            var garment = pattern.Cut(face);
            owner.Own(garment);
            // Both meshes use actor space. Replace the full jacket, jeans and trainers
            // instead of layering a second surface over their moving silhouette.
            skin.enabled = false;
            skin.updateWhenOffscreen = false;
            skin.sharedMesh = null;
            Mount(actor.transform, garment, cloth, rig);
            Mount(actor.transform, portrait, replace ? cloth : skinFinish, bones);
        }

        static void Mount(Transform parent, Mesh mesh, Material finish, Transform[] bones)
        {
            var part = new GameObject(mesh.name);
            part.transform.SetParent(parent, false);
            var surface = part.AddComponent<SkinnedMeshRenderer>();
            surface.sharedMesh = mesh;
            surface.sharedMaterial = finish;
            surface.bones = bones;
            surface.rootBone = parent;
            surface.localBounds = new Bounds(new Vector3(0, .92f, 0), new Vector3(2, 2.3f, 2));
            surface.quality = SkinQuality.Bone4;
        }

        // The source is not CPU-readable in a player. Take one snapshot for the
        // entire cast, retaining only the face, hair and already relaxed hands.
        static Mesh CutPortrait(SkinnedMeshRenderer source, Transform root, Transform[] bones,
            BellCasting casting, out BoneWeight[] hands)
        {
            var snapshot = new Mesh { indexFormat = IndexFormat.UInt32 };
            try
            {
                source.BakeMesh(snapshot, false);
                var toActor = root.worldToLocalMatrix * source.localToWorldMatrix;
                var vertices = snapshot.vertices;
                var uv = snapshot.uv;
                var normals = snapshot.normals;
                var indices = snapshot.triangles;
                int Joint(string name) => Array.FindIndex(bones, b => b.name == name);
                Vector3 At(int i) => root.InverseTransformPoint(bones[i].position);
                int head = Joint("Head"), left = Joint("LeftHand"), right = Joint("RightHand");
                Vector3 neck = At(Joint("neck")), crown = At(head);
                Vector3 l = At(left), r = At(right);
                var leftAxis = (At(Joint("LeftHandMiddle1")) - l).normalized;
                var rightAxis = (At(Joint("RightHandMiddle1")) - r).normalized;
                int Region(Vector3 p)
                {
                    // A continuous cut, pitched up behind the ears, keeps the old
                    // jacket collar out of the gap between chin and new neckcloth.
                    float front = Mathf.Clamp((p.z - neck.z + .021f) / .060f, -1, 1);
                    if (p.y > neck.y + .048f - .012f*front && p.y < crown.y + .099f) return head;
                    bool first = p.x < 0;
                    var delta = p - (first ? l : r);
                    var axis = first ? leftAxis : rightAxis;
                    float along = Vector3.Dot(delta, axis);
                    if (along < -.025f || along > .23f || (delta - axis * along).sqrMagnitude > .076f * .076f)
                        return -1;
                    return first ? left : right;
                }

                var points = new List<Vector3>();
                var normal = new List<Vector3>();
                var tex = new List<Vector2>();
                var weights = new List<BoneWeight>();
                var faces = new List<int>();
                var keep = new int[vertices.Length];
                for (int i = 0; i < vertices.Length; i++)
                {
                    var p = toActor.MultiplyPoint3x4(vertices[i]);
                    int bone = Region(p);
                    if (bone < 0) continue;
                    // Tuck the hair inside the crown above the rolled brim.
                    if (bone == head)
                    {
                        float tuck = Mathf.SmoothStep(1, .76f, (p.y - crown.y - .058f) / .032f);
                        p.x = crown.x + (p.x - crown.x) * tuck;
                        p.z = crown.z + (p.z - crown.z) * tuck;
                    }
                    points.Add(p);
                    keep[i] = points.Count;
                    normal.Add(toActor.MultiplyVector(normals[i]).normalized);
                    tex.Add(uv[i]);
                    weights.Add(new BoneWeight { boneIndex0 = bone, weight0 = 1 });
                }
                for (int i = 0; i < indices.Length; i += 3)
                {
                    int a = keep[indices[i]], b = keep[indices[i+1]], c = keep[indices[i+2]];
                    if (a == 0 || b == 0 || c == 0) continue;
                    faces.Add(a-1); faces.Add(b-1); faces.Add(c-1);
                }
                var result = new Mesh { name = "Face and hands",
                    indexFormat = points.Count < 65535 ? IndexFormat.UInt16 : IndexFormat.UInt32 };
                result.SetVertices(points);
                result.SetNormals(normal);
                result.SetUVs(0, tex);
                result.SetTriangles(faces, 0);
                result.boneWeights = weights.ToArray();
                result.bindposes = Array.ConvertAll(bones, b => b.worldToLocalMatrix * root.localToWorldMatrix);
                result.RecalculateTangents();
                hands = casting ? casting.ReadHands(snapshot, keep, result) : null;
                Debug.Log($"BELL shared portrait: {faces.Count / 3} of {indices.Length / 3} triangles per actor");
                return result;
            }
            finally
            {
                if (Application.isPlaying) Destroy(snapshot);
                else DestroyImmediate(snapshot);
            }
        }
    }
}
