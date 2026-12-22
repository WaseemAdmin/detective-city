using System.Collections.Generic;
using UnityEngine;

namespace DetectiveCity
{
    internal static class BellWeatherLights
    {
        public static Light Build(Transform root)
        {
            var sun = NewLight(root, "Cloud break", Vector3.zero);
            sun.type = LightType.Directional;
            sun.transform.localRotation = Quaternion.LookRotation(new Vector3(-.18f, -.72f, -.63f));
            sun.color = new Color32(249, 226, 209, 255);
            sun.intensity = .94f;
            sun.shadows = LightShadows.Soft;
            sun.shadowStrength = .66f;
            sun.shadowBias = .16f;
            sun.shadowNormalBias = .16f;
            // Warm spill lights sit outside the glass. Keep the display dials out of their hot spots.
            Spill(root, new Vector3(3.99f, 2.36f, -.45f), 2.9f, .8f);
            Spill(root, new Vector3(3.99f, 2.36f, 4.4f), 2.9f, .8f);
            Spill(root, new Vector3(-3.92f, 3.36f, 4.97f), 5.2f, 2.25f);
            Spill(root, new Vector3(-3.92f, 3.89f, 12.97f), 5, 1.9f);
            Spill(root, new Vector3(4.76f, 3.94f, 6), 5, 1.6f);
            Spill(root, new Vector3(4.76f, 4.39f, 12), 5, 1.6f);
            Spill(root, new Vector3(-5.7f, 3.9f, 18), 5, 1.9f);
#if UNITY_EDITOR
            var probes = new List<Vector3>();
            for (int z = -8; z <= 44; z += 2)
            {
                float ground = Mathf.Max(0, z - 6) * .075f;
                for (int x = -4; x <= 4; x += 4)
                {
                    probes.Add(new Vector3(x, ground + .35f, z));
                    probes.Add(new Vector3(x, ground + 2.3f, z));
                }
            }
            foreach (int side in new[] { -1, 1 })
            {
                float z = side < 0 ? 18 : 34;
                for (int x = 6; x <= 12; x += 3)
                for (int dz = -1; dz <= 1; dz += 2)
                for (int y = 0; y <= 1; y++)
                    probes.Add(new Vector3(side * x, (z - 6) * .075f + .5f + y * 1.8f, z + dz));
            }
            root.gameObject.AddComponent<LightProbeGroup>().probePositions = probes.ToArray();
#endif
            return sun;
        }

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
            var light = NewLight(root, "Gaslight spill", position);
            light.type = LightType.Point;
            light.color = new Color32(255, 174, 88, 255);
            light.range = radius;
            light.intensity = intensity;
            light.shadows = LightShadows.None;
        }
    }
}
