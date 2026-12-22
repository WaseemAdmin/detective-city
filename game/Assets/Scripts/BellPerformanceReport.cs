using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;

namespace DetectiveCity
{
    [Serializable]
    internal sealed class BellPerformanceReport
    {
        public string[] arguments;
        public string unity, operatingSystem, processor, gpu, graphicsApi, quality;
        public string mode, elapsedFrameBasis;
        public bool batchMode;
        public int width, height, seed, adapterCapacityMiB, renderCount, frames;
        public int slowerThan60, slowerThan45;
        public double processToFirstObservedRenderMs, meanFps, p95Ms, fpsAtP95FrameTime, p99Ms, slowestMs, secondsBelow45;
        public double cpuP95Ms, gpuP95Ms, renderThreadP95Ms;
        public int cpuTimingSamples, gpuTimingSamples, renderThreadTimingSamples;
        public double[] tenSlowestMs;
        public long warmTextureBytes, peakSampledTextureBytes;
        public LodEvidence lod;
        public OcclusionEvidence occlusion;
        public LightEvidence lighting;
        public StreamingEvidence streaming;
        public InstancingEvidence instancing;
        public List<Landmark> landmarks = new();

        private readonly BellStreet street;
        private readonly Renderer[] staticRenderers;
        private readonly List<Frame> samples = new(8192);
        private readonly FrameTiming[] timing = new FrameTiming[1];
        private ulong lastTimingTimestamp;

        internal BellPerformanceReport(BellStreet street, bool forceLod0, bool draws, bool triangles,
            bool offscreen, string[] args)
        {
            this.street = street;
            arguments = args.Where(value => value.StartsWith("-bell", StringComparison.Ordinal)).ToArray();
            mode = offscreen ? "offscreen" : "windowed";
            elapsedFrameBasis = offscreen
                ? "Wall-clock interval between completed manual camera renders with synchronous one-pixel readback."
                : "Unity unscaled frame delta in a focused player window.";
            batchMode = Application.isBatchMode;
            unity = Application.unityVersion;
            operatingSystem = SystemInfo.operatingSystem;
            processor = SystemInfo.processorType;
            gpu = SystemInfo.graphicsDeviceName;
            graphicsApi = SystemInfo.graphicsDeviceType.ToString();
            quality = QualitySettings.names[QualitySettings.GetQualityLevel()];
            adapterCapacityMiB = SystemInfo.graphicsMemorySize;
            seed = BellPerformance.Seed;
            staticRenderers = street.StaticRoot.GetComponentsInChildren<Renderer>();
            renderCount = staticRenderers.Length;
            lod = new LodEvidence
            {
                forcedLod0 = forceLod0,
                groupCount = street.StaticRoot.GetComponentsInChildren<LODGroup>().Length,
                trianglesCounterAvailable = triangles
            };
            occlusion = new OcclusionEvidence { cameraEnabled = street.View.useOcclusionCulling, drawCounterAvailable = draws };
            LightProbes probes = LightmapSettings.lightProbes;
            int lightmaps = LightmapSettings.lightmaps.Length;
            lighting = new LightEvidence
            {
                maps = lightmaps,
                mappedRenderers = street.StaticRoot.GetComponentsInChildren<MeshRenderer>()
                    .Count(renderer => renderer.lightmapIndex >= 0 && renderer.lightmapIndex < lightmaps),
                bakedProbes = probes ? probes.count : 0
            };
            streaming = new StreamingEvidence { enabled = QualitySettings.streamingMipmapsActive };
            instancing = new InstancingEvidence { enabled = street.UseInstancing, supported = SystemInfo.supportsInstancing };
        }

        internal void BeginMeasurement(int targetWidth, int targetHeight)
        {
            width = targetWidth;
            height = targetHeight;
            warmTextureBytes = peakSampledTextureBytes = (long)Texture.currentTextureMemory;
        }

        internal void RecordFrame(double seconds, long draws, long triangles)
        {
            double cpu = 0, gpuTime = 0, renderThread = 0;
            if (FrameTimingManager.GetLatestTimings(1, timing) > 0
                && timing[0].frameStartTimestamp != lastTimingTimestamp)
            {
                lastTimingTimestamp = timing[0].frameStartTimestamp;
                cpu = timing[0].cpuFrameTime;
                gpuTime = timing[0].gpuFrameTime;
                renderThread = timing[0].cpuRenderThreadFrameTime;
            }

            samples.Add(new Frame(seconds * 1000d, cpu, gpuTime, renderThread, draws, triangles));
            if (samples.Count % 30 == 0) SampleTextureMemory();
        }

        internal void RecordLandmark(string name, long draws, long triangles)
        {
            SampleTextureMemory();
            Vector3 actor = street.Walker.transform.position;
            var landmark = new Landmark
            {
                name = name,
                drawCalls = draws,
                triangles = triangles,
                visibleStaticRenderers = staticRenderers.Count(renderer => renderer && renderer.isVisible),
                actor = actor,
                camera = street.View.transform.position,
                cameraYaw = street.View.transform.eulerAngles.y,
                currentTextureBytes = (long)Texture.currentTextureMemory,
                desiredTextureBytes = (long)Texture.desiredTextureMemory,
                pendingTextureLoads = (long)Texture.streamingTexturePendingLoadCount,
                scans = street.Scans.Where(texture => texture && texture.streamingMipmaps).Distinct()
                    .Select(texture => new Mip
                    {
                        name = texture.name, levels = texture.mipmapCount, desired = texture.desiredMipmapLevel,
                        requested = texture.requestedMipmapLevel, resident = texture.loadedMipmapLevel
                    }).ToArray()
            };
            if (lighting.bakedProbes > 0)
            {
                LightProbes.GetInterpolatedProbe(actor + Vector3.up, null, out SphericalHarmonicsL2 probe);
                landmark.ambientProbeRgb = new Vector3(probe[0, 0], probe[1, 0], probe[2, 0]);
            }
            landmarks.Add(landmark);
            instancing.maxReportedInstances = Math.Max(instancing.maxReportedInstances, street.InstanceCount);
            instancing.maxReportedBatches = Math.Max(instancing.maxReportedBatches, street.InstanceBatches);
        }

        internal void Write(string output)
        {
            if (samples.Count == 0 || landmarks.Count == 0)
                throw new InvalidOperationException("No measured frames or route landmarks.");
            double[] times = samples.Select(frame => frame.Ms).OrderBy(ms => ms).ToArray();
            frames = times.Length;
            meanFps = 1000 * frames / times.Sum();
            p95Ms = Percentile(times, .95);
            fpsAtP95FrameTime = 1000 / p95Ms;
            p99Ms = Percentile(times, .99);
            slowestMs = times[times.Length - 1];
            tenSlowestMs = Enumerable.Reverse(times).Take(10).ToArray();
            slowerThan60 = times.Count(ms => ms > 1000d / 60);
            slowerThan45 = times.Count(ms => ms > 1000d / 45);
            secondsBelow45 = times.Where(ms => ms > 1000d / 45).Sum() / 1000;
            cpuP95Ms = TimingP95(frame => frame.Cpu, out cpuTimingSamples);
            gpuP95Ms = TimingP95(frame => frame.Gpu, out gpuTimingSamples);
            renderThreadP95Ms = TimingP95(frame => frame.RenderThread, out renderThreadTimingSamples);

            Directory.CreateDirectory(output);
            using (var csv = new StreamWriter(Path.Combine(output, "frames.csv")))
            {
                csv.WriteLine("mode,frame,elapsed_frame_ms,latest_cpu_timing_ms,latest_gpu_timing_ms,latest_render_thread_timing_ms,draw_calls,triangles");
                for (int i = 0; i < samples.Count; i++)
                {
                    Frame f = samples[i];
                    csv.WriteLine(string.Format(CultureInfo.InvariantCulture,
                        "{0},{1},{2:F4},{3},{4},{5},{6},{7}", mode, i, f.Ms, Timed(f.Cpu), Timed(f.Gpu),
                        Timed(f.RenderThread), Counted(f.Draws), Counted(f.Triangles)));
                }
            }
            File.WriteAllText(Path.Combine(output, "report.json"), JsonUtility.ToJson(this, true));
        }

        private void SampleTextureMemory() =>
            peakSampledTextureBytes = Math.Max(peakSampledTextureBytes, (long)Texture.currentTextureMemory);

        private double TimingP95(Func<Frame, double> value, out int count)
        {
            double[] sorted = samples.Select(value).Where(ms => ms > 0).OrderBy(ms => ms).ToArray();
            count = sorted.Length;
            return count == 0 ? -1 : Percentile(sorted, .95);
        }

        private static double Percentile(double[] sorted, double fraction) =>
            sorted[(int)Math.Ceiling(sorted.Length * fraction) - 1];

        private static string Timed(double ms) => ms > 0 ? ms.ToString("F4", CultureInfo.InvariantCulture) : "";
        private static string Counted(long value) => value >= 0 ? value.ToString(CultureInfo.InvariantCulture) : "";

        [Serializable] public sealed class LodEvidence { public bool forcedLod0, trianglesCounterAvailable; public int groupCount; }
        [Serializable] public sealed class OcclusionEvidence { public bool cameraEnabled, drawCounterAvailable; }
        [Serializable] public sealed class LightEvidence { public int maps, mappedRenderers, bakedProbes; }
        [Serializable] public sealed class StreamingEvidence { public bool enabled; }
        [Serializable] public sealed class InstancingEvidence
        {
            public bool enabled, supported;
            public int maxReportedInstances, maxReportedBatches;
        }

        [Serializable]
        public sealed class Landmark
        {
            public string name;
            public long drawCalls, triangles, currentTextureBytes, desiredTextureBytes, pendingTextureLoads;
            public int visibleStaticRenderers;
            public Vector3 actor, camera, ambientProbeRgb;
            public float cameraYaw;
            public Mip[] scans;
        }

        [Serializable]
        public sealed class Mip { public string name; public int levels, desired, requested, resident; }

        private readonly struct Frame
        {
            internal readonly double Ms, Cpu, Gpu, RenderThread;
            internal readonly long Draws, Triangles;

            internal Frame(double ms, double cpu, double gpu, double renderThread, long draws, long triangles)
            {
                Ms = ms;
                Cpu = cpu;
                Gpu = gpu;
                RenderThread = renderThread;
                Draws = draws;
                Triangles = triangles;
            }
        }
    }
}
