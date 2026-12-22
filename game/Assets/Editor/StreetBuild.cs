using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace DetectiveCity
{
    public static class StreetBuild
    {
        const string Root = "Assets/StationStreet/";
        const string ScenePath = Root + "StationStreet.unity";
        const string Facade = "modular_urban_apartments_facade";

        [MenuItem("Detective City/Play Station Street")]
        public static void Play()
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode ||
                !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            EditorSceneManager.OpenScene(ScenePath);
            EditorApplication.isPlaying = true;
        }

        [MenuItem("Detective City/Prepare Station Street")]
        public static void Prepare() => TryPrepare();

        static bool TryPrepare()
        {
            if (!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return false;
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var stage = new GameObject("Station Street").AddComponent<StreetScene>();
            string[] paths = Directory.GetFiles(Root, "*.fbx").OrderBy(f => f).ToArray();
            stage.Models = paths.Select(path => Load<GameObject>(Path.GetFileName(path))).ToArray();
            stage.Facade = Load<GameObject>("Facade/" + Facade + "_1k.fbx");
            stage.Lead = Load<GameObject>("Lead/Investigator.fbx");
            var motion = AssetDatabase.LoadAllAssetsAtPath(AssetDatabase.GetAssetPath(stage.Lead))
                .OfType<AnimationClip>().ToArray();
            stage.Walk = motion.Single(c => c.name == "walk");
            stage.Run = motion.Single(c => c.name == "run");
            stage.Surfaces = StreetMaterials.Prepare(stage.Models);
            stage.Sky = StreetMaterials.Sky();
            stage.HarbourMaps = Directory.GetFiles(Root + "Harbour", "*.jpg")
                .OrderBy(path => path).Select(path => Load<Texture2D>("Harbour/" + Path.GetFileName(path))).ToArray();
            if (!EditorSceneManager.SaveScene(scene, ScenePath))
                throw new IOException("Could not save the prepared street.");
            AssetDatabase.SaveAssets();
            return true;
        }

        public static T Load<T>(string file) where T : Object =>
            AssetDatabase.LoadAssetAtPath<T>(Root + file) ?? throw new FileNotFoundException(file);

        public static void AssembleAndExport()
        {
            if (!TryPrepare()) return;
            Export();
        }

        public static void Preview()
        {
            if (!TryPrepare()) return;
            var stage = Object.FindAnyObjectByType<StreetScene>();
            stage.Create();
            var view = stage.View;
            var rt = new RenderTexture(1280, 720, 24);
            view.targetTexture = rt;
            for (int frame = 0; frame < 3; frame++) view.Render();
            RenderTexture.active = rt;
            var image = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false);
            image.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0);
            image.Apply();
            File.WriteAllBytes("Logs/StreetView.png",image.EncodeToPNG());
            RenderTexture.active = null;
            view.targetTexture = null;
            rt.Release();
            Debug.Log("STREET preview complete");
        }

        [MenuItem("Detective City/Build Station Street Windows")]
        public static void Export()
        {
            if (EditorUserBuildSettings.activeBuildTarget != BuildTarget.StandaloneWindows64)
                throw new System.InvalidOperationException("Select Windows x86-64 in Build Profiles first.");
            var report = BuildPipeline.BuildPlayer(new[] { ScenePath }, "Builds/Street/DetectiveCity.exe",
                BuildTarget.StandaloneWindows64, BuildOptions.None);
            if (report.summary.result != BuildResult.Succeeded)
                throw new System.InvalidOperationException(report.summary.result.ToString());
            Debug.Log("STREET build complete");
        }
    }
}
