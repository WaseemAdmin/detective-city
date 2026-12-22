using System;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace DetectiveCity
{
    internal static class BellBakeSurfaceChecks
    {
        internal const int ScanCount = 23;

        internal static void Validate(BellStreet street, bool logSavedBindings)
        {
            ValidateStreaming(street.Scans);
            Material[] materials = street.StaticRoot.GetComponentsInChildren<Renderer>()
                .Where(renderer => renderer.enabled).SelectMany(renderer => renderer.sharedMaterials)
                .Where(material => material && material.shader).Distinct().ToArray();
            CheckSurface(street, materials, "old_sandstone_02", "DetectiveCity/BellWeatherStone", 1.5f, logSavedBindings);
            CheckSurface(street, materials, "weathered_peeling_timber", "DetectiveCity/BellWeatherTimber", 1.1f,
                logSavedBindings);
            CheckSurfacePair(street, materials, "Bricks096", "DetectiveCity/BellWeatherStone", logSavedBindings);
            CheckSurfacePair(street, materials, "Wood080", "DetectiveCity/BellWeatherTimber", logSavedBindings);
        }

        private static void ValidateStreaming(Texture2D[] scans)
        {
            if (scans == null || scans.Length != ScanCount)
                throw new InvalidOperationException($"Bell requires {ScanCount} scans, found {scans?.Length ?? 0}.");
            if (scans.Distinct().Count() != ScanCount)
                throw new InvalidOperationException("Bell scan list contains duplicate texture references.");

            string[] invalid = scans.Select((texture, index) => (texture, index))
                .Where(entry => !entry.texture || !EditorUtility.IsPersistent(entry.texture)
                    || !entry.texture.streamingMipmaps || entry.texture.mipmapCount <= 1)
                .Select(entry => entry.texture ? AssetDatabase.GetAssetPath(entry.texture) : $"slot {entry.index}")
                .ToArray();
            if (invalid.Length != 0)
                throw new InvalidOperationException($"Bell scans without saved streaming mip chains: {string.Join(", ", invalid)}.");
        }

        private static void CheckSurfacePair(BellStreet street, Material[] materials, string scan, string shader,
            bool logSavedBindings)
        {
            Texture2D colour = RequireScan(street, scan + "_1K-JPG_Color", true, false);
            Texture2D normal = RequireScan(street, scan + "_1K-JPG_NormalGL", false, true);
            Material[] bound = FindBindings(materials, shader, colour);
            if (bound.Length == 0 || bound.Any(material => material.GetTexture("_BumpMap") != normal))
                throw new InvalidOperationException($"Bell scan {scan} requires a visible {shader} material with its matching normal.");
            if (logSavedBindings)
                Debug.Log($"BELL saved scan {scan}: materials={bound.Length} "
                    + $"colour={AssetDatabase.GetAssetPath(colour)} normal={AssetDatabase.GetAssetPath(normal)}");
        }

        private static void CheckSurface(BellStreet street, Material[] materials, string scan, string shader,
            float metres, bool logSavedBindings)
        {
            Texture2D colour = RequireScan(street, scan + "_diff_2k", true, false);
            Texture2D normal = RequireScan(street, scan + "_nor_gl_2k", false, true);
            Texture2D arm = RequireScan(street, scan + "_arm_2k", false, false);
            Material[] bound = FindBindings(materials, shader, colour);
            if (bound.Length == 0 || bound.Any(material => material.GetTexture("_BumpMap") != normal
                || material.GetTexture("_OcclusionMap") != arm
                || !Mathf.Approximately(material.GetFloat("_Metres"), metres)))
                throw new InvalidOperationException($"Bell scan {scan} requires visible materials with the matching normal, ARM and {metres} m tile.");

            if (logSavedBindings)
                Debug.Log($"BELL saved scan {scan}: materials={bound.Length} metres={metres} "
                    + $"colour={AssetDatabase.GetAssetPath(colour)} normal={AssetDatabase.GetAssetPath(normal)} "
                    + $"arm={AssetDatabase.GetAssetPath(arm)}");
        }

        private static Material[] FindBindings(Material[] materials, string shader, Texture2D colour) =>
            materials.Where(material => material.shader.name == shader && material.GetTexture("_BaseMap") == colour)
                .ToArray();

        private static Texture2D RequireScan(BellStreet street, string suffix, bool srgb, bool normal)
        {
            Texture2D texture = street.Scans?.SingleOrDefault(scan =>
                scan && scan.name.EndsWith(suffix, StringComparison.Ordinal));
            if (!texture || !texture.streamingMipmaps || texture.mipmapCount <= 1
                || AssetImporter.GetAtPath(AssetDatabase.GetAssetPath(texture)) is not TextureImporter importer
                || importer.sRGBTexture != srgb
                || (normal ? importer.textureType != TextureImporterType.NormalMap
                    || importer.flipGreenChannel || importer.convertToNormalmap
                    : importer.textureType != TextureImporterType.Default))
                throw new InvalidOperationException($"Bell scan {suffix} needs the expected colour space, source map and streaming mips.");
            return texture;
        }
    }
}
