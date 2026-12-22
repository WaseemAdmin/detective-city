using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

namespace DetectiveCity
{
    internal sealed class BellBakeAssets
    {
        private readonly string folder;
        private readonly Dictionary<Mesh, Mesh> meshes = new();
        private readonly Dictionary<Material, Material> materials = new();
        private readonly Dictionary<Texture, Texture> textures = new();
        private int nextAsset;

        internal BellBakeAssets(string folder) => this.folder = folder;

        internal void SaveStaticAssets(BellStreet street, Transform root)
        {
            if (street.Scans != null)
                street.Scans = street.Scans.Select(texture => (Texture2D)SaveTexture(texture)).ToArray();

            foreach (MeshFilter filter in root.GetComponentsInChildren<MeshFilter>(true))
            {
                Mesh mesh = filter.sharedMesh;
                if (!mesh) continue;
                bool unwrap = filter.TryGetComponent(out MeshRenderer renderer) && IsOpaque(renderer);
                filter.sharedMesh = SaveMesh(mesh, unwrap);
            }

            foreach (MeshCollider collider in root.GetComponentsInChildren<MeshCollider>(true))
                if (collider.sharedMesh) collider.sharedMesh = SaveMesh(collider.sharedMesh, false);

            foreach (Renderer renderer in root.GetComponentsInChildren<Renderer>(true))
                renderer.sharedMaterials = renderer.sharedMaterials.Select(SaveMaterial).ToArray();

            if (RenderSettings.skybox)
            {
                Material sky = SaveMaterial(RenderSettings.skybox, false);
                RenderSettings.skybox = sky;
                street.Dawn = (Texture2D)sky.GetTexture("_MainTex");
            }

            using var serializedStreet = new SerializedObject(street);
            SerializedProperty terraceIron = TerraceIronProperty(serializedStreet);
            if (terraceIron.objectReferenceValue is not Material iron || !iron.enableInstancing)
                throw new InvalidOperationException("BuildStatic must supply the instancing-enabled terrace material.");
            terraceIron.objectReferenceValue = SaveMaterial(iron);
            serializedStreet.ApplyModifiedPropertiesWithoutUndo();
        }

        internal static SerializedProperty TerraceIronProperty(SerializedObject street) =>
            street.FindProperty("TerraceIron") ?? throw new InvalidOperationException(
                "BellStreet needs a serialized TerraceIron material for both rendering paths.");

        internal static bool IsOpaque(Renderer renderer)
        {
            Material[] slots = renderer.sharedMaterials;
            return slots.Length > 0 && slots.All(material => material
                && material.renderQueue < (int)RenderQueue.AlphaTest);
        }

        private Mesh SaveMesh(Mesh original, bool unwrap)
        {
            bool needsUvs = unwrap && !original.HasVertexAttribute(VertexAttribute.TexCoord1);
            if (meshes.TryGetValue(original, out Mesh saved))
            {
                if (needsUvs && !saved.HasVertexAttribute(VertexAttribute.TexCoord1))
                {
                    GenerateUvs(saved);
                    AssetDatabase.SaveAssetIfDirty(saved);
                }
                return saved;
            }
            if (EditorUtility.IsPersistent(original) && !needsUvs) return original;

            var copy = Object.Instantiate(original);
            copy.name = original.name;
            if (needsUvs) GenerateUvs(copy);
            AssetDatabase.CreateAsset(copy, AssetPath(original, ".asset"));
            meshes.Add(original, copy);
            return copy;
        }

        private static void GenerateUvs(Mesh mesh)
        {
            if (!Unwrapping.GenerateSecondaryUVSet(mesh))
                throw new InvalidOperationException($"Could not unwrap lightmap UVs on {mesh.name}.");
            EditorUtility.SetDirty(mesh);
        }

        private Material SaveMaterial(Material original) => SaveMaterial(original, true);

        private Material SaveMaterial(Material original, bool streamTextures)
        {
            if (!original) return original;
            if (materials.TryGetValue(original, out Material saved)) return saved;
            Material copy = null;
            foreach (string property in original.GetTexturePropertyNames())
            {
                Texture source = original.GetTexture(property);
                Texture replacement = SaveTexture(source, streamTextures);
                if (replacement == source) continue;
                copy ??= new Material(original) { name = original.name };
                copy.SetTexture(property, replacement);
            }
            if (!copy && EditorUtility.IsPersistent(original)) return original;
            copy ??= new Material(original) { name = original.name };
            AssetDatabase.CreateAsset(copy, AssetPath(original, ".mat"));
            materials.Add(original, copy);
            return copy;
        }

        private Texture SaveTexture(Texture original, bool stream = true)
        {
            if (!original) return original;
            if (textures.TryGetValue(original, out Texture saved)) return saved;
            if (!EditorUtility.IsPersistent(original))
            {
                var copy = Object.Instantiate(original);
                copy.name = original.name;
                AssetDatabase.CreateAsset(copy, AssetPath(original, ".asset"));
                textures.Add(original, copy);
                return copy;
            }

            string source = AssetDatabase.GetAssetPath(original);
            if (!stream || original is not Texture2D texture || texture.streamingMipmaps
                || Mathf.Min(texture.width, texture.height) < 256
                || AssetImporter.GetAtPath(source) is not TextureImporter importer
                || importer.textureType is not (TextureImporterType.Default or TextureImporterType.NormalMap))
                return original;

            string copyPath = AssetPath(original, Path.GetExtension(source));
            if (!AssetDatabase.CopyAsset(source, copyPath)
                || AssetImporter.GetAtPath(copyPath) is not TextureImporter copyImporter)
                throw new IOException($"Could not copy the Bell texture {source}.");

            copyImporter.mipmapEnabled = true;
            copyImporter.streamingMipmaps = true;
            copyImporter.SaveAndReimport();
            var streamed = AssetDatabase.LoadAssetAtPath<Texture2D>(copyPath);
            if (!streamed || !streamed.streamingMipmaps || streamed.mipmapCount <= 1)
                throw new InvalidOperationException($"Missing streamable mip chain for {copyPath}.");
            textures.Add(original, streamed);
            return streamed;
        }

        private string AssetPath(Object source, string extension)
        {
            foreach (char invalid in Path.GetInvalidFileNameChars())
                if (source.name.Contains(invalid)) return $"{folder}/{nextAsset++:D4}{extension}";
            string name = string.IsNullOrWhiteSpace(source.name) ? source.GetType().Name : source.name;
            return $"{folder}/{nextAsset++:D4}-{name}{extension}";
        }
    }
}
