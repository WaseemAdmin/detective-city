using UnityEngine;

namespace DetectiveCity
{
    internal sealed class BellCarriageFinish
    {
        public readonly Material Oak, Deal, Iron, Brass, Leather, Canvas;

        public BellCarriageFinish(BellStreet street)
        {
            var shader = Shader.Find("Universal Render Pipeline/Lit");
            var grain = Grain();
            street.Own(grain);
            Oak = Make("Oiled oak", new Color32(128, 75, 43, 255), .38f, 0, grain);
            Deal = Make("Rough deal", new Color32(208, 158, 102, 255), .21f, 0, grain);
            Iron = Make("Blackened iron", new Color32(57, 55, 54, 255), .51f, .68f);
            Brass = Make("Worn brass", new Color32(198, 145, 75, 255), .58f, .73f);
            Leather = Make("Harness leather", new Color32(59, 33, 22, 255), .44f);
            Canvas = Make("Tarred canvas", new Color32(52, 60, 55, 255), .18f);

            Material Make(string name, Color color, float gloss, float metal = 0, Texture map = null)
            {
                var material = new Material(shader) { name = name };
                street.Own(material);
                material.SetColor("_BaseColor", color);
                material.SetFloat("_Metallic", metal);
                material.SetFloat("_Smoothness", gloss);
                if (map) material.SetTexture("_BaseMap", map);
                return material;
            }
        }

        static Texture2D Grain()
        {
            const int size = 128;
            var texture = new Texture2D(size, size, TextureFormat.RGB24, true) { name = "Cart timber grain" };
            var pixels = new Color32[size * size];
            for (int i = 0; i < pixels.Length; i++)
            {
                float x = (i % size) / (float)size, y = i / (float)size;
                float wave = Mathf.PerlinNoise(3 * x, 9 * y);
                float fibre = Mathf.PerlinNoise(x * 6, y * 91 + wave * 3);
                byte value = (byte)Mathf.Clamp(176 + 57 * wave + 40 * fibre + 9 * Mathf.Sin(152 * y + wave * 11), 0, 255);
                pixels[i] = new Color32(value, value, value, 255);
            }
            texture.SetPixels32(pixels);
            texture.Apply(true, true);
            return texture;
        }
    }
}
