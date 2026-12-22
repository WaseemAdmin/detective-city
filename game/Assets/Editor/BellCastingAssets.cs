using System;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace DetectiveCity
{
    public static class BellCastingAssets
    {
        const string Root = "Assets/StationStreet/BellLead/";

        public static void Assign(BellStreet street)
        {
            if (!street.TryGetComponent<BellCasting>(out var data))
                data = street.gameObject.AddComponent<BellCasting>();
            data.Strides = AssetDatabase.LoadAssetAtPath<TextAsset>(Root + "Strides.bytes");
            data.Portrait = AssetDatabase.LoadAssetAtPath<TextAsset>(Root + "Portrait.bytes");
            data.Complexion = AssetDatabase.LoadAssetAtPath<Texture2D>(Root + "Complexion.jpg");
            data.SkinNormal = AssetDatabase.LoadAssetAtPath<Texture2D>(Root + "SkinNormal.jpg");
            if (!data.Portrait || !data.Complexion || !data.SkinNormal || !data.Strides)
                throw new InvalidDataException("BELL missing detective portrait assets at " + Root);
            data.FingerWeights = ReadFingers(street.Lead.GetComponentInChildren<SkinnedMeshRenderer>());
        }

        // The imported FBX is readable in edit mode. Save only the original
        // finger influences. This avoids enabling Read/Write on a 244k-face rig.
        static byte[] ReadFingers(SkinnedMeshRenderer source)
        {
            var mesh = source.sharedMesh;
            var digits = Array.ConvertAll(source.bones, b =>
                b.name.Contains("Hand") && !b.name.EndsWith("Hand", StringComparison.Ordinal));
            var weights = mesh.boneWeights;
            var uv = mesh.uv;
            if (weights.Length != mesh.vertexCount || uv.Length != weights.Length || digits.Length > 256)
                throw new InvalidDataException("BELL expected the skinned investigator with UVs.");
            using var stream = new MemoryStream();
            using var writer = new BinaryWriter(stream);
            writer.Write(weights.Length);
            for (int i = 0; i < weights.Length; i++)
            {
                var w = weights[i];
                if (!(digits[w.boneIndex0] || (w.weight1 > 0 && digits[w.boneIndex1]) ||
                    (w.weight2 > 0 && digits[w.boneIndex2]) || (w.weight3 > 0 && digits[w.boneIndex3]))) continue;
                writer.Write(i);
                writer.Write(uv[i].x);
                writer.Write(uv[i].y);
                writer.Write((byte)w.boneIndex0);
                writer.Write((byte)w.boneIndex1);
                writer.Write((byte)w.boneIndex2);
                writer.Write((byte)w.boneIndex3);
                writer.Write(w.weight0);
                writer.Write(w.weight1);
                writer.Write(w.weight2);
                writer.Write(w.weight3);
            }
            if (stream.Length == sizeof(int)) throw new InvalidDataException("BELL missing finger weights.");
            return stream.ToArray();
        }
    }
}
