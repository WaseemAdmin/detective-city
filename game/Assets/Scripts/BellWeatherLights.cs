using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace DetectiveCity
{
    internal static class BellWeatherLights
    {
        public static void ApplyAtmosphere(BellStreet street, bool createSky)
        {
            if (createSky) RenderSettings.skybox = BellWeatherSky.Create(street);
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = new Color32(171, 184, 209, 255);
            RenderSettings.ambientEquatorColor = new Color32(119, 134, 153, 255);
            RenderSettings.ambientGroundColor = new Color32(76, 64, 60, 255);
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogStartDistance = 5;
            RenderSettings.fogEndDistance = 88;
            RenderSettings.fogColor = new Color32(155, 178, 198, 255);
        }

        public static Light Build(Transform root)
        {
            var sun = NewLight(root, "Cloud break", Vector3.zero);
            sun.type = LightType.Directional;
            sun.transform.localRotation = Quaternion.LookRotation(new Vector3(-.19f, -.44f, -.91f));
            sun.color = new Color32(255, 212, 166, 255);
            sun.intensity = 1.11f;
            sun.shadows = LightShadows.Soft;
            sun.shadowStrength = .90f;
            sun.shadowBias = .34f;
            sun.shadowNormalBias = .48f;
            // The shared URP asset otherwise replaces the light's bias and detaches close shadows.
            var shadow = sun.GetUniversalAdditionalLightData();
            shadow.usePipelineSettings = false;
            shadow.softShadowQuality = SoftShadowQuality.High;
            // Broaden the forecourt pools by moving their centres toward the walking line.
            Spill(root, new Vector3(3.78f, 2.40f, -.325f), 4.8f, 1.54f);
            Spill(root, new Vector3(-4.28f, 2.18f, 7.82f), 2.75f, .92f);
            Spill(root, new Vector3(3.78f, 2.40f, 4.325f), 4.8f, 2.65f);
            Spill(root, new Vector3(-3.66f, 3.19f, 4.97f), 6.1f, 3.3f);
            Spill(root, new Vector3(-3.92f, 3.89f, 12.97f), 6, 3.4f);
            Spill(root, new Vector3(4.76f, 3.94f, 6), 6, 3.1f);
            Spill(root, new Vector3(4.76f, 4.39f, 12), 6, 3.1f);
            Spill(root, new Vector3(-5.7f, 3.9f, 18), 6, 3.6f);
#if UNITY_EDITOR
            var probes = new List<Vector3>();
            for (int z = -8; z <= 44; z += 2)
            {
                for (int x = -4; x <= 4; x += 4)
                {
                    probes.Add(ProbePosition(x, .35f, z));
                    probes.Add(ProbePosition(x, 2.3f, z));
                }
            }
            foreach (int side in new[] { -1, 1 })
            {
                float z = side < 0 ? 18 : 34;
                for (int x = 6; x <= 12; x += 3)
                for (int dz = -1; dz <= 1; dz += 2)
                for (int y = 0; y <= 1; y++)
                    probes.Add(ProbePosition(side * x, .5f + y * 1.8f, z + dz));
            }
            root.gameObject.AddComponent<LightProbeGroup>().probePositions = probes.ToArray();
#endif
            return sun;
        }

        static Vector3 ProbePosition(float x, float height, float z) =>
            new Vector3(x + BellStreet.Offset(z), BellStreet.Height(z) + height, z);

        static Light NewLight(Transform root, string title, Vector3 position)
        {
            var light = new GameObject(title).AddComponent<Light>();
            light.transform.SetParent(root, false);
            light.transform.localPosition = position;
#if UNITY_EDITOR
            light.lightmapBakeType = LightmapBakeType.Mixed;
#endif
            return light;
        }

        static void Spill(Transform root, Vector3 position, float radius, float intensity)
        {
            var light = NewLight(root, "Gaslight spill", BellStreet.Map(position));
            light.type = LightType.Point;
            light.color = new Color32(255, 187, 114, 255);
            light.range = radius;
            light.intensity = intensity;
            light.shadows = LightShadows.None;
        }
    }
}
