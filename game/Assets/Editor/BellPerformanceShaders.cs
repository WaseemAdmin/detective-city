using System;
using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Rendering;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

namespace DetectiveCity
{
    public sealed class BellPerformanceShaders : IPreprocessShaders
    {
        private static HashSet<string> unusedKeywords;
        private static long kept, removed;
        public int callbackOrder => int.MaxValue;

        internal static void Begin(bool preview)
        {
            if (unusedKeywords != null)
                throw new InvalidOperationException("Bell shader processing is already active.");

            var roots = SceneManager.GetActiveScene().GetRootGameObjects();
            if (roots.SelectMany(root => root.GetComponentsInChildren<BellStreet>(true)).Count() != 1)
                throw new InvalidOperationException("The fast shader build requires one loaded Bell Street.");

            var keywords = new HashSet<string>(StringComparer.Ordinal);
            // BellStreet applies linear fog in the player. Keep analytical and fog-disabled variants.
            if (RenderSettings.fogMode == FogMode.Linear)
            {
                keywords.Add("FOG_EXP");
                keywords.Add("FOG_EXP2");
            }

            Light[] lights = roots.SelectMany(root => root.GetComponentsInChildren<Light>(true)).ToArray();
            // Bell's runtime weather, carriage and residents do not add light cookies.
            if (lights.Length > 0 && lights.All(light => !light.cookie))
                keywords.Add("_LIGHT_COOKIES");

            // Account for both the default pipeline and all selectable quality overrides.
            var defaultPipeline = GraphicsSettings.defaultRenderPipeline;
            if (defaultPipeline is UniversalRenderPipelineAsset urp && !urp.useRenderingLayers
                && Enumerable.Range(0, QualitySettings.names.Length)
                    .Select(QualitySettings.GetRenderPipelineAssetAt)
                    .All(asset => !asset || (asset is UniversalRenderPipelineAsset quality && !quality.useRenderingLayers)))
                keywords.Add("_LIGHT_LAYERS");

            if (Lightmapping.TryGetLightingSettings(out LightingSettings lighting) && !lighting.realtimeGI)
                keywords.Add("DYNAMICLIGHTMAP_ON");

            if (preview && LightmapSettings.lightmaps.Length > 0
                && LightmapSettings.lightmapsMode == LightmapsMode.NonDirectional)
                keywords.Add("DIRLIGHTMAP_COMBINED");

            kept = removed = 0;
            unusedKeywords = keywords;
            Debug.Log("BELL fast shader scope: URP Lit ForwardLit, eligible enabled keywords="
                + (keywords.Count == 0 ? "none" : string.Join(", ", keywords.OrderBy(keyword => keyword))));
        }

        public void OnProcessShader(Shader shader, ShaderSnippetData snippet, IList<ShaderCompilerData> variants)
        {
            if (unusedKeywords == null || shader.name != "Universal Render Pipeline/Lit"
                || snippet.passName != "ForwardLit" || variants.Count == 0)
                return;

            var rejected = new List<int>();
            if (unusedKeywords.Count > 0)
            {
                for (int i = 0; i < variants.Count; i++)
                    if (variants[i].shaderKeywordSet.GetShaderKeywords().Any(keyword => unusedKeywords.Contains(keyword.name)))
                        rejected.Add(i);
            }

            if (rejected.Count == variants.Count)
            {
                Debug.LogWarning($"BELL {snippet.shaderType} kept all {variants.Count} variants to avoid an empty pass.");
                rejected.Clear();
            }

            for (int i = rejected.Count - 1; i >= 0; i--) variants.RemoveAt(rejected[i]);
            kept += variants.Count;
            removed += rejected.Count;
            Debug.Log($"BELL fast shader {snippet.passName}/{snippet.shaderType}: kept={variants.Count} removed={rejected.Count}");
        }

        internal static void End()
        {
            unusedKeywords = null;
            Debug.Log($"BELL fast shader totals: kept={kept} removed={removed} (processed Lit ForwardLit variants).");
        }
    }
}
