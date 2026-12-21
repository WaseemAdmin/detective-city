using System;
using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace DetectiveCity
{
    public static class StationPrototypeBuild
    {
        private const string PrototypeFolder = "Assets/Station";
        private const string StationScene = PrototypeFolder + "/Station.unity";
        private const string NeighborhoodScene = PrototypeFolder + "/Neighborhood.unity";

        [MenuItem("Detective City/Open Station Prototype")]
        public static void OpenScene() => Open(StationScene);

        [MenuItem("Detective City/Open Neighborhood Blockout")]
        public static void OpenNeighborhood() => Open(NeighborhoodScene);

        private static void Open(string scenePath)
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())
                return;

            PrepareScene(scenePath);
            EditorSceneManager.OpenScene(scenePath);
        }

        [MenuItem("Detective City/Build Station Web")]
        public static void BuildWeb() => ExportWeb(StationScene, "Web");

        [MenuItem("Detective City/Build Neighborhood Web")]
        public static void BuildNeighborhoodWeb() => ExportWeb(NeighborhoodScene, "NeighborhoodWeb");

        private static void ExportWeb(string scenePath, string folder)
        {
            if (!BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.WebGL, BuildTarget.WebGL))
                throw new InvalidOperationException("Install Web Build Support for this Unity Editor.");
            if (!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())
                return;

            PrepareScene(scenePath);
            PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Disabled;
            PlayerSettings.SetUseDefaultGraphicsAPIs(BuildTarget.WebGL, false);
            PlayerSettings.SetGraphicsAPIs(BuildTarget.WebGL, new[] { GraphicsDeviceType.OpenGLES3 });

            string output = Path.GetFullPath(Path.Combine(Application.dataPath, "../Builds", folder));
            Directory.CreateDirectory(output);
            BuildReport report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
            {
                scenes = new[] { scenePath },
                locationPathName = output,
                target = BuildTarget.WebGL,
                options = BuildOptions.None
            });
            if (report.summary.result != BuildResult.Succeeded)
                throw new InvalidOperationException($"Web build failed: {report.summary.result}.");

            Debug.Log($"Detective City Web build written to {output} ({report.summary.totalSize:N0} bytes).");
        }

        private static void PrepareScene(string scenePath)
        {
            if (!AssetDatabase.IsValidFolder(PrototypeFolder))
                AssetDatabase.CreateFolder("Assets", "Station");

            var pipeline = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(PrototypeFolder + "/StationURP.asset");
            if (pipeline == null)
            {
                string rendererPath = PrototypeFolder + "/StationRenderer.asset";
                var renderer = AssetDatabase.LoadAssetAtPath<UniversalRendererData>(rendererPath);
                if (renderer == null)
                {
                    renderer = ScriptableObject.CreateInstance<UniversalRendererData>();
                    AssetDatabase.CreateAsset(renderer, rendererPath);
                }
                pipeline = UniversalRenderPipelineAsset.Create(renderer);
                AssetDatabase.CreateAsset(pipeline, PrototypeFolder + "/StationURP.asset");
            }

            GraphicsSettings.defaultRenderPipeline = pipeline;
            QualitySettings.renderPipeline = pipeline;
            PlayerSettings.productName = scenePath == StationScene
                ? "Detective City - Station Prototype" : "Detective City - Neighborhood";

            if (AssetDatabase.LoadAssetAtPath<SceneAsset>(scenePath) == null)
            {
                Shader shader = Shader.Find("Universal Render Pipeline/Lit");
                if (shader == null)
                    throw new InvalidOperationException("The URP Lit shader is unavailable.");

                string materialPath = PrototypeFolder + "/StationBlockout.mat";
                Material material = AssetDatabase.LoadAssetAtPath<Material>(materialPath);
                if (material == null)
                {
                    material = new Material(shader);
                    AssetDatabase.CreateAsset(material, materialPath);
                }

                var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                if (scenePath == StationScene)
                    new GameObject("Station prototype").AddComponent<StationPrototype>().SetBlockoutMaterial(material);
                else
                    new GameObject("Neighborhood prototype").AddComponent<NeighborhoodPrototype>().SetBlockoutMaterial(material);
                if (!EditorSceneManager.SaveScene(scene, scenePath))
                    throw new InvalidOperationException($"Could not save {scenePath}.");
            }

            EditorBuildSettings.scenes = new[]
            {
                new EditorBuildSettingsScene(StationScene, true),
                new EditorBuildSettingsScene(NeighborhoodScene, AssetDatabase.LoadAssetAtPath<SceneAsset>(NeighborhoodScene) != null)
            };
            AssetDatabase.SaveAssets();
        }
    }
}
