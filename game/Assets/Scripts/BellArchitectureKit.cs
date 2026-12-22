using System.Collections.Generic;
using UnityEngine;

namespace DetectiveCity
{
    // Poly Haven's matching cut walls and inserts share a lower corner in the source FBX.
    // Retain that pivot and the artist's UVs, including on scaled and rotated bays.
    internal sealed class BellArchitectureKit
    {
        readonly Transform root;
        readonly MeshFilter[] sources;
        readonly Material joinery, band, crown;
        int openings, triangles;
#if UNITY_EDITOR
        readonly BellArchitectureRows rows;
#endif

        public BellArchitectureKit(Transform root, MeshFilter[] sources, Texture2D[] maps, List<Object> owned)
        {
            this.root = root;
            this.sources = sources;
#if UNITY_EDITOR
            rows = new BellArchitectureRows(owned);
#endif
            var shader = Shader.Find("Universal Render Pipeline/Lit");
            joinery = Atlas("objects", 0, new Color32(247, 234, 219, 255), .36f);
            band = Atlas("trim_01", 2, new Color32(194, 180, 160, 255), .26f);
            crown = Atlas("trim_02", 4, new Color32(205, 191, 169, 255), .25f);

            Material Atlas(string part, int index, Color32 tint, float polish)
            {
                var material = new Material(shader) { name = "Bell facade " + part };
                owned.Add(material);
                material.SetColor("_BaseColor", tint);
                material.SetTexture("_BaseMap", maps[index]);
                material.SetTexture("_BumpMap", maps[index + 1]);
                material.SetFloat("_BumpScale", .78f);
                material.SetFloat("_Smoothness", polish);
                material.EnableKeyword("_NORMALMAP");
                return material;
            }
        }

        public void Bay(Vector3 foot, Vector3 outward, float width, float height, string opening,
            Material masonry, Material glazing, bool cornice = false, float? crownBase = null)
        {
            var rotation = Quaternion.LookRotation(outward, Vector3.up);
            var scale = new Vector3(width / 3, height / 3, 1);
#if UNITY_EDITOR
            var bay = Matrix4x4.TRS(foot, rotation, scale);
#else
            // Runtime construction without a saved scene still needs no CPU-readable FBX.
            var bay = new GameObject("Bell bay " + opening).transform;
            bay.SetParent(root, false);
            bay.localPosition = foot;
            bay.localRotation = rotation;
            bay.localScale = scale;
#endif
            Part(bay, "wall_" + opening, Vector3.zero, masonry);
            Part(bay, opening, Vector3.zero, joinery, glazing);
            if (cornice) Part(bay, "cornice_standard_standard_01", new(0, -.11f, .18f), band);
            // The shop crown fills the spandrel below the next sill. At the court it caps the roof.
            if (crownBase.HasValue) Part(bay, "crown_standard_standard_01", new(0, crownBase.Value, 0), crown);
            openings++;
        }

#if UNITY_EDITOR
        void Part(Matrix4x4 bay, string name, Vector3 offset, params Material[] slots)
#else
        void Part(Transform bay, string name, Vector3 offset, params Material[] slots)
#endif
        {
            MeshFilter source = System.Array.Find(sources, part => part && part.name == name);
            if (!source || !source.sharedMesh || source.sharedMesh.subMeshCount != slots.Length)
                throw new System.InvalidOperationException("Missing or incompatible Bell facade module " + name);
            var mesh = source.sharedMesh;
            var position = Vector3.left * 1.5f + offset;
            // Unity can reorder material slots on import. Follow the glass submesh.
            if (slots.Length == 2)
            {
                var imported = source.GetComponent<MeshRenderer>().sharedMaterials;
                if (imported[0] && imported[0].name.EndsWith("glass")) System.Array.Reverse(slots);
            }
#if UNITY_EDITOR
            var local = Matrix4x4.TRS(position, source.transform.rotation, source.transform.lossyScale);
            rows.Append(mesh, bay * local, slots);
#else
            var part = new GameObject(name);
            var t = part.transform;
            t.SetParent(bay, false);
            t.localPosition = position;
            t.localRotation = source.transform.rotation;
            t.localScale = source.transform.lossyScale;
            part.AddComponent<MeshFilter>().sharedMesh = mesh;
            part.AddComponent<MeshRenderer>().sharedMaterials = slots;
#endif
            for (int i = 0; i < mesh.subMeshCount; i++) triangles += (int)mesh.GetIndexCount(i) / 3;
        }

        public void EndSection()
        {
#if UNITY_EDITOR
            rows.Flush(root);
#endif
        }

        public void Report()
        {
#if UNITY_EDITOR
            rows.Check(triangles);
#endif
            Debug.Log($"BELL facade openings={openings} triangles={triangles} atlases=3");
        }
    }
}
