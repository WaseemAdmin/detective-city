using System;
using System.Collections;
using System.Diagnostics;
using System.IO;
using System.Linq;
using Unity.Profiling;
using UnityEngine;
using UnityEngine.Rendering;
using Debug = UnityEngine.Debug;

namespace DetectiveCity
{
    [DefaultExecutionOrder(-1000)]
    [RequireComponent(typeof(BellStreet))]
    public sealed class BellPerformance : MonoBehaviour
    {
        internal const int Width = 1920, Height = 1080, Seed = 8008;
        private BellStreet street;
        private BellPerformanceRoute route;
        private BellPerformanceReport report;
        private BellPerformanceOffscreen offscreen;
        private ProfilerRecorder draws, triangles;
        private bool benchmark, offscreenRequested, oldStreaming, oldBackground, settingsApplied, routeFinished, savedSpawn;
        private int oldSync, oldTarget;
        private double readySince, started, lastOffscreenFrame;
        private Phase phase;
        private string output, landmark;

        private enum Phase { WaitForDisplay, Warmup, Measure, Finished }

        private void Awake()
        {
            street = GetComponent<BellStreet>();
            string[] args = Environment.GetCommandLineArgs();
            offscreenRequested = args.Contains("-bellOffscreen");
            benchmark = offscreenRequested || args.Contains("-bellBenchmark");
            oldStreaming = QualitySettings.streamingMipmapsActive;
            QualitySettings.streamingMipmapsActive = !benchmark || !args.Contains("-bellNoStreaming");
            if (!benchmark) return;

            if (offscreenRequested)
            {
                oldBackground = Application.runInBackground;
                Application.runInBackground = true;
            }
            UnityEngine.Random.InitState(Seed);
            if (args.Contains("-bellNoInstancing")) street.UseInstancing = false;
            int outputIndex = Array.IndexOf(args, "-bellReport");
            output = outputIndex >= 0 && outputIndex + 1 < args.Length
                ? Path.GetFullPath(args[outputIndex + 1])
                : Path.Combine(Application.persistentDataPath, "BellPerformance",
                    offscreenRequested ? "offscreen" : "windowed");
        }

        private IEnumerator Start()
        {
            if (QualitySettings.streamingMipmapsActive && street.View
                && !street.View.TryGetComponent<StreamingController>(out _))
                street.View.gameObject.AddComponent<StreamingController>();
            if (!benchmark) yield break;
            try
            {
                if (Application.platform != RuntimePlatform.WindowsPlayer || SystemInfo.graphicsDeviceType == GraphicsDeviceType.Null)
                    throw new InvalidOperationException("Use a graphics-enabled Windows player.");
                if (Application.isBatchMode && !offscreenRequested)
                    throw new InvalidOperationException("Use -bellOffscreen to benchmark in batch mode.");
                if (!street.Walker || !street.View || !street.StaticRoot)
                    throw new InvalidOperationException("Clockmaker Street did not initialize from its baked scene.");
                if (File.Exists(Path.Combine(output, "report.json")) || File.Exists(Path.Combine(output, "frames.csv"))
                    || (offscreenRequested && File.Exists(Path.Combine(output, "spawn.png"))))
                    throw new IOException("Use a fresh -bellReport output directory.");

                street.Walker.AutoDrive = true;
                string[] args = Environment.GetCommandLineArgs();
                street.View.useOcclusionCulling = !args.Contains("-bellNoOcclusion");
                bool forceLod0 = args.Contains("-bellLod0");
                if (forceLod0)
                    foreach (LODGroup group in street.StaticRoot.GetComponentsInChildren<LODGroup>())
                        group.ForceLOD(0);

                settingsApplied = true;
                oldSync = QualitySettings.vSyncCount;
                oldTarget = Application.targetFrameRate;
                QualitySettings.vSyncCount = 0;
                Application.targetFrameRate = -1;
                started = Time.realtimeSinceStartupAsDouble;
                draws = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Draw Calls Count", 1);
                triangles = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Triangles Count", 1);
                report = new BellPerformanceReport(street, forceLod0, draws.Valid, triangles.Valid, offscreenRequested, args);
                if (offscreenRequested)
                {
                    offscreen = gameObject.AddComponent<BellPerformanceOffscreen>();
                    offscreen.Begin(street.View, ObserveOffscreenFrame, Fail);
                }
                else
                {
                    Screen.SetResolution(Width, Height, FullScreenMode.Windowed);
                }
            }
            catch (Exception error)
            {
                Fail(error);
                yield break;
            }

            if (offscreenRequested) yield break;
            yield return new WaitForEndOfFrame();
            RecordFirstObservedRender();
        }

        private void Update()
        {
            if (!benchmark || report == null || phase == Phase.Finished) return;
            try
            {
                if (phase == Phase.WaitForDisplay)
                {
                    WaitForDisplay();
                    return;
                }

                if (!offscreenRequested && !DisplayReady())
                    throw new InvalidOperationException("The benchmark lost focus or left 1920×1080.");

                float delta = Time.unscaledDeltaTime;
                if (!offscreenRequested && phase == Phase.Measure)
                    report.RecordFrame(delta, Read(draws), Read(triangles));
                FrameTimingManager.CaptureFrameTimings();
                routeFinished = route.Tick(delta, out landmark);
                if (!offscreenRequested) FinishRouteFrame();
            }
            catch (Exception error)
            {
                Fail(error);
            }
        }

        private void ObserveOffscreenFrame(double completedAt)
        {
            if (phase == Phase.Finished) return;
            if (lastOffscreenFrame == 0) RecordFirstObservedRender();
            // WaitForDisplay enters Warmup before the first waypoint tick, so this is still at spawn.
            if (phase == Phase.Warmup && !savedSpawn)
            {
                offscreen.SaveSpawn(Path.Combine(output, "spawn.png"));
                savedSpawn = true;
            }
            if (phase == Phase.Measure)
                report.RecordFrame(completedAt - lastOffscreenFrame, Read(draws), Read(triangles));
            lastOffscreenFrame = completedAt;
            if (phase != Phase.WaitForDisplay) FinishRouteFrame();
        }

        private void FinishRouteFrame()
        {
            if (phase == Phase.Warmup)
            {
                if (!routeFinished) return;
                report.BeginMeasurement(Width, Height);
                route = new BellPerformanceRoute(street);
                phase = Phase.Measure;
                routeFinished = false;
                return;
            }

            if (landmark != null) report.RecordLandmark(landmark, Read(draws), Read(triangles));
            if (!routeFinished) return;
            report.Write(output);
            phase = Phase.Finished;
            Debug.Log($"BELL {report.mode} benchmark completed: {output}");
            Application.Quit(0);
        }

        private void RecordFirstObservedRender()
        {
            using Process process = Process.GetCurrentProcess();
            report.processToFirstObservedRenderMs =
                (DateTime.UtcNow - process.StartTime.ToUniversalTime()).TotalMilliseconds;
        }

        private void WaitForDisplay()
        {
            double now = Time.realtimeSinceStartupAsDouble;
            if (now - started > 20)
                throw new InvalidOperationException(offscreenRequested
                    ? "The benchmark never produced a 1920×1080 offscreen frame."
                    : "The benchmark never reached a focused 1920×1080 window.");
            if (offscreenRequested ? lastOffscreenFrame == 0 : !DisplayReady())
            {
                readySince = 0;
                return;
            }

            if (readySince == 0) readySince = now;
            street.Drive(Vector2.zero, 0, Mathf.Min(Time.unscaledDeltaTime, .1f));
            if (now - readySince < 3) return;
            route = new BellPerformanceRoute(street);
            phase = Phase.Warmup;
        }

        private static bool DisplayReady() => Screen.width == Width && Screen.height == Height && Application.isFocused;

        private static long Read(ProfilerRecorder recorder) =>
            recorder.Valid && recorder.Count > 0 ? recorder.LastValue : -1;

        private void Fail(Exception error)
        {
            phase = Phase.Finished;
            Debug.LogException(error);
            Application.Quit(2);
        }

        private void OnDestroy()
        {
            QualitySettings.streamingMipmapsActive = oldStreaming;
            if (offscreenRequested) Application.runInBackground = oldBackground;
            if (!settingsApplied) return;
            draws.Dispose();
            triangles.Dispose();
            QualitySettings.vSyncCount = oldSync;
            Application.targetFrameRate = oldTarget;
        }
    }
}
