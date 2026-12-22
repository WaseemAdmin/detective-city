using UnityEngine;

namespace DetectiveCity
{
    internal static class BellWeatherSky
    {
        internal static Material Create(BellStreet street)
        {
            const int width = 512, height = 256;
            var sky = new Material(Shader.Find("Skybox/Panoramic")) { name = "Bell overcast dawn" };
            var panorama = new Texture2D(width, height, TextureFormat.RGB24, false)
            {
                name = "Bell dawn panorama",
                wrapModeU = TextureWrapMode.Repeat,
                wrapModeV = TextureWrapMode.Clamp
            };
            street.Own(sky);
            street.Own(panorama);
            var pixels = new Color32[width * height];

            for (int x = 0; x < width; x++)
            {
                float azimuth = (x + .5f) * 2 * Mathf.PI / width;
                float east = .5f + .5f * Mathf.Cos(azimuth - 1.3f);
                float u = 9 + 2.7f * Mathf.Cos(azimuth);
                float v = 17 + 2.7f * Mathf.Sin(azimuth);
                for (int y = 0; y < height; y++)
                {
                    float elevation = (y + .5f) * 180 / height - 90;
                    pixels[y * width + x] = SkyColour(elevation, east, u, v);
                }
            }

            panorama.SetPixels32(pixels);
            // Keep the CPU pixels so the generated panorama can be serialized as an asset.
            panorama.Apply(false, false);
            sky.SetTexture("_MainTex", panorama);
            sky.SetFloat("_Exposure", .94f);
            // The bake retains this same intended panorama after making a persistent copy.
            street.Dawn = panorama;
            return sky;
        }

        private static Color SkyColour(float elevation, float east, float u, float v)
        {
            float high = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(1, 47, elevation));
            Color horizon = Color.Lerp(new Color32(164, 175, 192, 255), new Color32(213, 190, 178, 255), east * .62f);
            Color sky = Color.Lerp(horizon, new Color32(143, 155, 174, 255), high);
            float cloud = Mathf.PerlinNoise(u, v + elevation * .095f);
            float wisps = Mathf.PerlinNoise(2.8f * u, 2.8f * v + elevation * .22f);
            float visible = Mathf.SmoothStep(0, 1, Mathf.InverseLerp(-4, 11, elevation));
            sky = Color.Lerp(sky, new Color32(188, 188, 194, 255),
                visible * Mathf.SmoothStep(0, .58f, Mathf.InverseLerp(.27f, .77f, .78f * cloud + .22f * wisps)));
            return Color.Lerp(sky, new Color32(110, 120, 137, 255),
                Mathf.SmoothStep(0, .85f, Mathf.InverseLerp(-2, -26, elevation)));
        }
    }
}
