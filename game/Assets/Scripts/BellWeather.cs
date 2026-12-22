using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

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

            // Capture the two shopfronts once, with no per-frame mirror camera.
            var socket = new GameObject("Lower street wet stone reflection");
            socket.SetActive(false);
            socket.transform.SetParent(street.transform, false);
            socket.transform.localPosition = new Vector3(0, 1.46f, 2);
            var probe = socket.AddComponent<ReflectionProbe>();
            probe.size = new Vector3(10, 9, 19);
            probe.boxProjection = true;
            probe.mode = ReflectionProbeMode.Realtime;
            probe.refreshMode = ReflectionProbeRefreshMode.OnAwake;
            probe.timeSlicingMode = ReflectionProbeTimeSlicingMode.NoTimeSlicing;
            probe.resolution = 128;
            probe.farClipPlane = 35;
            probe.intensity = .67f;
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
            for (int i = 0; i < 1900; i++)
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
            foreach (var p in new[] { new Vector3(-2.614f,16.34f,50.42f), new Vector3(-1.228f,20.39f,62.42f) })
                for (int i = 0; i < 12; i++) Card(p, 1, i / 12f);

            var mesh = new Mesh { name = "Clockmaker Street weather" };
            mesh.SetVertices(vertices);
            mesh.SetUVs(0, coords);
            mesh.SetUVs(1, kinds);
            mesh.SetTriangles(indices, 0);
            mesh.bounds = new Bounds(new Vector3(0, 16, 28), new Vector3(46, 35, 84));
            return mesh;
        }
    }
}
