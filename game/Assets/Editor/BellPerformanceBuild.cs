using System;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace DetectiveCity
{
    public static class BellPerformanceBuild
    {
        [MenuItem("Detective City/Build Clockmaker Street Windows")]
        public static void BuildWindows()
        {
            if (EditorUserBuildSettings.activeBuildTarget != BuildTarget.StandaloneWindows64)
                throw new InvalidOperationException("Select Windows x86-64 or use -buildTarget Win64.");
            if (!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())
                return;
            if (SystemInfo.graphicsDeviceType == UnityEngine.Rendering.GraphicsDeviceType.Null)
                throw new InvalidOperationException("Use graphics-enabled Unity for the Bell scene build.");

            string[] args = Environment.GetCommandLineArgs();
            string id = Argument(args, "-bellBuildId") ?? DateTime.UtcNow.ToString("yyyyMMdd-HHmmss");
            if (!id.All(value => value is >= 'a' and <= 'z' or >= 'A' and <= 'Z' or >= '0' and <= '9' or '-' or '_'))
                throw new ArgumentException("Use letters, digits, hyphens or underscores in -bellBuildId.");

            bool realtime = args.Contains("-bellRealtime");
            bool preview = args.Contains("-bellPreviewBake");
            bool development = args.Contains("-bellDevelopment");
            bool fastDx11 = args.Contains("-bellFastDx11");
            if (fastDx11) RequireIsolatedDx11Project();
            if (preview && realtime)
                throw new ArgumentException("-bellPreviewBake and -bellRealtime are separate build profiles.");
            string variant = preview ? "preview-baked" : realtime ? "realtime" : "baked";
            if (development) variant += "-development";
            if (fastDx11) variant += "-fast-dx11";
            string directory = Path.GetFullPath(Path.Combine(Application.dataPath, "..", "Builds",
                "BellPerformance", id, variant));
            string executable = Path.Combine(directory, "ClockmakerStreet.exe");
            if (Directory.Exists(directory))
                throw new IOException($"Choose a new -bellBuildId. Existing build output: {directory}");

            string scene = Argument(args, "-bellScene") ?? BellBake.Prepare($"{id}-{variant}", realtime, preview);
            BellBake.ValidateSavedScene(scene, realtime, preview);
            Directory.CreateDirectory(directory);
            var options = new BuildPlayerOptions
            {
                scenes = new[] { scene },
                locationPathName = executable,
                target = BuildTarget.StandaloneWindows64,
                options = development ? BuildOptions.Development : BuildOptions.None
            };

            BuildReport report = BuildPlayer(options, fastDx11, preview);

            if (report.summary.result != BuildResult.Succeeded || !File.Exists(executable))
                throw new InvalidOperationException($"Clockmaker Street build failed: {report.summary.result}.");

            string playerData = Path.Combine(directory, "ClockmakerStreet_Data");
            string[] identityFiles =
            {
                executable, Path.Combine(directory, "GameAssembly.dll"),
                Path.Combine(playerData, "Managed", "Assembly-CSharp.dll"),
                Path.Combine(playerData, "data.unity3d"), Path.Combine(playerData, "level0"),
                Path.Combine(playerData, "globalgamemanagers")
            };
            var identity = new[] {
                $"Build={id}/{variant}", $"Unity={Application.unityVersion}",
                $"Graphics profile={(fastDx11 ? "Bell D3D11-only" : "project settings")}",
                $"Scene={scene}", $"Scene dependency hash={AssetDatabase.GetAssetDependencyHash(scene)}",
                $"Player bytes={report.summary.totalSize}"
            };
            File.WriteAllLines(Path.Combine(directory, "build.txt"), identity.Concat(identityFiles
                .Where(File.Exists).Select(file => $"{Path.GetFileName(file)} SHA-256={HashFile(file)}")));
            Debug.Log($"BELL Windows build complete: {executable}");
        }

        private static BuildReport BuildPlayer(BuildPlayerOptions options, bool fastDx11, bool preview)
        {
            bool previousTiming = PlayerSettings.enableFrameTimingStats;
            try
            {
                PlayerSettings.enableFrameTimingStats = true;
                return fastDx11 ? BuildDx11Player(options, preview) : BuildPipeline.BuildPlayer(options);
            }
            finally
            {
                PlayerSettings.enableFrameTimingStats = previousTiming;
            }
        }

        private static BuildReport BuildDx11Player(BuildPlayerOptions options, bool preview)
        {
            BuildTarget target = options.target;
            bool previousAuto = PlayerSettings.GetUseDefaultGraphicsAPIs(target);
            GraphicsDeviceType[] previousApis = PlayerSettings.GetGraphicsAPIs(target);
            GraphicsDeviceType[] dx11 = { GraphicsDeviceType.Direct3D11 };
            BellPerformanceShaders.Begin(preview);
            try
            {
                PlayerSettings.SetUseDefaultGraphicsAPIs(target, false);
                PlayerSettings.SetGraphicsAPIs(target, dx11);
                if (PlayerSettings.GetUseDefaultGraphicsAPIs(target)
                    || !PlayerSettings.GetGraphicsAPIs(target).SequenceEqual(dx11))
                    throw new InvalidOperationException("Unity did not select an explicit D3D11-only player API list.");
                Debug.Log("BELL fast player API: Direct3D11.");
                return BuildPipeline.BuildPlayer(options);
            }
            finally
            {
                try
                {
                    BellPerformanceShaders.End();
                }
                finally
                {
                    try
                    {
                        PlayerSettings.SetGraphicsAPIs(target, previousApis);
                    }
                    finally
                    {
                        PlayerSettings.SetUseDefaultGraphicsAPIs(target, previousAuto);
                    }
                }
                Debug.Log($"BELL restored player graphics APIs: automatic={previousAuto} list={string.Join(", ", previousApis)}");
            }
        }

        private static void RequireIsolatedDx11Project()
        {
            string project = Path.GetFullPath(Path.Combine(Application.dataPath, ".."));
            string parent = Path.GetDirectoryName(project);
            if (!string.Equals(Path.GetFileName(project), "BellFinal008", StringComparison.OrdinalIgnoreCase)
                || !string.Equals(Path.GetFileName(parent), "Builds", StringComparison.OrdinalIgnoreCase))
                throw new InvalidOperationException("-bellFastDx11 is restricted to the isolated Builds/BellFinal008 project.");
            if (SystemInfo.graphicsDeviceType != GraphicsDeviceType.Direct3D11)
                throw new InvalidOperationException("Launch the isolated Unity editor with -force-d3d11 for -bellFastDx11.");
        }

        private static string Argument(string[] args, string name)
        {
            int index = Array.IndexOf(args, name);
            if (index < 0) return null;
            if (index + 1 == args.Length || string.IsNullOrWhiteSpace(args[index + 1])
                || args[index + 1].StartsWith("-", StringComparison.Ordinal))
                throw new ArgumentException($"Missing value for {name}.");
            return args[index + 1];
        }

        private static string HashFile(string path)
        {
            using var sha = SHA256.Create();
            using var file = File.OpenRead(path);
            return BitConverter.ToString(sha.ComputeHash(file)).Replace("-", "");
        }
    }
}
