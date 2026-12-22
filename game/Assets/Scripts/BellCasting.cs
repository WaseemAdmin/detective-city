using System.IO;
using UnityEngine;

namespace DetectiveCity
{
    // Only Clockmaker Street scenes carry these references. The residents retain
    // the original single-weight hands so their six routines stay inexpensive.
    public sealed class BellCasting : MonoBehaviour
    {
        [HideInInspector] public byte[] FingerWeights;
        public TextAsset Strides;
        public TextAsset Portrait;
        public Texture2D Complexion, SkinNormal;

        internal BoneWeight[] ReadHands(Mesh snapshot, int[] crop, Mesh portrait)
        {
            if (FingerWeights == null || FingerWeights.Length == 0) return null;
            using var reader = new BinaryReader(new MemoryStream(FingerWeights, false));
            if (reader.ReadInt32() != crop.Length) return null;
            var uv = snapshot.uv;
            var weights = portrait.boneWeights;
            int count = 0;
            while (reader.BaseStream.Position < reader.BaseStream.Length)
            {
                int source = reader.ReadInt32();
                var original = new Vector2(reader.ReadSingle(), reader.ReadSingle());
                // Never transfer finger weights onto a reordered player mesh.
                if ((original - uv[source]).sqrMagnitude > .000004f)
                {
                    Debug.LogWarning("BELL hand UV order changed. Using relaxed hands.");
                    return null;
                }
                var weight = new BoneWeight {
                    boneIndex0 = reader.ReadByte(), boneIndex1 = reader.ReadByte(),
                    boneIndex2 = reader.ReadByte(), boneIndex3 = reader.ReadByte(),
                    weight0 = reader.ReadSingle(), weight1 = reader.ReadSingle(),
                    weight2 = reader.ReadSingle(), weight3 = reader.ReadSingle()
                };
                if (crop[source] == 0) continue;
                weights[crop[source]-1] = weight;
                count++;
            }
            Debug.Log($"BELL detective articulated hand vertices {count}");
            return weights;
        }
    }
}
