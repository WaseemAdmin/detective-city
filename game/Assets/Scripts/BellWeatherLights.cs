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
            RenderSettings.ambientSkyColor = new Color32(186, 196, 214, 255);
            RenderSettings.ambientEquatorColor = new Color32(157, 164, 179, 255);
            RenderSettings.ambientGroundColor = new Color32(112, 104, 105, 255);
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogStartDistance = 10;
            RenderSettings.fogEndDistance = 96;
            RenderSettings.fogColor = new Color32(163, 176, 195, 255);
        }

        public static Light Build(Transform root)
        {
            var sun = NewLight(root, "Cloud break", Vector3.zero);
            sun.type = LightType.Directional;
            sun.transform.localRotation = Quaternion.LookRotation(new Vector3(-.24f, -.57f, -.79f));
            sun.color = new Color32(247, 226, 214, 255);
            sun.intensity = .82f;
            sun.shadows = LightShadows.Soft;
            sun.shadowStrength = .65f;
            sun.shadowBias = .34f;
            sun.shadowNormalBias = .48f;
            // The shared URP asset otherwise replaces the light's bias and detaches close shadows.
            var shadow = sun.GetUniversalAdditionalLightData();
            shadow.usePipelineSettings = false;
            shadow.softShadowQuality = SoftShadowQuality.Medium;
            // Broaden the forecourt pools by moving their centres toward the walking line.
            Spill(root, new Vector3(3.44f, 2.20f, -.45f), 3.8f, .60f);
            Spill(root, new Vector3(3.44f, 2.20f, 4.4f), 3.8f, .60f);
            Spill(root, new Vector3(-3.66f, 3.19f, 4.97f), 5.4f, 1.35f);
            Spill(root, new Vector3(-3.92f, 3.89f, 12.97f), 5, 1.44f);
            Spill(root, new Vector3(4.76f, 3.94f, 6), 5, 1.32f);
            Spill(root, new Vector3(4.76f, 4.39f, 12), 5, 1.32f);
            Spill(root, new Vector3(-5.7f, 3.9f, 18), 5, 1.48f);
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
