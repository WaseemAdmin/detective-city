using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace DetectiveCity
{
    // Fixed seed and a single simulation clock keep manual capture and the player in sync.
    internal sealed class BellWeather
    {
        readonly Material veil;
        readonly BellWeatherContacts contacts;
        float seconds;
        static readonly int Clock = Shader.PropertyToID("_Seconds");

        public BellWeather(BellStreet street)
        {
            ApplyGrade(street);
            BellAudio.Attach(street);
            contacts = new BellWeatherContacts(street);
            veil = new Material(Resources.Load<Shader>("BellWeatherVeil")) { name = "Wind from the Forth" };
            street.Own(veil);
            var mesh = Particles();
            street.Own(mesh);
            var air = new GameObject("Mist, rain and smoke");
            air.transform.SetParent(street.transform, false);
            air.AddComponent<MeshFilter>().sharedMesh = mesh;
            var renderer = air.AddComponent<MeshRenderer>();
            renderer.sharedMaterial = veil;
            renderer.shadowCastingMode = ShadowCastingMode.Off;
            renderer.receiveShadows = false;
            renderer.lightProbeUsage = LightProbeUsage.Off;

            Reflection(street, "Clock shop rain reflection", new Vector3(0, 1.46f, 2), new Vector3(10, 8, 18), 128, 2);
            Reflection(street, "Uphill rain reflection", new Vector3(.35f, 1.46f + .075f * 12, 18),
                new Vector3(13, 9, 21), 64, 1);
        }

        static void ApplyGrade(BellStreet street)
        {
            var camera = street.View.GetUniversalAdditionalCameraData();
            var profile = ScriptableObject.CreateInstance<VolumeProfile>();
            profile.name = "Clockmaker Street dawn grade";

            var tone = profile.Add<Tonemapping>();
            tone.mode.Override(TonemappingMode.Neutral);
            var colour = profile.Add<ColorAdjustments>();
            colour.postExposure.Override(.24f);
            colour.contrast.Override(12f);
            colour.saturation.Override(-9f);
            var bloom = profile.Add<Bloom>();
            bloom.threshold.Override(.89f);
            bloom.intensity.Override(.245f);
            bloom.scatter.Override(.62f);
            var shade = profile.Add<Vignette>();
            shade.intensity.Override(.21f);
            shade.smoothness.Override(.48f);
            street.Own(bloom);
            street.Own(shade);
            var balance = profile.Add<LiftGammaGain>();
            balance.gamma.Override(new Vector4(.99f, 1, 1.009f, .012f));
            balance.gain.Override(new Vector4(1.012f, 1, .986f, 0));

            street.Own(tone);
            street.Own(colour);
            street.Own(balance);
            street.Own(profile);

            // Only the Bell camera opts into this layer. Keep its existing volume mask for URP features.
            var holder = new GameObject("Clockmaker Street camera grade");
            holder.SetActive(false);
            holder.layer = Physics.IgnoreRaycastLayer;
            holder.transform.SetParent(street.View.transform, false);
            var volume = holder.AddComponent<Volume>();
            volume.isGlobal = true;
            volume.priority = 5;
            volume.sharedProfile = profile;
            camera.volumeLayerMask |= 1 << holder.layer;
            holder.SetActive(true);
        }

        // Capture each area once. Rough materials can blend both probes around the bend.
        static void Reflection(BellStreet street, string name, Vector3 anchor, Vector3 size, int resolution, int priority)
        {
            var socket = new GameObject(name);
            socket.SetActive(false);
            socket.transform.SetParent(street.transform, false);
            socket.transform.localPosition = BellStreet.Map(anchor);
            var probe = socket.AddComponent<ReflectionProbe>();
            probe.size = size;
            probe.boxProjection = true;
            probe.mode = ReflectionProbeMode.Realtime;
            probe.refreshMode = ReflectionProbeRefreshMode.OnAwake;
            probe.timeSlicingMode = ReflectionProbeTimeSlicingMode.NoTimeSlicing;
            probe.resolution = resolution;
            probe.importance = priority;
            probe.hdr = true;
            probe.cullingMask &= ~(1 << Physics.IgnoreRaycastLayer);
            probe.shadowDistance = 16;
            probe.farClipPlane = 32;
            probe.intensity = .59f;
            socket.SetActive(true);
        }

        public void Sample(float dt)
        {
            contacts.Sample();
            seconds += Mathf.Max(0, dt);
            veil.SetFloat(Clock, seconds);
        }

        static Mesh Particles()
        {
            var vertices = new List<Vector3>();
            var coords = new List<Vector2>();
            var kinds = new List<Vector2>();
            var indices = new List<int>();
            void Card(Vector3 p, float kind, float phase)
            {
                p = BellStreet.Map(p);
                int n = vertices.Count;
                for (int i = 0; i < 4; i++)
                {
                    vertices.Add(p);
                    coords.Add(new Vector2(i == 0 || i == 3 ? -1 : 1, i < 2 ? -1 : 1));
                    kinds.Add(new Vector2(kind, phase));
                }
                indices.Add(n); indices.Add(n+1); indices.Add(n+2);
                indices.Add(n); indices.Add(n+2); indices.Add(n+3);
            }

            var seed = new System.Random(1890);
            float Random() => (float)seed.NextDouble();
            for (int i = 0; i < 3200; i++)
            {
                float z = -9 + Random() * 55;
                Card(new Vector3(8.2f * Random() - 4.1f, .075f * Mathf.Max(z - 6, 0), z), 0, Random());
            }
            for (int i = 0; i < 7; i++)
            {
                float z = -6 + i * 8;
                for (int side = -1; side <= 1; side += 2)
                {
                    if (side < 0 ? i == 3 : i == 2 || i == 3 || i == 5) continue;
                    float grade = Mathf.Max(0, z - 6) * .075f;
                    int address = i + (side > 0 ? 1 : 0);
                    float lip = grade + .12f + 4.2f + (2 + address % 3) * 2.9f + 3.74f;
                    if (i >= 2)
                        for (int puff = 0; puff < 11; puff++)
                            Card(new Vector3(8 * side, lip, z - 3.53f), 1, (puff + Random() * .3f) / 11);
                    if ((address % 2 == 1 || z == 10) && !(side > 0 && z == 2))
                        Card(new Vector3(side * 4.08f, grade + 3.60f, z + 2.97f), 2, 0);
                }
            }
            for (int i = 0; i < 3; i++) Card(new Vector3(5, 4.01f + .45f * i, 6 + i * 6), 2, 0);
            // Ground-level mist disperses before the viewer can see an individual card.
            for (int i = 0; i < 26; i++)
            {
                float z = 3 + 1.45f*i;
                Card(new Vector3(7.4f*Random()-3.7f, .075f*Mathf.Max(z-6,0)+.47f, z),3,Random());
            }
            foreach (var p in new[] { new Vector3(-2.614f,16.34f,50.42f), new Vector3(-1.228f,20.39f,62.42f) })
                for (int i = 0; i < 12; i++) Card(p, 1, i / 12f);

            var mesh = new Mesh { name = "Clockmaker Street weather" };
            mesh.SetVertices(vertices);
            mesh.SetUVs(0, coords);
            mesh.SetUVs(1, kinds);
            mesh.SetTriangles(indices, 0);
            mesh.bounds = new Bounds(new Vector3(2, 16, 28), new Vector3(52, 38, 84));
            return mesh;
        }
    }
}
