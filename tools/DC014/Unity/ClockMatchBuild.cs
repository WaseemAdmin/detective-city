using System;
using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using Object = UnityEngine.Object;

namespace DetectiveCity
{
    public static class ClockMatchBuild
    {
        public static void Windows()
        {
            if (!Application.isBatchMode || !File.Exists("ClockMatch.scratch") ||
                !Application.dataPath.Replace('\\','/').Contains("/Builds/"))
                throw new InvalidOperationException("Use a marked, isolated copy under Builds.");
            string id = "DC014_" + Guid.NewGuid().ToString("N");
            string folder = "Assets/" + id;
            var output = Path.GetFullPath("Builds/" + id + "/Unity");
            string source = BellComparison.Stage();
            var scene = SceneManager.GetActiveScene();
            foreach (var root in scene.GetRootGameObjects())
                if (!root.activeSelf) Object.DestroyImmediate(root);

            AssetDatabase.CreateFolder("Assets", id);
            int count = 0;
            void Keep(Object item)
            {
                if (item && !EditorUtility.IsPersistent(item))
                    AssetDatabase.CreateAsset(item, $"{folder}/{count++:D4}.asset");
            }
            var shared = GameObject.Find("Shared geometry");
            foreach (var part in shared.GetComponentsInChildren<MeshFilter>())
            {
                Keep(part.sharedMesh);
                var material = part.GetComponent<MeshRenderer>().sharedMaterial;
                Keep(material.GetTexture("_BaseMap"));
                Keep(material);
            }
            var camera = GameObject.Find("Reference");
            camera.AddComponent<ClockMatchPlayer>().sequence = File.ReadAllText(Path.Combine(source,"match.json"));
            string path = folder + "/Match.unity";
            AssetDatabase.SaveAssets();
            if (!EditorSceneManager.SaveScene(scene,path)) throw new IOException(path);
            Directory.CreateDirectory(output);
            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions {
                scenes = new[] { path }, target = BuildTarget.StandaloneWindows64,
                locationPathName = Path.Combine(output,"ClockMatch.exe"), options = BuildOptions.None
            });
            if (report.summary.result != BuildResult.Succeeded) throw new InvalidOperationException("Build failed");
            Debug.Log("MATCH Windows " + output);
        }
    }
}
