using UnityEngine;

namespace DetectiveCity
{
    // This mesh has a relaxed hands-in-pockets pose. Give it a pelvis and two
    // articulated legs in metres relative to the ground, independent of FBX units.
    public sealed class StreetGait : MonoBehaviour
    {
        readonly Transform[] joints = new Transform[5];
        Vector3 previous;
        float phase, amount;
        Mesh rig;

        public void Bind(Transform model, Transform facing)
        {
            var source = model.GetComponentInChildren<MeshFilter>();
            rig = Instantiate(source.sharedMesh);
            var verts = rig.vertices;
            var weights = new BoneWeight[verts.Length];
            for (int i = 0; i < verts.Length; i++)
            {
                var at = facing.InverseTransformPoint(source.transform.TransformPoint(verts[i]));
                int hip = at.x < 0 ? 1 : 3;
                float thigh = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.99f, .72f, at.y));
                float shin = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(.58f, .38f, at.y));
                weights[i] = new BoneWeight {
                    boneIndex0 = 0, weight0 = 1 - thigh,
                    boneIndex1 = hip, weight1 = thigh - shin,
                    boneIndex2 = hip + 1, weight2 = shin
                };
            }
            joints[0] = Bone("Pelvis", facing, Vector3.up * .92f);
            for (int i = 1; i <= 3; i += 2)
            {
                joints[i] = Bone("Hip", joints[0], new Vector3(i == 1 ? -.11f : .11f, 0, 0));
                joints[i + 1] = Bone("Knee", joints[i], Vector3.down * .45f);
            }
            var bind = new Matrix4x4[joints.Length];
            for (int i = 0; i < bind.Length; i++)
                bind[i] = joints[i].worldToLocalMatrix * source.transform.localToWorldMatrix;
            rig.boneWeights = weights;
            rig.bindposes = bind;
            var old = source.GetComponent<MeshRenderer>();
            old.enabled = false;
            var skin = Bone("Coat and denim", source.transform, Vector3.zero).gameObject.AddComponent<SkinnedMeshRenderer>();
            skin.sharedMaterials = old.sharedMaterials;
            skin.bones = joints;
            skin.rootBone = joints[0];
            skin.sharedMesh = rig;
            skin.localBounds = new Bounds(Vector3.zero, new Vector3(1.6f, 2.3f, 2));
            previous = transform.position;
        }

        static Transform Bone(string name, Transform parent, Vector3 at)
        {
            var t = new GameObject(name).transform;
            t.SetParent(parent, false);
            t.localPosition = at;
            return t;
        }

        void LateUpdate()
        {
            Vector3 travel = transform.position - previous;
            previous = transform.position;
            travel.y = 0;
            float speed = travel.magnitude / Mathf.Max(Time.deltaTime, .001f);
            float jog = Mathf.InverseLerp(2, 3.7f, speed);
            amount = Mathf.MoveTowards(amount, Mathf.Clamp01(speed), 8 * Time.deltaTime);
            phase += travel.magnitude * Mathf.Lerp(4.65f, 3.3f, jog);
            float stride = Mathf.Sin(phase) * amount;
            joints[0].localPosition = new Vector3(.018f * stride, .92f - .032f * stride * stride, 0);
            joints[0].localRotation = Quaternion.Euler(5 * jog, 4 * stride, 1.6f * stride);
            for (int i = 1; i <= 3; i += 2)
            {
                float side = i == 1 ? 1 : -1;
                float lift = Mathf.Max(0, side * Mathf.Cos(phase)) * amount;
                joints[i].localRotation = Quaternion.Euler(-side * stride * (20 + 10 * jog) - 14 * lift, 0, 0);
                joints[i + 1].localRotation = Quaternion.Euler((34 + 22 * jog) * lift, 0, 0);
            }
        }

        void OnDestroy()
        {
            if (rig != null) Destroy(rig);
        }
    }
}
